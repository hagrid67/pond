# Swimming finance data (Hampstead Heath Ponds and Lido)

Figures transcribed from Hampstead Heath, Highgate Wood and Queen's Park Committee
papers, 2014–2026. The PDFs are downloaded with
[`city-download.py`](../docs/city-download.md) and searched with
[`city-scan.py`](../docs/city-scan.md). Every row cites its source PDF (`source`,
relative to `col-pdfs/hhhwqp/`; `index.csv` there gives the URL) and page. Values
are whole pounds and positive (income is not shown in brackets). Fiscal years run
April–March.

| File | Contents |
| --- | --- |
| `swimming-income.csv` | Lido and Ponds income: budgets, actual to date, projected outturns, actuals, and annual review figures, one row per figure per report |
| `swimming-costs.csv` | Per-facility employee, operational and total costs and subsidy (annual reviews 2018/19–2022/23), plus later cost variances |
| `swimming-capital.csv` | Capital projects: Swimming Facilities Safety, Access & Security Improvements, and Lido photovoltaic panels |
| `heath-costs.csv` | Hampstead Heath-wide staff costs: salaries, NI, pension, totals and average headcount from the annual accounts (2017/18–2025/26), plus Direct/Indirect Employees budgets, projections and actuals from revenue reports |
| `endowment.csv` | Hampstead Heath Trust Fund endowment value, investment income, gains and the permitted contribution to running costs (2021/22–2026/27) |
| `endowment-history.csv` | Trust Fund endowment movement tables from each year's accounts 2013/14–2025/26 (opening, income, expenditure, transfers, gains/losses, closing by fund), totals stated elsewhere, payments to Heath running costs, Transfer Order caps, investment income and fees; anomalies explained in `note` and drawn by `--chart endowment` |
| `cwp.csv` | Cyclical Works Programme item lists (from `scripts/extract-cwp.py`, every list and printed subtotal checked): 2015/16–2017/18 bid lists, 2018/19 and 2020/21 approved lists, 2021/22 deferred and reserve lists, 2026/27 project list (notes in [cwp.md](cwp.md)) |
| `cwp-events.csv` | CWP evidence not in the lists: 2025/26 five-year programme forecasts, and reported starts, completions, slippage and outturn spend, matched to `--chart cwp-timeline` rows by `track` |
| `city-contribution.csv` | City's Cash / City's Estate funding of Hampstead Heath: amounts received (accounts 2016/17–2025/26), Total Net Expenditure budgets and outturns, the 2026/27 grant and its reconciliation, one-off NECR allocations, and City's Estate by-committee figures, with the exact wording and fund name each paper uses (notes in [funding-model.md](funding-model.md)) |
| `external-grants.csv` | External grants, donations and crowdfunding (cricket boards, CIL, City Bridge Trust, ponds donations, Heath Hands, HW&QP), plus internal City funding of the athletics track for comparison (`funder_type` = `City internal`) |
| `dams-project.csv` | Hampstead Heath Ponds Project (dam safety works under the Reservoirs Act 1975 / Flood and Water Management Act 2010, 2013–2017): approved budgets, cost estimates, spend to date, capitalised additions from the accounts and the City contribution in those years (`as_at` = month of the figure) |
| `angling.csv` | Angling permit fees (2020/21–2026/27), permits issued, warnings and court fines from constabulary reports; notes and timeline in [angling.md](angling.md) |
| `topics/` | Financial evidence for other Heath facilities and activities (zoo, tennis, bowling, track, sports clubs, litter, grounds, trees, playgrounds, outdoor gym, paths): raw evidence CSVs from `scripts/topic-finance.py`, curated `key-figures.csv`, and one summary per topic; overview in [topics/README.md](topics/README.md) |
| `swim-counts.csv` | Swims per year at the Ponds and Lido, where reported (used for cost and income per swim) |
| `swimming-maintenance.csv` | Cyclical Works Programme (CWP) items for Lido and bathing pond buildings, and maintenance cited in outturn reports |

[../docs/research-log.md](../docs/research-log.md) records the questions asked and findings in order.
[commentary.md](commentary.md) has working notes: summary tables, hypotheses
about the contradictions, and the planned set of charts.

## `swimming-income.csv` figures

| `figure` | Meaning |
| --- | --- |
| `latest_budget` | Latest approved budget in a quarterly revenue report |
| `actual_to_date` | Year-to-date actual at that report (period given in `note`) |
| `projected_outturn` | Year-end forecast at that report |
| `actual` | Prior-year actual, as restated in a later revenue report |
| `annual_review_actual` | Income in the annual Bathing Ponds and Lido review, net of booking fees and VAT |
| `outturn_derived` | Calculated from a stated budget and variance, not stated directly |
| `budget_change` | Stated change to next year's budget |

`facility` is `lido`, `ponds` or `ponds+lido` (combined figure only).

## `heath-costs.csv` columns

Same layout as the other files, but with `component` (`salaries`,
`national_insurance`, `employer_pension`, `total_staff_costs`, `average_headcount`,
`direct_employees`, `indirect_employees`) and a generic `value` with `unit`
(`gbp` or `people`). `figure` is `accounts_actual` for the audited staff-cost
note, otherwise as in `swimming-income.csv`. The accounts cover staff directly
working for the Hampstead Heath charity; they agree with the revenue reports'
Direct Employees actuals within about £25k.

## What the staff cost figures include

- **Heath staff costs (`heath-costs.csv`, accounts):** amounts paid to City of
  London employees directly working for the Hampstead Heath charity (salaries,
  employer NI, employer pension).
  - **Casual and seasonal lifeguards are included.** The Q3 2025/26 report explains
    the Direct Employees overspend as "more casual lifeguards needed", and the
    accounts' totals match the Direct Employees actuals (2022/23: £5,010,498 vs
    £5,010,658; 2023/24: £5,404,040 vs £5,404,039).
  - **Not included:** contracted or agency services (e.g. Parkguard security
    officers), which are bought in under supplies and services; central support
    staff recharged to the charity; and Indirect Employees (training, recruitment).
  - The headcount is an average number of people directly working for the charity.
    The papers don't say how casual staff are counted in it.
- **Swimming staff costs (`swimming-costs.csv`, annual swimming reviews 2020/21–2022/23):**
  "Employee Costs" for the Ponds and Lido. The reviews don't define the term.
  They describe permanent, fixed-term and casual lifeguards and stewards, so the
  figures are assumed to cover all of them, but this isn't confirmed.

## `city-contribution.csv` columns

| Column | Meaning |
| --- | --- |
| `scope` | `Hampstead Heath charity`, `HH+HW+QP committee` (pre-2025 budget/outturn tables and City's Estate by-committee tables include Highgate Wood and Queen's Park) or `Natural Environment charities` |
| `measure` | `contribution_received` (accounts), `total_net_expenditure`, `net_expenditure_incl_cwp`, `city_estate_net_expenditure`, `grant_total`, `core_grant_local_risk`, `additional_grant_*`, `grant_movement` (Appendix 2 reconciliation rows; signed, they sum to the 2026/27 grant), one-off allocations |
| `figure` | `original_budget`, `latest_budget`, `projected_outturn`, `final_budget`, `outturn`, `actual`, `accounts_actual`, `accounts_draft`, `proposed`, `allocated` |
| `wording` | The paper's own label or sentence for the figure |
| `fund_source` | Fund named in that paper (`City's Cash`, `City's Estate`), blank if none |
| `committee` | Folder under `col-pdfs/` holding `source` (`hhhwqp` or `finance`) |

Budget tables in £000 are converted to pounds; brackets (net expenditure) are dropped.

## Ponds Project (dams) notes

- **Budget history:** £15.2m ±20% at 2010 prices (Court of Common Council, July 2011);
  estimate £21.2m at Gateway 5 (Jan 2015), when the allocation was £18.54m and a
  further £2.66m was requested; revised budget £21,161,334 (Sep 2015).
- **Spend:** the accounts capitalise £19.74m by March 2017 (including £0.54m work in
  progress at April 2013, assumed to be the project). Works started on site 13 April
  2015 and finished 12 October 2016.
- **Final cost:** the Gateway 7 closure report (Sept 2018) was considered in the
  non-public part of the meeting, so no final cost is published in these papers.
  Staff and other revenue costs (e.g. the £144k Ponds Project education programme)
  are not in the capitalised figure.

## Endowment consistency

Each year's own fund movement table adds up, and from 2015/16 to 2018/19 the
endowment's "expenditure" equals the payment to the Heath plus investment fees to the
pound. The anomalies are:

- **2014/15 restatement:** the opening permanent endowment is £310,643 below the
  2013/14 closing figure, because £684,493 was split out as an expendable endowment
  (Barratt bequest) and prior figures were restated.
- **2014/15 draw on capital:** £336,847 was taken from the permanent endowment
  "towards the operational costs" (allowed by the Transfer Order).
- **2018/19 transfer:** £166,821 of surplus income was transferred to unrestricted funds.
- **2021/22 narrative:** the text says £34,358,804 of endowment funds; the table (and
  the next year's accounts) say £34,551,690.
- **2023/24 comparative in the 2024/25 accounts:** the 2023/24 column reuses 2024/25
  movements (£203,267 fees, £2,656,718 gains), so it does not add up (checked against
  the page image).
- **2025/26:** the opening permanent endowment is £188,949 above the 2024/25 closing,
  and unspent investment income (£1.12m) is now counted inside "Total endowment funds"
  (£44.21m); the balance sheet gives £43.10m and the narrative £42.15m (permanent only).
- **Fees:** from 2022/23 investment management fees are charged to the permanent
  endowment's capital rather than met from its income.

## Known contradictions and gaps

- **2022/23 split:** the annual review gives Ponds £823,352 and Lido £684,548.
  The later revenue reports give actuals of Ponds £176,043 and Lido £1,341,174.
  The totals agree within £10k, but the split doesn't. The Ponds "actual" equals the
  P9 actual-to-date, and the P9 report notes that some Lido income "could relate to
  Ponds".
- **2024/25 Ponds:** the April–December actual to date was £786,353, but the
  restated full-year actual is £214,726. This again suggests income was reallocated
  between lines.
- **2025/26 Lido budget:** the budget estimates add £100k to the £850k 2024/25 budget,
  but the 2025/26 budget is £1,104,000.
- **Format change:** after Q3 2025/26 (Feb 2026), reports give only a combined
  Lido + Ponds figure. From 2026/27, swimming sits inside "Trading" in the charity
  (SOFA) format.
- **Swim counts:** the Nov 2023 performance measures give "visitors recorded" of
  Lido 181,372 and Ponds 280,137 without stating the period, so they are not
  included.
- **2022/23 annual swimming review totals:** the Totals column for employee costs
  (1,293,595) and operational costs (237,161) doesn't equal Ponds + Lido (1,319,595 and
  253,161), although total expenditure does. The CSV keeps the per-facility figures.
- **Heath headcount 2024/25:** 78 in the 2024/25 accounts, restated as 88 in the
  2025/26 accounts.
- **Missing years:** no per-facility income or costs were found for 2019/20. The
  annual reviews with staff and running costs stop after 2022/23.
- **Capital project:** budget figures between Feb 2023 (£775,705 estimated cost)
  and Oct 2025 (£1,010,654) weren't found in these committee papers. The increase
  was presumably approved elsewhere (for example a Projects Sub-Committee).
  The 2025 and 2026 capital figures come from OCR of image tables.
