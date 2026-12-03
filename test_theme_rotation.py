from crescent_feeds import generate_demo
from theme_rotation import analyze_rotation, theme_symbols
from terminal_view import theme_detail_table


def test_theme_symbols_never_expand_the_loaded_universe():
    loaded={'NVDA','AMD','SPY','UNKNOWN'}
    assert set(theme_symbols(loaded)).issubset(loaded)


def test_partial_basket_is_labelled_and_has_no_invented_session_return():
    frames,_=generate_demo()
    members=[s for s in frames if s!='SPY'][:2]
    assert len(members)==2
    themes=[{'name':'Test basket','group':'Test','symbols':members+['MISSING1','MISSING2']}]
    result=analyze_rotation(frames,{},themes)
    assert len(result)==1
    row=result.iloc[0]
    assert row['Coverage']=='2/4'
    assert row['Basket']=='PARTIAL BASKET'
    assert row['Session coverage']=='UNAVAILABLE'
    assert row['Today %'] is None
    assert row['Lifecycle'].startswith('PARTIAL /')
    assert 'MISSING1' in row['Members']
    html=theme_detail_table(result)
    assert 'member-missing' in html
    assert 'MISSING1' in html


def test_strength_filters_keep_global_rank_and_scale_and_omit_incomplete_members():
    import pandas as pd
    from rotation_cards import strength_table
    from rotation_engine import strength_metrics

    stocks = pd.DataFrame({'Symbol': ['A', 'B', 'C', 'D'], '1D %': [4., 2., -1., -1.]})
    themes = [
        {'name': 'First', 'group': 'Test', 'symbols': ['A', 'a', 'B'], 'proxy': 'SPY'},
        {'name': 'Second', 'group': 'Test', 'symbols': ['C', 'D']},
        {'name': 'Incomplete', 'group': 'Test', 'symbols': ['A', 'B', 'X']},
    ]
    ranking = strength_metrics(stocks, themes, 1)
    assert list(ranking.Theme) == ['First', 'Second', 'Incomplete']
    assert list(ranking.Members) == [2, 2, 3]
    assert list(ranking.Covered) == [2, 2, 2]
    assert pd.isna(ranking.iloc[-1].Return)
    full = strength_table(ranking)
    losers = strength_table(ranking, 'SECOND', 'Losers')
    assert 'left:50.00000%;width:50.00000%' in full
    assert '<td>2</td><th scope="row">Second</th>' in losers
    assert 'width:16.66667%' in losers
    assert 'First' not in losers
    assert 'No themes match' in strength_table(ranking, '[', 'All')


def test_dated_catalog_preserves_prior_definitions_and_separates_etfs():
    import csv
    from rotation_themes import THEMES, V74_THEMES, themes_as_of
    with open('etfs.csv', encoding='utf-8') as handle:
        etfs = {row['Symbol'] for row in csv.DictReader(handle)}
    assert themes_as_of(THEMES, '2026-12-02') == V74_THEMES
    assert themes_as_of(THEMES, '2026-12-03') == THEMES
    assert len({t['name'] for t in THEMES}) == len(THEMES)
    for theme in THEMES:
        assert len(set(theme['symbols'])) == len(theme['symbols'])
        assert not etfs.intersection(theme['symbols'])
        assert theme['proxy'] not in theme['symbols']
        assert theme['source']
