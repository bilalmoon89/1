"""Crescent V7 — independent Streamlit Decision & Execution Desk.
This does not import, deploy to or mutate the original Crescent Scanner.
Research/paper-planning only; no broker connection, no automatic trading.
"""
from __future__ import annotations
import streamlit as st


@st.cache_resource(show_spinner=False)
def _module_stamps():
    """Per-process record of local module file times; created empty on the first run of a process."""
    return {}


def _reload_changed_local_modules():
    """A hosted git update can replace files while keeping the old modules in memory.
    Reload every app module whose file changed since it was recorded (all of them once
    per process the first time this runs), retrying so a module is reloaded after the
    local modules it imports."""
    import importlib, os, sys
    from pathlib import Path
    here = Path(__file__).resolve().parent
    stamps = _module_stamps()
    first = not stamps
    pending = []
    for name, module in list(sys.modules.items()):
        path = getattr(module, '__file__', None)
        if not path or name == '__main__' or Path(path).resolve().parent != here:continue
        try:mtime = os.path.getmtime(path)
        except OSError:continue
        if first or stamps.get(name) != mtime:pending.append(name)
        stamps[name] = mtime
    for _ in range(len(pending) + 1):
        if not pending:break
        retry = []
        for name in pending:
            try:importlib.reload(sys.modules[name])
            except Exception:retry.append(name)
        if len(retry) == len(pending):break
        pending = retry
    stamps['__reloaded__'] = True


_reload_changed_local_modules()
from startup_imports import import_local

if st.query_params.get('view')=='ticker':
    import_local('ticker_check_app').main()
    st.stop()

# The liquid route starts without loading the full terminal or intraday engine.
if st.query_params.get('view')=='liquid':
    import_local('liquid_app').main()
    st.stop()

if st.query_params.get('view')=='rotation':
    import_local('rotation_app').main()
    st.stop()

if st.query_params.get('view')=='setups':
    import_local('setups_app').main()
    st.stop()

import json
from datetime import datetime,time,timedelta
import pandas as pd

from crescent_engine import (ET,SECTORS,BENCHMARKS,CROSS_ASSETS,DEFAULT_WATCH,ETF_TRADE_CANDIDATES,
    complete_daily,snapshot,regime,make_plans,rank_plans,live_check,money,finite)
from crescent_feeds import (symbols_from_file,seed_universe,tv_leadership,resolve_sectors,
    yahoo_daily,yahoo_five_minute,read_events,risk_events,news_rss)
from sector_map import ETF_SECTORS,UNCLASSIFIED,proxy_for
from session_validity import market_is_open
_view=import_local('terminal_view')
CSS,header,overview,opportunity,table,e,theme_detail_table=(_view.CSS,_view.header,_view.overview,_view.opportunity,_view.table,_view.e,_view.theme_detail_table)
from intraday_context import fetch_intraday, session_rows, tradingview_quotes
from market_symbols import DISPLAY_BENCHMARKS
from theme_rotation import analyze_rotation, related_themes, missing_theme_members
from watchtower import follow_plan, focus_plan, FOLLOW_LIMIT, FOCUS_LIMIT
from crescent_charts import candles
from rotation_themes import V74_THEMES as THEMES

st.set_page_config(page_title='Crescent Trade Terminal — BETA',page_icon='🌙',
                   layout='wide',initial_sidebar_state='collapsed')
NOW=lambda:datetime.now(ET)
# Streamlit renders text between two dollar signs as a formula, so escape them in Markdown text.
md_money=lambda v:money(v).replace('$','\\$')


class PartialDownload(Exception):
    pass


@st.cache_data(ttl=1200,show_spinner=False)
def _successful_daily(symbols_tuple):
    frames,fail=yahoo_daily(symbols_tuple,period='1y')
    # Raising skips the cache, so a rate-limited scan is retried on the next press.
    if fail:raise PartialDownload((frames,fail))
    return frames,fail


def cached_daily(symbols_tuple):
    try:return _successful_daily(symbols_tuple)
    except PartialDownload as exc:return exc.args[0]


@st.cache_data(ttl=105,show_spinner=False)
def cached_intraday(symbol,extended=False):
    return yahoo_five_minute(symbol,days='10d',extended=extended)


@st.cache_data(ttl=55,show_spinner=False)
def _live_context_bars(symbols):
    return fetch_intraday(symbols)


@st.cache_data(ttl=1800,show_spinner=False)
def _closed_context_bars(symbols,session):
    return fetch_intraday(symbols)


def cached_context_bars(symbols):
    """Minute-level refresh in session; one download per 30 min when the market is closed."""
    now=NOW()
    if market_is_open(now):return _live_context_bars(symbols)
    from session_validity import session_clock
    return _closed_context_bars(symbols,str(session_clock(now)['date']))


@st.cache_data(ttl=60,show_spinner=False)
def cached_tv_quotes(symbols):
    return tradingview_quotes(symbols)


def render_intraday_context():
    """Auto-refresh every 60 s only while the NYSE regular session is open."""
    st.fragment(run_every='60s' if market_is_open(NOW()) else None)(_intraday_context_body)()


def _intraday_context_body():
    snap=st.session_state.market_snapshot
    context={'rows':pd.DataFrame(),'status':'UNAVAILABLE'}
    theme_history=dict(snap['frames'])
    targets=related_themes(snap['frames'])
    if snap.get('loaded',0):
        history_key=(snap.get('asof'),tuple(sorted(snap['frames'])))
        if st.session_state.get('theme_history_key')!=history_key:
            missing=missing_theme_members(snap['frames'])
            st.session_state.theme_extra_history={}
            if missing:
                try:
                    with st.spinner(f'Loading full member coverage for {len(targets)} related themes…'):
                        extra,failed=cached_daily(tuple(missing))
                        st.session_state.theme_extra_history={s:complete_daily(f,NOW()) for s,f in extra.items() if s in missing}
                        st.session_state.theme_extra_failures=failed
                except Exception as exc:st.caption(f'Theme member history unavailable: {type(exc).__name__}. Coverage stays partial.')
            st.session_state.theme_history_key=history_key
            st.session_state.theme_metrics=None
        theme_history.update(st.session_state.get('theme_extra_history',{}))
        try:
            members=sorted({s for t in targets for s in t['symbols'] if s in theme_history})
            symbols=tuple(dict.fromkeys(list(DISPLAY_BENCHMARKS)+['^VIX']+list(SECTORS)+members))
            frames,failures=cached_context_bars(symbols)
            context=session_rows(frames,theme_history,NOW())
            if failures:st.caption(f'Intraday coverage: {len(frames)} series · {len(failures)} unavailable')
        except Exception as exc:
            st.caption(f'Intraday feed unavailable: {type(exc).__name__}. No daily substitute is shown.')
    from session_validity import session_clock
    clock=session_clock(NOW())
    if not clock['open']:
        st.info(f"Regular-session review · latest session {clock['date']}. Extended-hours prices are not included. Check the dates below; CLOSED alone does not establish freshness.")
    if context.get('status') in ('STALE','CLOSE PENDING'):
        st.warning('Latest regular-session bars are stale or the closing data is still arriving. The displayed timestamp is the provider data time, not a fresh after-hours quote.')
    expected=clock['date']
    if NOW()>=clock['close'].to_pydatetime()+timedelta(minutes=15) and snap.get('asof') and str(snap['asof'])[:10]<str(expected):
        st.warning(f"Daily research is through {snap['asof']}; the latest completed session is {expected}. Run the scan again to refresh the research.")
    st.session_state.intraday_context=context
    st.markdown(overview(snap,get_plans(),st.session_state.frozen,context),unsafe_allow_html=True)
    # Daily metrics change only when a new scan lands; compute them once per scan, not every minute.
    if st.session_state.get('theme_metrics') is None or set(st.session_state.theme_metrics)!=set(theme_history):
        st.session_state.theme_metrics={s:snapshot(f) for s,f in theme_history.items()}
    themes=analyze_rotation(theme_history,context,targets,metrics=st.session_state.theme_metrics) if targets else pd.DataFrame()
    st.session_state.theme_rotation=themes
    render_theme_rotation(themes)


@st.cache_data(ttl=900,show_spinner=False)
def cached_headlines(query):
    return news_rss(query)




def init_state():
    defaults={'data_mode':'Yahoo Finance — beta','market_snapshot':None,'failure':{},
        'plans':[],'all_plans':[],'frozen':{},'following':{},'journal':[],'positions':{},'view':'The Watchtower',
        'last_stop':None,'events':pd.DataFrame(),'news':[], 'live_result':{},
        'last_refresh':None,'manual_event_block':False,'pins':', '.join(DEFAULT_WATCH),
        'source_caption':'','universe_caption':'','scan_errors':[],'include_etfs':True}
    for k,v in defaults.items():
        if k not in st.session_state:st.session_state[k]=v
    st.session_state.data_mode='Yahoo Finance — beta'
    for item in st.session_state.frozen.values():
        if len(st.session_state.following)<FOLLOW_LIMIT:follow_plan(st.session_state.following,item)
    if st.session_state['market_snapshot'] is None:
        install_snapshot({},'Yahoo Finance · awaiting data', {})
        st.session_state.last_refresh=None


def all_symbols(pins,mode,breadth,with_tv):
    sectors=symbols_from_file('stocks.csv')
    pinlist=[s.strip().upper() for s in pins.replace('\n',',').split(',') if s.strip()]
    lim={'Balanced 60':60,'Balanced 120':120,'Full 574':9999}[breadth]
    if breadth=='Full 574':
        selection=list(sectors)
        explanation='Full original 574-stock file; may take several minutes and hit Yahoo rate limits.'
    else:
        selection=seed_universe(sectors,pinlist,per_sector=12 if breadth=='Balanced 120' else 6,limit=lim)
        explanation='Sector-balanced subset of original stock universe (not a full-market leadership scan).'
    # Your own list is always scanned, even tickers outside stocks.csv (sector looked up at scan time).
    selection=list(dict.fromkeys(pinlist+selection))
    warnings=[]
    if with_tv:
        try:
            discovered,note,tv_sectors=tv_leadership(limit=120)
            st.session_state.tv_sectors=tv_sectors
            if discovered:
                # Priority pins + TV leaders + sector-balanced fallback; never technology-only focus.
                selection=list(dict.fromkeys(pinlist+discovered+selection))[:lim]
                explanation='TradingView public screener discovery (non-official API), plus balanced fallback.'
            else:warnings.append(note)
        except Exception as exc:
            warnings.append(f'TradingView screener unavailable: {type(exc).__name__}: {str(exc)[:120]}. Using sector-balanced fallback.')
    mandatory=list(BENCHMARKS)+list(DISPLAY_BENCHMARKS)+list(SECTORS)+list(CROSS_ASSETS)
    if st.session_state.get('include_etfs',True):mandatory+=list(ETF_TRADE_CANDIDATES)
    return list(dict.fromkeys(selection+mandatory)),sectors,explanation,warnings


def install_snapshot(frames,source,fail):
    now=NOW()
    effective=now
    daily={s:complete_daily(f,effective) for s,f in frames.items() if f is not None and len(f)}
    context=regime(daily,effective)
    universe=symbols_from_file('stocks.csv')
    spy=snapshot(daily.get('SPY',pd.DataFrame()))
    plans=[];metrics=[];skipped=[]
    sector_rs={}
    sf=context['sectors']
    if not sf.empty:
        sector_rs=dict(zip(sf.Symbol,sf['Vs SPY 21D pp']))
    # Asset-class proxies (GLD, TLT, IBIT, XBI, SMH ...) are not SPDR sectors; measure them directly.
    if spy:
        for proxy in set(filter(None,(proxy_for(x) for x in list(ETF_SECTORS.values())+['Biotech','Semiconductors']))):
            if proxy not in sector_rs:
                pm=snapshot(daily.get(proxy,pd.DataFrame()))
                if pm and pm['asof']==spy['asof'] and finite(pm['r21']):sector_rs[proxy]=pm['r21']-spy['r21']
    known=dict(universe);known.update(ETF_SECTORS);known.update(st.session_state.get('tv_sectors',{}))
    unresolved=[s for s in daily if s not in SECTORS and s not in BENCHMARKS and s not in CROSS_ASSETS
        and (known.get(s) in UNCLASSIFIED or s not in known)]
    if unresolved:known.update(resolve_sectors(unresolved))
    for symbol,f in daily.items():
        if symbol in SECTORS or symbol in BENCHMARKS or symbol in CROSS_ASSETS:continue
        sector=known.get(symbol)
        if sector is None:
            skipped.append(symbol);continue
        m=snapshot(f)
        if m and spy and m['asof']==spy['asof']:
            metrics.append({'Symbol':symbol,'Sector':sector,'Price':round(m['price'],2),
                '5D %':m['r5'],'21D %':m['r21'],'RS 21D pp':m['r21']-spy['r21'],
                'ATR14':round(m['atr'],2),'Dollar volume 20D':m['dvol'],
                '21EMA':round(m['ema21'],2),'Trend':'UP' if m['trend_up'] else 'DOWN' if m['trend_down'] else 'MIXED',
                'As of':m['asof']})
        proxy=proxy_for(sector)
        rs=None if proxy==symbol else sector_rs.get(proxy)
        if proxy==symbol and m and spy and finite(m['r21']) and finite(spy['r21']):rs=m['r21']-spy['r21']
        plans.extend(make_plans(symbol,f,spy,sector,rs,context['posture'],now=effective,source=source))
    st.session_state.market_snapshot={'frames':daily,'context':context,'metrics':pd.DataFrame(metrics),
        'source':source,'asof':context['asof'],'updated_at':now.isoformat(),
        'attempted':len(frames)+len(fail),'loaded':len(daily),
        'comparable':len(metrics),'skipped':skipped,
        'fail':fail}
    st.session_state.plans=rank_plans(plans)
    st.session_state.all_plans=rank_plans(plans,max_per_sector=max(2,len(plans)))
    st.session_state.failure=fail
    st.session_state.live_result={}
    st.session_state.source_caption=source
    st.session_state.last_refresh=now.isoformat()


def get_plans():return st.session_state.get('plans',[])


def percentfmt(x):return f'{x:+.1f}%' if finite(x) else '—'




def plans_frame(plans):
    return pd.DataFrame([{
        'Symbol':p.symbol,'Sector':p.sector,'Setup':p.setup,'Side':p.direction,
        'State':p.status,'Trigger':p.trigger,'Stop':p.stop,'Target':p.target,
        'R:R':p.rr,'Quality*':p.score,'Why not ready':p.blocker,'As of':p.asof
    } for p in plans])








def event_panel():
    e=st.session_state.events
    st.caption('Events come from uploaded CSV; no calendar was silently invented.')
    if e.empty:
        st.warning('Event calendar NOT VERIFIED. Import dated macro/earnings events in Terminal controls before relying on event-risk clearance.')
    else:
        now=NOW().replace(tzinfo=None);soon=e[(e['When ET']>=now-timedelta(days=1)) & (e['When ET']<=now+timedelta(days=10))]
        if soon.empty:st.info('No events in the next ten days in the uploaded calendar. This does not certify that no events exist.')
        else:dark_frame(soon[['When ET','Title','Impact','Tickers','Confirmed','Source']],hide_index=True,width='stretch')




def plan_selector():
    frozen=st.session_state.frozen
    if not frozen:return None
    opts=list(frozen)
    choice=st.selectbox('Frozen trade plan',opts,format_func=lambda x: f"{frozen[x]['symbol']} · {frozen[x]['setup']} · {frozen[x]['direction']} · {frozen[x]['asof']}")
    return frozen.get(choice)




def live_result(plan):
    st.markdown('#### Live trigger check')
    sym=plan['symbol'];now=NOW()
    stopped=st.session_state.last_stop
    if stopped and (now-datetime.fromisoformat(stopped)).total_seconds()<st.session_state.get('cooldown_minutes',20)*60:
        st.error('Cooldown active after a recorded stop-out. Review, do not re-enter.')
        return
    event_block=bool(risk_events(st.session_state.events,now,sym)) or st.session_state.manual_event_block
    event_verified=st.checkbox('I checked upcoming earnings and material events for this ticker',value=False,key='check_event_'+plan['id'])
    st.caption('The current price and VWAP are read only when you explicitly request the live check. The button does not place orders.')
    if st.button(f'Check {sym} — completed 10m & VWAP',type='primary',key='checklive_'+plan['id']):
        if not market_is_open(now) or event_block or plan.get('status')!='ARMED':
            st.session_state.live_result[plan['id']]=live_check(plan,None,now=now,manual_event_block=event_block)
        else:
            try:
                five=cached_intraday(sym)
                sector_proxy=proxy_for(plan['sector'])
                if sector_proxy==sym:sector_proxy=None
                sector_feed=cached_intraday(sector_proxy) if sector_proxy else None
                # Market context is optional/diagnostic, sector confirmation is required.
                try:spy_feed=cached_intraday('SPY')
                except Exception:spy_feed=None
                st.session_state.live_result[plan['id']]=live_check(plan,five,now=now,
                    opening_cutoff=time.fromisoformat(st.session_state.get('cutoff','09:50')),
                    manual_event_block=event_block,sector_five=sector_feed,require_sector=sector_proxy is not None,market_five=spy_feed)
            except Exception as exc:
                st.session_state.live_result[plan['id']]={'status':'STALE','why':f'Intraday feed unavailable: {type(exc).__name__}: {str(exc)[:180]}'}
    if plan['id'] in st.session_state.live_result:
        st.session_state.live_result[plan['id']].setdefault('checked_at',now.isoformat())
    result=st.session_state.live_result.get(plan['id'])
    if result:
        state=result.get('status','UNKNOWN')
        why=result.get('why','')
        try:
            seconds_since=(NOW()-datetime.fromisoformat(result.get('checked_at',now.isoformat()))).total_seconds()
        except Exception:seconds_since=1_000_000
        if seconds_since>180 or not market_is_open(NOW()):
            state='STALE';why='Previous live check expired or cash session closed. Refresh to reassess; do not trade from this old status.'
        if state=='READY' and not event_verified:state='BLOCKED';why='Earnings/event verification not acknowledged. '+why
        if state=='READY':st.success(f'READY FOR MANUAL REVIEW — {why}')
        elif state in ('EXTENDED','INVALID','BLOCKED','STALE'):st.error(f'{state} — {why}')
        else:st.info(f'{state} — {why}')
        if 'price' in result and result.get('price') is not None:
            c1,c2,c3=st.columns(3)
            c1.metric('Last 10m close',money(result['price']))
            c2.metric('RTH VWAP',money(result.get('vwap')))
            c3.metric('Remaining R:R',str(result.get('remaining_rr','—')))
            if result.get('sector_price') is not None:
                st.caption(f"Sector confirmation: {md_money(result['sector_price'])} vs session VWAP {md_money(result.get('sector_vwap'))}. SPY context: {result.get('market_agrees','unknown')} (diagnostic only).")
        if result.get('bar_time'):st.caption('Completed bar start: '+result['bar_time']+' • Provider may be delayed.')
    if event_block:st.error('Macro/event restriction active. Revalidate plan after the event.')


def manual_manage(plan):
    pid=plan['id'];symbol=plan['symbol']
    position=st.session_state.positions.get(pid)
    if position:
        st.markdown(f'#### MANAGE — {symbol} (manual record)')
        st.warning('This is not connected to your broker. Price, fills, stop execution and account exposure are NOT verified.')
        st.markdown(f"**Frozen thesis:** {plan['setup']} · {plan['direction']} · stop reference {md_money(plan['stop'])} · next obstacle {md_money(plan['target'])}.")
        st.info('Decision: Is the original thesis still valid? Use the planned SWING structure, not a random intraday EMA dip.')
        daily=st.session_state.market_snapshot['frames'].get(symbol)
        daily_m=snapshot(daily) if daily is not None else None
        if daily_m:
            st.caption(f"Last completed daily close {md_money(daily_m['price'])} · 21 EMA {md_money(daily_m['ema21'])} · as of {daily_m['asof']}. Daily trend context, not a stop execution feed.")
        if st.button('Check underlying against frozen stop / target',key='manage_quote_'+pid):
            try:
                quote=cached_intraday(symbol)
                if quote.empty:raise ValueError('No intraday quote')
                q=float(quote.Close.iloc[-1]);qt=quote.index[-1]
                if qt.tzinfo is None:raise ValueError('Missing quote timezone')
                qt=qt.tz_convert(ET)
                age=(NOW()-qt.to_pydatetime()).total_seconds()/60
                if age>30 or qt.date()!=NOW().date():
                    st.warning(f'Last known underlying close {money(q)} is STALE (bar {qt}). Do not infer current stop status.')
                else:
                    sign=1 if plan['direction']=='LONG' else -1
                    if sign*(q-plan['stop'])<=0:
                        st.error(f'Underlying {money(q)} beyond planned stop reference {money(plan["stop"])}. This does NOT mean any broker stop executed.')
                    elif plan['target'] is not None and sign*(q-plan['target'])>=0:
                        st.info(f'Underlying {md_money(q)} reached the planned obstacle {md_money(plan["target"])}. Follow your predefined management plan.')
                    else:
                        st.info(f'Underlying {money(q)} has not breached the stop reference. Reassess price structure and earnings; this alone does not prove the thesis is intact.')
                    st.caption('Quote bar time '+str(qt)+' · Yahoo may be delayed.')
            except Exception as exc:st.error(f'Quote not verified: {type(exc).__name__}: {str(exc)[:160]}')
        with st.form('exit_'+pid):
            exit_price=st.number_input('Actual exit fill ($)',min_value=0.01,value=float(position['entry_price']),format='%.2f')
            reason=st.selectbox('Reason for exit',['Planned target','Structural invalidation / stop','Trailing exit','Manual override','Other'])
            notes=st.text_input('Review note',max_chars=300)
            ended=st.form_submit_button('Mark closed (manual journal)')
        if ended:
            sign=1 if plan['direction']=='LONG' else -1
            per_unit=sign*(exit_price-position['entry_price'])
            planned_risk=sign*(position['entry_price']-plan['stop'])
            realized_r=per_unit/planned_risk if planned_risk>0 else None
            st.session_state.journal.append({'at':NOW().isoformat(),'event':'EXIT_RECORDED','id':pid,'symbol':symbol,
                'entry':position['entry_price'],'exit':exit_price,'reason':reason,'R_before_costs':round(realized_r,3) if realized_r is not None else None,'note':notes})
            if reason=='Structural invalidation / stop':st.session_state.last_stop=NOW().isoformat()
            del st.session_state.positions[pid]
            st.success('Manual exit recorded; export your session JSON to preserve it.');st.rerun()
    else:
        with st.expander('I placed a trade independently — record it for management (no broker orders)',expanded=False):
            with st.form('taken_'+pid):
                entry=st.number_input('Actual underlying-equivalent entry price',min_value=0.01,value=float(plan['trigger']),format='%.2f')
                execution=st.selectbox('Instrument',['Common stock','ETF','Options (underlying reference only)','Other'])
                note=st.text_input('Why did you take this entry?',max_chars=200)
                submit=st.form_submit_button('Record entered trade')
            if submit:
                st.session_state.positions[pid]={'entry_price':float(entry),'instrument':execution,'at':NOW().isoformat()}
                st.session_state.journal.append({'at':NOW().isoformat(),'event':'ENTRY_RECORDED','id':pid,'symbol':symbol,
                    'entry':entry,'instrument':execution,'plan_state_when_frozen':plan['status'],'note':note})
                st.warning('Entry recorded in this browser session only. Not a broker confirmation.');st.rerun()


def render_live(snap):
    st.subheader('Focused setup review')
    if st.session_state.positions:
        st.info('A manual position is open. Entry scanning is suspended; manage the original plan first.')
    if st.session_state.positions:
        open_ids=[k for k in st.session_state.positions if k in st.session_state.frozen]
        if open_ids:
            active_pid=st.selectbox('Manage an open manual position',open_ids,
                format_func=lambda x:st.session_state.frozen[x]['symbol']+' · '+st.session_state.frozen[x]['setup'])
            plan=st.session_state.frozen[active_pid]
        else:plan=None
    else:plan=plan_selector()
    if plan is None:
        st.info('Add a candidate to The Watchtower above to review its trigger and invalidation.')
        return
    st.markdown(opportunity(plan,1,snap['frames']),unsafe_allow_html=True)
    if plan['id'] not in st.session_state.positions:
        live_result(plan)
    else:
        st.caption('Active manual trade record — entry scanner is intentionally hidden while managing.')
    manual_manage(plan)
    frames=snap['frames']
    if plan['symbol'] in frames:
        with st.expander('Show the focused chart & decision levels',expanded=True):
            fig=candles(frames[plan['symbol']],plan=plan,title=f"{plan['symbol']} · completed daily structure")
            if fig is not None:st.plotly_chart(fig,width='stretch',config={'displayModeBar':False,'scrollZoom':False})
            st.caption('Daily chart for trend context. This is NOT a live trade confirmation chart.')
    event_panel()






def render_journal():
    st.subheader('Plan adherence & manual journal')
    st.caption('Session-only storage by design (no shared unprotected server database). Download a JSON backup before your Streamlit session expires.')
    frozen=st.session_state.frozen
    st.metric('Frozen plans',len(frozen));st.metric('Recorded events',len(st.session_state.journal))
    if st.session_state.journal:
        f=pd.DataFrame(st.session_state.journal)
        dark_frame(f,hide_index=True,width='stretch')
        closed=f[f['event']=='EXIT_RECORDED']
        if not closed.empty and 'R_before_costs' in closed:
            v=pd.to_numeric(closed['R_before_costs'],errors='coerce').dropna()
            if len(v):st.metric('Recorded average R (before costs)',f'{v.mean():.2f}R')
    else:st.info('No trade records yet. A properly skipped setup and a disciplined losing trade both matter.')
    if frozen:
        st.markdown('#### Frozen plan archive')
        dark_frame(pd.DataFrame([{'Symbol':p['symbol'],'Setup':p['setup'],'Trigger':p['trigger'],
            'Invalidation':p['stop'],'As of':p['asof']} for p in frozen.values()]),hide_index=True)
    if frozen:
        removal=st.selectbox('Remove an outdated frozen plan',list(frozen),
            format_func=lambda k:f"{frozen[k]['symbol']} — {frozen[k]['setup']} ({frozen[k]['asof']})")
        if st.button('Remove selected frozen plan',disabled=removal in st.session_state.positions):
            removed=frozen.pop(removal)
            st.session_state.journal.append({'at':NOW().isoformat(),'event':'PLAN_REMOVED','id':removal,
                'symbol':removed['symbol'],'note':'Removed from current focus; original plan event preserved'})
            st.success('Plan removed from active watchlist. Export backup to preserve change.');st.rerun()
    payload={'schema':'crescent-v7-session-1','frozen':frozen,'following':st.session_state.following,'positions':st.session_state.positions,
             'last_stop':st.session_state.last_stop,
             'journal':st.session_state.journal,'exported_at':NOW().isoformat()}
    st.download_button('Export session backup JSON',data=json.dumps(payload,indent=2,default=str),
                       file_name='Crescent_V7_Session_Backup.json',mime='application/json',type='primary')
    uploaded=st.file_uploader('Restore previously exported Crescent V7 session JSON',type=['json'],key='restore_json')
    if uploaded and st.button('Validate & restore journal'):
        try:
            if uploaded.size>2_000_000:raise ValueError('Backup exceeds 2 MB maximum')
            data=json.loads(uploaded.getvalue().decode('utf-8'))
            if data.get('schema')!='crescent-v7-session-1' or not isinstance(data.get('journal'),list) or not isinstance(data.get('frozen'),dict):
                raise ValueError('Unexpected backup schema')
            if len(data['journal'])>5000 or len(data['frozen'])>500:raise ValueError('Backup exceeds allowed limits')
            restored=data.get('following',data['frozen'])
            if not isinstance(restored,dict):raise ValueError('Unexpected followed-setup format')
            if len(data['frozen'])>FOCUS_LIMIT or len(restored)>FOLLOW_LIMIT:raise ValueError('Backup exceeds 3 focus or 12 follow slots')
            st.session_state.frozen={k:v for k,v in data['frozen'].items() if isinstance(v,dict) and all(n in v for n in ['symbol','setup','trigger','stop','direction','id'])}
            st.session_state.following={k:v for k,v in restored.items() if isinstance(v,dict) and all(n in v for n in ['symbol','setup','trigger','stop','direction','id'])}
            st.session_state.journal=[x for x in data['journal'] if isinstance(x,dict)]
            st.session_state.positions={k:v for k,v in data.get('positions',{}).items() if k in st.session_state.frozen and isinstance(v,dict)}
            st.session_state.last_stop=data.get('last_stop') if isinstance(data.get('last_stop'),str) else None
            st.success('Restored. Export again after changes.');st.rerun()
        except Exception as exc:st.error('Could not restore: '+str(exc))


def render_settings():
    st.subheader('Execution rules & data policy')
    st.caption('These settings help maintain a precommitted process; they cannot enforce broker-side risk limits.')
    st.session_state.cutoff=st.selectbox('Earliest entry confirmation (US Eastern)',options=['09:50','10:00','10:15','10:30'],
              index=['09:50','10:00','10:15','10:30'].index(st.session_state.get('cutoff','09:50')))
    st.session_state.cooldown_minutes=st.slider('Cooldown after a manually recorded stop (minutes)',5,90,
                                              value=st.session_state.get('cooldown_minutes',20),step=5)
    st.session_state.manual_event_block=st.checkbox('Temporarily block new live trade reviews due to macro/news risk',
                                                    value=st.session_state.manual_event_block)
    st.markdown('#### Event calendar input')
    st.write('Upload your own confirmed economic/earnings calendar CSV. This is not a replacement for an official calendar. High-impact **confirmed** events inside ±75 minutes block matching live entries.')
    st.code('Date,Time_ET,Title,Impact,Tickers,Source,Confirmed\n2026-11-04,14:00,Illustrative policy event,HIGH,ALL,EXAMPLE ONLY,false',language='csv')
    ev=st.file_uploader('Upload events CSV (not auto-shared)',type=['csv'],key='evcsv')
    if ev and st.button('Import event calendar'):
        try:
            st.session_state.events=read_events(ev.getvalue())
            st.success(f'Imported {len(st.session_state.events)} user-supplied events. Re-check source accuracy.')
        except Exception as exc:st.error('Calendar rejected: '+str(exc))
    st.markdown('#### Explicit limitations')
    st.write('No broker integration or risk enforcement, no position sizing, no automatic order routing, no calibrated win probabilities, no reliable live news verification, no options chain/spread checks, and no durable shared backend.')
    st.write('Yahoo is an unofficial delayed/best-effort data adapter. The optional TradingView Screener package is separate from the authenticated TradingView connection in ChatGPT and may fail.')
    st.write('The original Crescent Scanner is independent. Running or deploying this app does not modify its code or settings.')












def dark_frame(frame, *args, **kwargs):
    st.markdown(table(frame), unsafe_allow_html=True)


def refresh_market(breadth, pins, discovery):
    symbols,_,explanation,warnings=all_symbols(pins,'Yahoo Finance — beta',breadth,discovery)
    st.session_state.universe_caption=explanation
    with st.spinner(f'Fetching real market history · {len(symbols)} instruments…'):
        try:
            frames,fail=cached_daily(tuple(symbols))
            if not frames:
                st.session_state.scan_errors=warnings+['Yahoo returned no usable history. No generated prices or signals have been substituted. Retry the scan when the provider is available.']
                st.session_state.provider_failures=fail
                return
            install_snapshot(frames,'Yahoo Finance · completed daily candles',fail)
            st.session_state.scan_errors=warnings
            if fail:st.session_state.scan_errors.append(f'{len(fail)} instruments unavailable; excluded from ranking.')
            pinlist=[s.strip().upper() for s in pins.replace('\n',',').split(',') if s.strip()]
            loaded=st.session_state.market_snapshot['frames'];skipped=set(st.session_state.market_snapshot.get('skipped',[]))
            missed=[s for s in pinlist if s not in loaded or s in skipped]
            if missed:st.session_state.scan_errors.append('My list not scanned (no data or no sector): '+', '.join(missed))
        except Exception as exc:
            st.session_state.scan_errors=[f'Market feed unavailable: {type(exc).__name__}: {str(exc)[:140]}. No simulated fallback.']


def render_theme_rotation(themes):
    st.markdown('<div class="section-heading">Theme rotation <span>Related baskets · expanded member coverage · partial data labelled</span></div>',unsafe_allow_html=True)
    if themes.empty:
        st.markdown('<div class="terminal-panel empty">No theme has two comparable members loaded yet. Theme membership never expands the selected universe.</div>',unsafe_allow_html=True)
        return
    cards=[]
    for _,row in themes.head(3).iterrows():
        value=row['Today vs SPY pp']
        valid=finite(value)
        color='up' if valid and value>0 else 'down' if valid and value<0 else 'muted'
        reading=f'{value:+.2f} pp' if valid else '—'
        coverage=row['Session members']
        cards.append(f'<div class="theme-tile"><div class="theme-title">{e(row["Theme"])}</div><div class="theme-reading {color}">{reading}<small>vs SPY today · observed members</small></div><div class="theme-meta"><span>{e(coverage)} intraday</span><span>{e(row["Session coverage"])}</span></div><div class="micro-note">Above VWAP {e(row["Above VWAP"])} · {e(row["Session status"])}</div></div>')
    st.markdown('<div class="theme-grid">'+''.join(cards)+'</div>',unsafe_allow_html=True)
    with st.expander(f'Theme detail · {len(themes)} observed / {len(THEMES)} defined baskets'):
        st.caption('Equal-weight averages of available members, not full-theme performance or fund flows. Broad coverage requires at least three members and 70% of the basket. Daily lifecycle is separate from intraday rotation.')
        st.caption('Full member lists are shown. Green/red chips have a session reading; blue chips have daily history only; dim chips are not loaded. Theme-only member downloads do not add trading candidates to the selected stock universe.')
        st.markdown(theme_detail_table(themes),unsafe_allow_html=True)


def record_follow(plan):
    follow_plan(st.session_state.following,plan)
    item=plan.to_dict() if hasattr(plan,'to_dict') else plan
    st.session_state.journal.append({'at':NOW().isoformat(),'event':'SETUP_FOLLOWED','id':item['id'],'symbol':item['symbol'],'note':'Observation only; no entry permission'})


def render_terminal(snap, side, search):
    with st.container(key='stream_controls'):
        left,middle,right=st.columns([1.1,1.3,.8])
        view=left.selectbox('Candidate view',['All qualifying','Sector balanced'])
        plans=(st.session_state.get('all_plans') or get_plans()) if view=='All qualifying' else get_plans()
        families=['All families']+sorted({p.setup for p in plans})
        family=middle.selectbox('Setup family',families)
        limit=right.selectbox('Cards to show',[6,12,24])
    shown=[p for p in plans if (side=='All' or p.direction==side) and (not search or search.upper() in p.symbol) and (family=='All families' or p.setup==family)]
    following=st.session_state.following
    st.markdown(f'<div class="section-heading">Ranked setups <span>{min(limit,len(shown))} shown / {len(shown)} qualifying · {len(following)}/{FOLLOW_LIMIT} followed · {len(st.session_state.frozen)}/{FOCUS_LIMIT} focus slots</span></div>',unsafe_allow_html=True)
    if shown:
        for offset in range(0,min(limit,len(shown)),3):
            for col,(index,plan) in zip(st.columns(3),enumerate(shown[offset:offset+3],offset+1)):
                with col:
                    st.markdown(opportunity(plan,index,snap['frames']),unsafe_allow_html=True)
                    if st.button('＋ Follow setup',key='watch_'+plan.id,width='stretch',
                        disabled=plan.id in following or len(following)>=FOLLOW_LIMIT):
                        record_follow(plan);st.rerun()
    else:
        st.markdown('<div class="terminal-panel empty">No qualifying setups in the current selection. Entry criteria have not been relaxed to manufacture more signals.</div>',unsafe_allow_html=True)
    st.markdown(f'<div class="section-heading">The Watchtower <span>{len(following)} / {FOLLOW_LIMIT} followed · {len(st.session_state.frozen)} / {FOCUS_LIMIT} focused</span></div>',unsafe_allow_html=True)
    rows=[]
    for plan in following.values():
        focused=plan['id'] in st.session_state.frozen
        result=st.session_state.live_result.get(plan['id'],{}) if focused else {}
        checked=result.get('checked_at');fresh=False
        if checked:
            try:
                now=NOW();age=(now-datetime.fromisoformat(checked)).total_seconds()
                fresh=0<=age<=180 and market_is_open(now)
            except (ValueError,TypeError):pass
        state='OPEN' if plan['id'] in st.session_state.positions else result.get('status','WATCH') if fresh else 'STALE' if result else 'AWAITING CHECK' if focused else plan.get('status','WATCH')
        rows.append({'Symbol':plan['symbol'],'Board':'FOCUS' if focused else 'FOLLOWING','Side':plan['direction'],'Setup':plan['setup'],'State':state,
            'Trigger':money(plan['trigger']),'Invalidation':money(plan['stop']),'Target':money(plan.get('target')),'As of':plan.get('asof','—')})
    if rows:
        dark_frame(pd.DataFrame(rows))
        chosen=st.selectbox('Manage followed setup',list(following),format_func=lambda k:following[k]['symbol']+' · '+following[k]['setup'])
        item=following[chosen]
        one,two,three=st.columns(3)
        if one.button('Move to focus',disabled=chosen in st.session_state.frozen or len(st.session_state.frozen)>=FOCUS_LIMIT,width='stretch'):
            focus_plan(st.session_state.frozen,item)
            st.session_state.journal.append({'at':NOW().isoformat(),'event':'PLAN_FROZEN','id':chosen,'symbol':item['symbol'],'note':'Promoted from followed setups to three-plan focus'})
            st.rerun()
        if two.button('Release focus',disabled=chosen not in st.session_state.frozen or chosen in st.session_state.positions,width='stretch'):
            st.session_state.frozen.pop(chosen,None);st.session_state.live_result.pop(chosen,None);st.rerun()
        if three.button('Unfollow',disabled=chosen in st.session_state.frozen or chosen in st.session_state.positions,width='stretch'):
            following.pop(chosen);st.rerun()
        if st.session_state.frozen:
            with st.expander('Focused review / trigger checks / position management',expanded=True):render_live(snap)
        else:st.caption('Following records setups for observation. Move up to three into focus for the existing trigger checks; no entry is implied.')
    else:
        st.markdown('<div class="terminal-panel empty">Follow up to 12 setups here. Keep up to three in focus for detailed entry review.</div>',unsafe_allow_html=True)
    with st.expander(f'All candidates · {len(shown)}'):
        dark_frame(plans_frame(shown))
        if shown:
            index=st.selectbox('Select candidate',range(len(shown)),format_func=lambda i:shown[i].symbol+' · '+shown[i].setup)
            plan=shown[index]
            if st.button('Follow selected setup',disabled=plan.id in following or len(following)>=FOLLOW_LIMIT):
                record_follow(plan);st.rerun()
    with st.expander('TradingView stock quotes / comparison'):
        st.caption('Public screener snapshot, separate from your connected TradingView account. Some stocks are 15 minutes delayed; ETF coverage was unavailable in testing. These quotes never authorize entries.')
        if st.button('Fetch TradingView quotes'):
            symbols=tuple(dict.fromkeys([p.symbol for p in shown[:20]]+[s.strip().upper() for s in st.session_state.pins.split(',') if s.strip()]))
            try:
                quotes=cached_tv_quotes(symbols)
                st.session_state.tv_quote_comparison=quotes
                missing=sorted(set(symbols)-set(quotes.Symbol if not quotes.empty else []))
                st.session_state.tv_quote_missing=missing
            except Exception as exc:
                st.session_state.tv_quote_comparison=pd.DataFrame()
                st.warning(f'TradingView quote request failed: {type(exc).__name__}. Yahoo data remains separate.')
        quotes=st.session_state.get('tv_quote_comparison')
        if quotes is not None:
            dark_frame(quotes)
            missing=st.session_state.get('tv_quote_missing',[])
            if missing:st.caption('No TradingView quote returned: '+', '.join(missing))
    with st.expander('Journal / session backup'):render_journal()
    with st.expander('Risk controls / event calendar'):render_settings()


def main():
    init_state()
    st.markdown(CSS,unsafe_allow_html=True)
    st.markdown(header(st.session_state.last_refresh),unsafe_allow_html=True)
    snap=st.session_state.market_snapshot
    try:import_local('brief_view').render_market_brief(NOW())
    except Exception as exc:st.caption(f'Market brief unavailable: {type(exc).__name__}')
    render_intraday_context()
    with st.container(key='scan_toolbar'):
        st.markdown('<div class="toolbar-heading"><b>SCAN CONTROLS</b><span>Same universe · more setups to follow</span></div>',unsafe_allow_html=True)
        controls=st.columns([1.1,.9,1,1.35,.9],vertical_alignment='bottom')
        breadth=controls[0].selectbox('Universe',['Balanced 60','Balanced 120','Full 574'])
        side=controls[1].selectbox('Direction',['All','LONG','SHORT'],format_func=lambda x:{'All':'All directions','LONG':'▲ Bullish','SHORT':'▼ Bearish'}[x])
        search=controls[2].text_input('Find a setup',placeholder='Ticker…')
        pins=controls[3].text_input('My list',value=st.session_state.pins,placeholder='Tickers, comma separated')
        refresh=controls[4].button('↻ Scan universe',type='primary',width='stretch')
        st.session_state.pins=pins
        updated=st.session_state.last_refresh
        st.markdown(f'<div class="toolbar-footer"><span>{snap.get("loaded",0)} histories loaded</span><span>{len(st.session_state.get("all_plans") or get_plans())} qualifying setups</span><span>Last scan {e(updated[11:19]+" ET" if updated else "not run")}</span></div>',unsafe_allow_html=True)
    with st.expander('Data connection / coverage'):
        st.caption('Sector Today % compares completed 5-minute regular-session bars with the previous close. Vs SPY is session relative strength in percentage points. VWAP uses this regular session only. Context refreshes every 60 seconds; stale/closed sessions are labelled. Daily setup rankings and entry checks remain separate.')
        st.caption(f'Last refresh: {updated or "Awaiting provider"} · {snap.get("loaded",0)} histories loaded')
        discovery=st.checkbox('Use TradingView public screener for discovery',value=False)
        st.session_state.include_etfs=st.checkbox('Include ETF setup candidates',value=st.session_state.include_etfs)
        st.caption(st.session_state.universe_caption or 'Sector-balanced stock selection with benchmark and sector context.')
        failures=st.session_state.get('provider_failures') or snap.get('fail',{})
        if failures:dark_frame(pd.DataFrame([{'Symbol':k,'Feed issue':v} for k,v in failures.items()]))
    auto=not st.session_state.get('initial_fetch_attempted',False)
    if refresh or auto:
        st.session_state.initial_fetch_attempted=True
        refresh_market(breadth,pins,discovery)
        st.rerun()
    for warning in st.session_state.scan_errors:st.warning(warning)
    render_terminal(snap,side,search)
    st.markdown('<div class="terminal-foot">CRESCENT TRADE TERMINAL — BETA / REAL PROVIDER DATA ONLY / DAILY RESEARCH + ON-DEMAND INTRADAY CHECKS / NO AUTOMATIC ORDERS</div>',unsafe_allow_html=True)


if __name__=='__main__':main()
