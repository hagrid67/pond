import csv
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse


def test_official_historical_pond_fees_and_provenance() -> None:
    path = Path(__file__).resolve().parents[1] / 'prices' / 'pond-fees.csv'
    with path.open(encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))

    assert [int(row['year']) for row in rows] == list(range(2005, 2029))
    expected_season_prices = {
        2011: ('110.00', '55.00'),
        2012: ('115.00', '60.00'),
        2013: ('118.50', '62.00'),
        2014: ('121.50', '63.50'),
        2015: ('125.00', '66.00'),
        2016: ('125.00', '66.00'),
        2017: ('125.00', '66.00'),
        2018: ('125.00', '66.00'),
    }
    for row in rows:
        year = int(row['year'])
        if year in expected_season_prices:
            adult, concession = expected_season_prices[year]
            assert Decimal(row['adult_season_12m_gbp']) == Decimal(adult)
            assert Decimal(row['concession_season_12m_gbp']) == Decimal(concession)
            assert Decimal(row['adult_payg_gbp']) == Decimal('2.00')
            assert Decimal(row['concession_payg_gbp']) == Decimal('1.00')
            assert row['status'] == 'official_verified'
            assert row['effective_from'] == f'{year}-04-01'
            source_url = urlparse(row['source_url'])
            assert source_url.scheme == 'https'
            assert source_url.netloc == 'democracy.cityoflondon.gov.uk'
            assert source_url.path.endswith('.pdf')
            assert source_url.fragment in {'page=3', 'page=5'}
        else:
            assert row['status'] != 'official_verified'
            assert not row['source_url']
            assert not row['effective_from']
        if year == 2018:
            assert row['approval_url'] == (
                'https://democracy.cityoflondon.gov.uk/mgAi.aspx?ID=66661'
            )
        if year <= 2010:
            assert row['status'] == 'historical_assumption'
            assert Decimal(row['adult_season_12m_gbp']) == Decimal('110.00')
            assert Decimal(row['concession_season_12m_gbp']) == Decimal('55.00')


def test_official_historical_lido_fees_and_provenance() -> None:
    path = Path(__file__).resolve().parents[1] / 'prices' / 'lido-fees.csv'
    with path.open(encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))

    assert [int(row['year']) for row in rows] == list(range(2005, 2029))
    for row in rows:
        year = int(row['year'])
        if 2011 <= year <= 2026:
            assert row['status'] == 'official_verified'
            assert row['effective_from'].startswith(f'{year}-04-')
            source_url = urlparse(row['source_url'])
            assert source_url.scheme == 'https'
            assert source_url.netloc in {
                'democracy.cityoflondon.gov.uk',
                'www.cityoflondon.gov.uk',
            }
            if year <= 2025:
                assert Decimal(row['adult_season_1m_gbp']) > 0
                assert Decimal(row['concession_season_1m_gbp']) > 0
            else:
                assert row['adult_season_1m_gbp'] == ''
                assert row['concession_season_1m_gbp'] == ''
            assert Decimal(row['adult_season_6m_gbp']) > 0
            assert Decimal(row['concession_season_6m_gbp']) > 0
            assert Decimal(row['adult_season_12m_gbp']) > 0
            assert Decimal(row['concession_season_12m_gbp']) > 0
        elif year <= 2010:
            assert row['status'] == 'historical_assumption'
            assert Decimal(row['adult_season_6m_gbp']) == Decimal('100.00')
            assert Decimal(row['adult_season_12m_gbp']) == Decimal('136.00')
        else:
            assert row['status'] == 'proposed'



def test_activity_series_estimate_2026_from_general_rise() -> None:
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location(
        'price_chart', Path(__file__).resolve().parents[1] / 'scripts' / 'price-chart.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tennis = module.load_activity_series('topic', 'tennis_adult_court_hour')
    row = tennis[tennis['year'] == 2026].iloc[0]
    assert row['status'] == 'estimate' and row['price'] == round(11.10 * 1.045, 2)
    track = module.load_activity_series('topic', 'track_season_adult')
    assert track.loc[track['year'] == 2026, 'price'].iloc[0] == 150.0
    assert track.loc[track['year'] == 2027, 'status'].iloc[0] == 'proposed'
    angling = module.load_activity_series('angling', 'permit_fee_gbp')
    assert list(angling['price'].tail(2)) == [30.0, 50.0]
