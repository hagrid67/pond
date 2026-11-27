import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'city-chart.py'
spec = importlib.util.spec_from_file_location('city_chart', SCRIPT)
city_chart = importlib.util.module_from_spec(spec)
spec.loader.exec_module(city_chart)


def test_budget_hierarchy_matches_published_subtotals() -> None:
    income, expenditure = city_chart.income_tree(), city_chart.expenditure_tree()
    assert city_chart.validate(income) == []
    assert city_chart.validate(expenditure) == []
    assert income.value == expenditure.value == 12_917_000


def test_simplify_preserves_values_at_every_column() -> None:
    expenditure = city_chart.expenditure_tree()
    display = city_chart.simplify(expenditure, 3, expenditure.value, 0.025)
    for column in city_chart.columns_of(display, 1).values():
        assert sum(node.value for node in column) == expenditure.value


def test_income_contradictions_flag_split_change_and_actual_below_year_to_date() -> None:
    estimates = city_chart.with_combined(city_chart.load_income(city_chart.DEFAULT_INCOME_DATA))
    flags = city_chart.find_contradictions(city_chart.drop_repeats(estimates))
    flagged = {(e.facility, e.fiscal_year, e.value): reason for e, reason in flags.items()}

    assert flagged[('ponds', '2022/23', 176_043)] == '≠ £823k (Jul 2023)'
    assert flagged[('ponds', '2024/25', 214_726)] == '< YTD £786k (Feb 2025)'
    # The combined 2022/23 totals agree within the tolerance, so they are not flagged.
    assert not any(key[:2] == ('combined', '2022/23') for key in flagged)


def test_with_combined_sums_lido_and_ponds_from_the_same_report() -> None:
    estimates = city_chart.with_combined(city_chart.load_income(city_chart.DEFAULT_INCOME_DATA))
    q3_2024 = [e for e in estimates if e.facility == 'combined' and e.fiscal_year == '2024/25'
               and e.figure == 'projected_outturn' and str(e.report_date) == '2025-02-04']
    assert [e.value for e in q3_2024] == [2_045_000]


def test_per_swim_figures_join_costs_income_and_swims() -> None:
    finance = city_chart.FINANCE_DIR
    figures = city_chart.per_swim_figures(
        city_chart.read_rows(finance / 'swimming-costs.csv'), city_chart.read_rows(city_chart.DEFAULT_INCOME_DATA),
        city_chart.read_rows(finance / 'swim-counts.csv'),
    )
    by_key = {(f['facility'], f['year']): f for f in figures}
    ponds = by_key[('ponds', '2022/23')]
    assert (round(ponds['cost'], 2), round(ponds['one_off'], 2), round(ponds['income'], 2)) == (3.09, 0.95, 2.23)
    # Combined 2020/21 sums both facilities' costs and annual-review income.
    combined = by_key[('ponds+lido', '2020/21')]
    assert (round(combined['cost'], 2), round(combined['income'], 2)) == (8.86, 3.38)
    # 2025/26 has swims and a projected income but no published costs.
    assert by_key[('ponds', '2025/26')]['cost'] is None


def test_maintenance_items_are_grouped_by_building() -> None:
    assert city_chart.maintenance_building('Highgate Ponds - Mens Bathing Pond Toilets - ROOF') == "Men's Pond"
    assert city_chart.maintenance_building('Kenwood - Ladies Bathing Pond Building - POOL LIFT') == "Ladies' Pond"
    assert city_chart.maintenance_building('Hampstead Heath - TEST OF ALL INLET/OUT PIPES & VALVES (PONDS)') == (
        'All ponds: infrastructure')


def test_staff_series_estimates_swimming_staff_from_heath_growth() -> None:
    finance = city_chart.FINANCE_DIR
    data = city_chart.staff_series(city_chart.read_rows(finance / 'heath-costs.csv'),
                                   city_chart.read_rows(finance / 'swimming-costs.csv'))
    assert data['heath']['2024/25']['average_headcount'] == 88  # restated value from the later accounts
    assert round(data['shares']['2022/23'], 3) == 0.263
    estimate = data['estimates']['2025/26']
    assert (round(estimate['central'] / 1000), round(estimate['low'] / 1000), round(estimate['high'] / 1000)) == (
        1560, 1325, 1826)


def test_sankey_swimming_staff_estimate_matches_staff_chart() -> None:
    estimate = city_chart.swimming_staff_estimate()
    assert estimate['year'] == '2025/26'
    assert (round(estimate['low'] / 1000), round(estimate['central'] / 1000), round(estimate['high'] / 1000)) == (
        1325, 1560, 1826)


def test_split_employees_into_swimming_and_other_staff() -> None:
    expenditure = city_chart.expenditure_tree()
    city_chart.split_employees(expenditure, 1_826_000)
    display = city_chart.simplify(expenditure, 3, expenditure.value, 0.025)
    employees = next(node for node in display.children[0].children if node.label == 'Employees')
    assert [(child.label, child.value) for child in employees.children] == [
        (city_chart.SWIMMING_STAFF_LABEL, 1_826_000), ('Other staff', 3_964_000)]
    assert display.value == 12_917_000


def test_cwp_sites_and_published_total() -> None:
    assert city_chart.cwp_site('Highgate Ponds - Mens Bathing Pond Toilets - ROOF REPLACEMENT') == "Men's Pond"
    assert city_chart.cwp_site('Parliament Hill Fields - Bowling Green Mens Pavilion - ROOF REPLACEMENT') == (
        'Bowling Green')
    assert city_chart.cwp_site('Kenwood - Ladies Bathing Pond Building - POOL LIFT REPLACEMENT') == "Ladies' Pond"
    assert city_chart.cwp_site('Kenwood - Kenwood Yard - DRAINAGE OVERHAUL') == city_chart.CWP_MISC
    items = city_chart.cwp_items(city_chart.read_rows(city_chart.FINANCE_DIR / 'cwp.csv'), '2026/27')
    assert sum(item['value'] for item in items) == 1_510_000
    assert sum(item['value'] for item in items if item['site'] == 'Lido') == 510_000


def test_contribution_series_uses_heath_only_rows_and_sums_grant() -> None:
    received, grant, markers, spend = city_chart.contribution_series(
        city_chart.read_rows(city_chart.FINANCE_DIR / 'city-contribution.csv'))
    assert received['2022/23'] == (4841585, "City's Cash", False)
    assert received['2023/24'][1] == "City's Estate"
    assert received['2025/26'][2] is True
    assert sum(grant.values()) == 5478000
    assert markers['original_budget']['2024/25'] == 3490000
    assert spend['2023/24'] == {'cwp_expenditure': 699000, 'capital_additions': 3233214}


def test_dams_series_totals_capitalised_ponds_project_spend() -> None:
    budgets, estimates, spent, additions, contribution, wip = city_chart.dams_series(
        city_chart.read_rows(city_chart.FINANCE_DIR / 'dams-project.csv'))
    assert [v for _, v in budgets] == [15200000, 18540000, 21161334]
    assert additions['2016/17'] == 6781793
    assert wip + sum(additions.values()) == 19743363
    assert contribution['2015/16'] == 14844061


def test_endowment_checks_flag_restatements_and_bad_comparative() -> None:
    table, totals, _ = city_chart.endowment_series(
        city_chart.read_rows(city_chart.FINANCE_DIR / 'endowment-history.csv'))
    issues = city_chart.endowment_checks(table, totals)
    text = ' | '.join(f'{fy} {msg}' for fy, msg in issues)
    assert '2014/15 permanent opening 28,563,637' in text
    assert '2025/26 permanent opening 38,667,859' in text and '+188,949' in text
    assert '2021/22 narrative total 34,358,804' in text
    assert 'comparative table' in text and '36,860,766' in text
    assert len(issues) == 5


def test_load_march_index_reads_ons_march_values() -> None:
    rpi = city_chart.load_march_index('rpi')
    assert rpi[2014] == 254.8 and rpi[2026] == 411.4
    assert city_chart.load_march_index('cpih')[2014] == 99.3


def test_cwp_timeline_tracks_items_across_lists() -> None:
    assert city_chart.cwp_track('Parliament Hill Fields - FIRE ALARM REPLACEMENT LIDO INFORMATION CENTRE') == (
        'Lido', 'Lido info centre fire alarm')
    assert city_chart.cwp_track('Kenwood - Kenwood Yard - DRAINAGE OVERHAUL') is None
    tracked, _, events, list_years = city_chart.cwp_timeline_series(
        city_chart.read_rows(city_chart.FINANCE_DIR / 'cwp.csv'),
        city_chart.read_rows(city_chart.FINANCE_DIR / 'cwp-events.csv'))
    fabric = tracked[('Lido', 'Lido fabric repairs')]
    assert [fabric[y][0][1] for y in ('2015/16', '2017/18', '2018/19', '2025/26')] == [100000, 60000, 120000, 36000]
    assert '2019/20' not in list_years and '2022/23' not in list_years
    assert any(e[1] == 'Jetty & decking' and e[2] == 'completed' for e in events)


def test_topic_finance_fiscal_year_uses_april_start() -> None:
    import importlib.util
    spec = importlib.util.spec_from_file_location('topic_finance', city_chart.REPO_ROOT / 'scripts' / 'topic-finance.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.fiscal_year('2026-02-03') == '2025/26'
    assert module.fiscal_year('2026-05-12') == '2026/27'
