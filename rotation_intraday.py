"""Overlay timestamped session quotes on point-in-time daily baselines."""
import pandas as pd
from rotation_engine import stock_metrics, normalize, WINDOWS
from session_validity import calendar, today_session
from ticker_check import number


def session_quotes_from_bars(frames, now, premarket=False):
    """Use completed, same-session five-minute bars from the requested session only."""
    bounds = today_session(now)
    if bounds is None:
        return {}
    opened, closed = bounds
    lower = opened.normalize() + pd.Timedelta(hours=4) if premarket else opened
    upper = opened if premarket else closed
    quotes = {}
    for symbol, frame in frames.items():
        if frame.empty or frame.index.tz is None:
            continue
        ends = frame.index + pd.Timedelta(minutes=5)
        usable = frame[(frame.index >= lower) & (ends <= min(now, upper))]
        if not usable.empty:
            stamp = (usable.index[-1] + pd.Timedelta(minutes=5)).timestamp()
            quotes[symbol] = {'close': usable.Close.iloc[-1], 'time': stamp,
                              'last_bar_update_time': stamp}
    return quotes


def intraday_metrics(history, quotes, benchmark, now, premarket=False):
    bounds = today_session(now)
    if bounds is None:
        return pd.DataFrame(), None
    opened, closed = bounds
    start = opened.normalize() + pd.Timedelta(hours=4) if premarket else opened
    end = opened if premarket else closed
    if not start <= now < end:
        return pd.DataFrame(), None

    cal = calendar()
    previous = cal.previous_session(pd.Timestamp(opened.date()))
    prior = {}
    for symbol, raw in history.items():
        frame = normalize(raw)
        if not frame.empty:
            prior[symbol] = frame[frame.index.date < opened.date()]
    stocks, _ = stock_metrics(prior, benchmark)
    if stocks.empty:
        return stocks, None

    valid = {}
    for symbol, quote in quotes.items():
        try:
            stamp = pd.Timestamp(float(quote['last_bar_update_time']), unit='s', tz='UTC')
            session = pd.Timestamp(float(quote['time']), unit='s', tz='UTC').tz_convert(opened.tz)
            price = number(quote.get('close'))
            if session.date() != opened.date() or not start <= stamp <= now:
                continue
            if (now - stamp).total_seconds() > 1800 or price is None or price <= 0:
                continue
            valid[symbol] = (price, stamp)
        except (KeyError, ValueError, TypeError, OverflowError):
            continue
    if benchmark not in valid:
        return pd.DataFrame(), None
    anchor = valid[benchmark][1]
    anchor_frame = prior[benchmark].loc[:previous] if benchmark in prior else pd.DataFrame()
    if anchor_frame.empty:
        return pd.DataFrame(), None
    # Actual market sessions, with holes kept visible on each member's window.
    first = anchor_frame.index[max(0, len(anchor_frame) - 45)]
    sessions = cal.sessions_in_range(first, previous).tz_localize(None)
    for i, row in stocks.iterrows():
        symbol = row.Symbol
        q = valid.get(symbol)
        frame = prior.get(symbol)
        closes = frame.Close.reindex(sessions) if frame is not None else pd.Series(dtype=float)
        if (q is None or abs((q[1]-anchor).total_seconds()) > 300 or closes.empty
                or pd.isna(closes.iloc[-1]) or closes.iloc[-1] <= 0):
            stocks.loc[i, 'Data'] = 'Session price unavailable / stale'
            stocks.loc[i, 'Complete 10D'] = False
            for n in WINDOWS:
                stocks.loc[i, f'{n}D %'] = float('nan')
            continue
        price, stamp = q
        stocks.loc[i, 'Price'] = price
        stocks.loc[i, 'Bar date'] = str(opened.date())
        stocks.loc[i, 'Data'] = 'OK'
        stocks.loc[i, 'Complete 10D'] = len(closes) >= 10 and bool((closes.iloc[-10:] > 0).all())
        for n in WINDOWS:
            window = closes.iloc[-n:]
            stocks.loc[i, f'{n}D %'] = (price-window.iloc[0])/window.iloc[0]*100 if len(window) == n and (window > 0).all() else float('nan')
        stocks.loc[i, 'Quote ET'] = stamp.tz_convert(opened.tz).isoformat(timespec='seconds')
    b = stocks[stocks.Symbol.eq(benchmark)]
    if b.empty or b.iloc[0].Data != 'OK':
        return pd.DataFrame(), None
    for n in WINDOWS:
        stocks[f'RS {n}D pp'] = stocks[f'{n}D %'] - b.iloc[0][f'{n}D %']
    return stocks, anchor.tz_convert(opened.tz)
