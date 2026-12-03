"""Rotation page: theme baskets ranked by return, relative strength, breadth and pace."""
import pandas as pd
import streamlit as st
from crescent_engine import complete_daily
from rotation_engine import stock_metrics, theme_metrics, leader_table, strength_metrics
from rotation_themes import THEMES, SECTOR_PROXIES, themes_as_of, THEME_CATALOG_VERSION
from rotation_cards import CSS, PERIODS, theme_panels, strip, group_returns, theme_table, leaders_view, strength_table
from liquid_table import leaders_table
from terminal_view import table, e

BATCH=24
BENCHMARKS=('SPY','QQQ','IWM')


@st.cache_data(ttl=300,show_spinner=False)
def _rotation_quotes(symbols):
    from liquid_data import fetch_session_quotes
    return fetch_session_quotes(symbols)


@st.cache_data(ttl=300,show_spinner=False)
def _rotation_bars(symbols, extended=False):
    from intraday_context import fetch_intraday
    frames = {}
    for start in range(0, len(symbols), 40):
        batch, _ = fetch_intraday(symbols[start:start + 40], extended=extended)
        frames.update(batch)
    return frames


def _setup_labels(history,symbols):
    """TIGHT · 8 EMA / EXTENDED for the members of one theme (same rule as Liquid Uptrend)."""
    from liquid_uptrend import _strength
    from crescent_engine import normalise
    out={}
    for symbol in symbols:
        f=normalise(history.get(symbol))
        if len(f)>=60:out[symbol]=_strength(f,float(f.Close.iloc[-1]))['Setup']
    return out


def render_rotation_page(daily_loader,now):
    st.markdown(CSS,unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Theme Rotation <span>Premarket gap · regular session · completed daily</span></div>',unsafe_allow_html=True)
    from datetime import datetime
    import scan_store
    from session_validity import completed_session
    expected=str(completed_session(datetime.now(now.tzinfo)))
    one,two,three,four=st.columns([2.4,1.2,1,1],vertical_alignment='bottom')
    period=one.radio('Period',list(PERIODS),index=0,horizontal=True,key='rot_period')
    view=two.radio('View',['Strength','Cards','Table'],horizontal=True,key='rot_view')
    benchmark=three.selectbox('Compare against',BENCHMARKS,key='rot_benchmark')
    with st.expander('Market groups · how to read this',expanded=False):
        groups=st.multiselect('Market groups',sorted({t['group'] for t in THEMES}),key='rot_groups',placeholder='All groups')
        st.caption('Each theme is an equal-weight basket. Return is the average of its members; RS is that return minus the benchmark; rising is the share of members that are up. Cards and Table use the lifecycle screen, which requires at least three members with complete 10-session histories and 70% coverage.')
        st.caption('Longer returns describe the current basket over the selected window. Research baskets can share companies. New definitions enter rankings on their effective session.')
        st.caption('Leading: beating the benchmark over 5 and 10 sessions with most members rising. Heating: beating it over the last 2 sessions, most members rising and the pace picking up. Cooling: ahead over 10 sessions but behind over the last 2, or few members rising. Rank vs 10D shows how many places a theme moved between its 10-session and 2-session rank.')
    selected=[t for t in THEMES if not groups or t['group'] in groups]
    symbols=sorted({s for t in selected for s in t['symbols']}|set(SECTOR_PROXIES.values())|set(BENCHMARKS))
    job=st.session_state.get('rotation_job')
    if job is None:
        # A load finished earlier (in any tab) is reused until the next session closes.
        saved=scan_store.load('rotation',expected)
        if saved and set(symbols)<=set(saved['symbols']):st.session_state.rotation_job=job=saved
    if four.button('Reload data' if job else 'Load rotation',type='primary',width='stretch',key='rot_load'):
        _rotation_quotes.clear()
        _rotation_bars.clear()
        every=sorted({s for t in THEMES for s in t['symbols']}|set(SECTOR_PROXIES.values())|set(BENCHMARKS))
        st.session_state.rotation_job=job={'symbols':every,'done':0,'history':{},'failures':{},'active':True}
        st.session_state.pop('rotation_result',None)
    polling=bool(job and job.get('active'))
    st.fragment(run_every='2s' if polling else '30s')(_results)(daily_loader,now,selected,PERIODS[period],view,benchmark)


def _results(daily_loader,now,selected,horizon,view,benchmark):
    import scan_store
    from datetime import datetime
    now=datetime.now(now.tzinfo)
    from session_validity import completed_session, today_session
    expected=str(completed_session(now))
    session=today_session(now)
    premarket=bool(session and session[0].normalize() + pd.Timedelta(hours=4) <= now < session[0])
    job=st.session_state.get('rotation_job')
    if not job:
        st.info(f'{len(selected)} themes ready. Select Load rotation: price histories are loaded in batches. Finished histories can be reused for the completed session.');return
    if job['active']:
        if st.button('Stop',key='rot_stop'):
            job['active']=False;st.rerun()
        batch=tuple(job['symbols'][job['done']:job['done']+BATCH])
        with st.spinner(f"Loading {job['done']+1}–{job['done']+len(batch)} of {len(job['symbols'])}…"):
            try:raw,fail=daily_loader(batch)
            except Exception as exc:raw,fail={},dict.fromkeys(batch,str(exc)[:160])
        job['history'].update({s:complete_daily(f,now) for s,f in raw.items() if s in batch})
        job['failures'].update(fail)
        job['done']+=len(batch)
        if job['done']>=len(job['symbols']):
            job['active']=False;scan_store.save('rotation',job,expected,now);st.rerun()
        st.progress(job['done']/max(1,len(job['symbols'])),text=f"{job['done']} / {len(job['symbols'])} loaded");return
    history=job['history']
    # Refresh daily baselines once after a newly completed close becomes available.
    if job.get('requested_session') != expected and scan_store.data_through(history) < expected:
        job.update(done=0, history={}, failures={}, active=True, requested_session=expected)
        st.session_state.pop('rotation_result',None)
        st.rerun()
    if benchmark not in history:
        st.error(f'{benchmark} history is unavailable, so relative strength cannot be measured. Load rotation again.');return
    # Metrics are computed once per load and benchmark, not on every rerun.
    key=(benchmark,len(history))
    cached=st.session_state.get('rotation_result')
    if not cached or cached[0]!=key:
        stocks,asof=stock_metrics(history,benchmark)
        st.session_state.rotation_result=cached=(key,stocks,asof)
    _,stocks,asof=cached
    intraday=bool(session and session[0] <= now < session[1])
    if intraday or premarket:
        mode_label = 'Premarket gap vs prior close' if premarket else 'Intraday vs prior close'
        st.caption(f'{mode_label} · {now:%H:%M} ET · 9:30 ET regular-session handoff')
        try:
            from rotation_intraday import intraday_metrics, session_quotes_from_bars
            proxies = set(BENCHMARKS) | set(SECTOR_PROXIES.values())
            if premarket:
                members = {s for theme in selected for s in theme['symbols']}
                symbols = tuple(sorted(((members | proxies) & history.keys()) - {benchmark}))
                with st.spinner('Checking Yahoo extended-hours bars…'):
                    quotes = session_quotes_from_bars(_rotation_bars((benchmark,), True), now, premarket=True)
                    anchor = quotes.get(benchmark, {}).get('last_bar_update_time')
                    if anchor is not None and now.timestamp() - anchor <= 1800 and symbols:
                        frames = _rotation_bars(symbols, True)
                        quotes.update(session_quotes_from_bars(frames, datetime.now(now.tzinfo), premarket=True))
            else:
                quotes = _rotation_quotes(tuple(job['symbols']))
                missing = tuple(sorted(proxies - quotes.keys()))
                if missing:
                    quotes.update(session_quotes_from_bars(_rotation_bars(missing), datetime.now(now.tzinfo)))
            # A download can straddle the open or close. Re-evaluate the mode then.
            observed = datetime.now(now.tzinfo)
            boundary = session[0] if premarket else session[1]
            if observed >= boundary:
                st.rerun()
            stocks, asof = intraday_metrics(history, quotes, benchmark, observed, premarket=premarket)
        except Exception as exc:
            st.warning(f'{mode_label} unavailable ({type(exc).__name__}).')
            return
        if stocks.empty or asof is None:
            st.warning(f'{mode_label} unavailable. Waiting for a fresh {benchmark} price and the prior session close.')
            return
    if stocks.empty or asof is None:
        st.error('Not enough benchmark history to rank themes.');return
    selected = themes_as_of(selected, asof.date())
    catalog = {t['name']: t for t in selected}
    if not selected:
        st.info('No selected themes were effective on this session.')
        return
    themes=theme_metrics(stocks,selected)
    ranked=int(themes['Rank eligible'].sum())
    counts=themes[themes['Rank eligible']].State.value_counts()
    summary=' · '.join(f'{name} <b>{int(counts.get(name,0))}</b>' for name in ('Leading','Leading + heating','Heating','Cooling','Lagging','Mixed') if counts.get(name,0))
    loaded=str(job.get('loaded_at',''))[11:16]
    if premarket:
        mode = f'PREMARKET · Yahoo extended-hours 5-min bars · benchmark {asof:%H:%M:%S} ET'
    elif intraday:
        mode = f'REGULAR SESSION · TradingView stocks + Yahoo ETF bars · benchmark {asof:%H:%M:%S} ET'
    else:
        mode = 'COMPLETED DAILY CANDLES'
    lifecycle = f' · <b>{ranked}</b> lifecycle-ranked · {summary}' if view != 'Strength' else ''
    html=f'<div class="rot-status">{mode} · Session <b>{asof.date()}</b>'+(f' · daily baseline loaded {loaded} ET' if loaded else '')+f' · vs <b>{e(benchmark)}</b>{lifecycle}</div>'
    if session and now >= session[1] and asof.date() < now.date():
        st.info(f'Regular session closed. Today’s completed daily candles are pending from Yahoo; the dated prior session remains visible. Daily reload is requested after the 15-minute provider buffer.')
    if intraday or premarket:
        st.caption('Today compares the session price with the prior regular close. Longer periods include the active session. '
                   'Quotes can be delayed or missing. Prices must be within five minutes of the benchmark timestamp.')
    if expected and str(asof.date())<expected:
        st.warning(f"Yahoo's daily data ends {asof.date()}; the latest completed session is {expected}. These results are one session behind. Select Reload data later to pick up the new candles.")
    ok=stocks[stocks.Data.eq('OK')].set_index('Symbol')
    html+=strip('Sectors',[(name,ok[f'{horizon}D %'].get(symbol)) for name,symbol in SECTOR_PROXIES.items()])
    html+=strip('Groups',group_returns(themes,horizon))
    if view=='Cards':html+=theme_panels(themes,stocks,catalog,horizon)
    st.markdown(html,unsafe_allow_html=True)
    ranking=theme_table(themes,horizon)
    if view == 'Strength':
        strength = strength_metrics(stocks, selected, horizon)
        moves = strength.Return
        st.markdown('#### Theme Strength')
        period_label = next(label for label, days in PERIODS.items() if days == horizon)
        st.caption(f'{period_label} · {moves.gt(0).sum()} up · {moves.lt(0).sum()} down · {moves.eq(0).sum()} flat · '
                   f'{moves.isna().sum()} unranked · {THEME_CATALOG_VERSION}')
        search_col, direction_col = st.columns([3, 2])
        search = search_col.text_input('Search themes', placeholder='Filter by theme name', key='rot_strength_search')
        direction = direction_col.radio('Direction', ['All', 'Gainers', 'Losers'], horizontal=True, key='rot_strength_direction')
        st.markdown(strength_table(strength, search, direction), unsafe_allow_html=True)
        st.caption('Covered shows available prices over total company constituents. Rising counts positive returns among '
                   'covered members. Ranking requires 70% coverage and three valid members, or both members of a two-company basket.')
    elif view=='Table':st.markdown(leaders_table(ranking),unsafe_allow_html=True)
    else:
        with st.expander(f'All {len(ranking)} themes'):st.markdown(leaders_table(ranking),unsafe_allow_html=True)
    st.markdown('<div class="sub-heading">Explore a theme</div>',unsafe_allow_html=True)
    order = list(strength.Theme if view == 'Strength' else ranking.Theme)
    choice=st.selectbox('Theme',order,key='rot_theme',label_visibility='collapsed')
    if choice in catalog:
        theme=catalog[choice];members=list(dict.fromkeys(theme['symbols']))
        leaders=leader_table(stocks,members)
        labels=_setup_labels(history,members)
        if not leaders.empty:leaders['Setup']=leaders.Symbol.map(labels).fillna('')
        if theme.get('proxy'):
            st.caption(f"ETF context proxy · {theme['proxy']}")
        if theme.get('source'):
            st.markdown(f"[Theme research source]({theme['source']})")
        st.caption(f"{theme['group']} · {len(members)} members"+(f" · {theme['context']}" if theme.get('context') else ''))
        st.markdown(leaders_table(leaders_view(leaders)),unsafe_allow_html=True)
        st.caption('Leader score ranks liquid members by relative strength over 2, 5 and 10 sessions. Review is a description, not an entry signal. Check any name on the Ticker Check page.')
    export = strength if view == 'Strength' else themes
    export = export.assign(Session=str(asof.date()), Mode=mode, Horizon=horizon, Catalog=THEME_CATALOG_VERSION)
    st.download_button('Export rotation CSV', export.to_csv(index=False),
                       file_name='Crescent_Theme_Rotation.csv', mime='text/csv')
    if job['failures']:
        with st.expander(f"Unavailable histories · {len(job['failures'])}"):
            st.markdown('<div class="wrap-table">'+table(pd.DataFrame([{'Symbol':k,'Reason':v} for k,v in job['failures'].items()]))+'</div>',unsafe_allow_html=True)
