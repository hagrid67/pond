# Research log: prices, City of London papers and Heath finances

A record of the questions asked and the findings, in order. Prompts in
**Part B** are quoted verbatim. **Part A** covers the earlier part of the work,
whose prompts survive only in session notes; those prompts are paraphrased.
Figures cite the committee papers by meeting folder and item, for example
`2026-0203/12` (`col-pdfs/hhhwqp/2026-0203/12-…pdf`). Page-level references are in
the CSVs under [finance/](../finance/README.md).

## Part A: earlier work (prompts paraphrased)

### Ponds and Lido price charts (`scripts/price-chart.py`)

- **Run and annotate the bathing ponds price chart.** Arrows and labels added to the
  four ticket-price lines. Use `./ve312pond/bin/python` for everything (recorded in
  `.github/copilot-instructions.md`).
- **Compare prices with inflation.** ONS RPI (CHAW), CPI (D7BT) and CPIH (L522)
  downloaded into `inflation/`. The chart uses monthly index values and forecasts to
  May 2029 at the latest annual rate.
- **Verify historical tariffs.** Official City of London fee schedules confirmed
  annual tickets of £110/£55 (2011), £115/£60 (2012), £118.50/£62 (2013),
  £121.50/£63.50 (2014) and £125/£66 (2015–2018), and PAYG £2/£1 (2011–2018).
  2005–2010 were back-filled with the earliest verified price (£110/£55) as an
  assumption. Source PDFs are archived in `col-pdfs/`.
- **Effective dates.** Every schedule runs from 1 April (8 April in 2026), so the
  charts align on April.
- **Chart options added:** sub-charts, step lines, labels for rises over 10%,
  `--start-year`, `--rpi`/`--cpih` with base years, output filenames that reflect
  the options, `--geometric` (2027 price as the geometric mean of 2026 and 2028),
  `--lido` (three panels: 12-month, peak and off-peak), `--core`, `--monthly`
  (rolling monthly tickets, exactly +20% over the 12-month price for Ponds and
  Lido, +19.8% for the combined ticket after rounding), `--ponds`, `--upload` and
  `--figsize`.
- **Lido prices.** `prices/lido-fees.csv` was built from the 2019–2026 fee schedules.
  The 2026 Swim Forum proposals are in `prices/proposals-2026.csv`.
- **Google Drive upload.** `scripts/upload-charts-drive.py` uploads to
  SwimForum-2026/charts. Later it gained an `upload-timestamp` file, so only new
  charts are uploaded, and `--force` to upload them all.

### Committee papers: download, scan and charts

- **Download committee papers.** `scripts/city-download.py` mirrors the ModernGov
  archive per meeting, with an `index.csv`. Presets cover HHHWQP, HHCC, Finance and
  RAS. `scripts/city-scan.py` searches the papers with regex topics and caches the
  extracted text, with optional OCR.
- **Swimming finance charts.** `scripts/city-chart.py` draws the budget Sankey,
  swimming income forecasts, costs vs income, cost per swim, the capital project and
  maintenance. Data and caveats are in `finance/*.csv` and
  [finance/commentary.md](../finance/commentary.md).
- **Benchmark charts.** Ponds and Lido are emphasised, with guide lines at the
  proposed 2028 prices.
- **Heath staff costs and the 266k lifeguard overspend.** The overspend was added to
  the estimate band, and the timing and size of the employer NI rise were labelled.
  Staff costs in the accounts include casual and temporary staff such as lifeguards,
  but not contracted security. The summer 2026 Lido security response was noted
  ([commentary.md](../finance/commentary.md)).
- **Sankey.** Larger labels. "Net expenditure" is the cost the City covers.
  Employees are split into Swimming staff (HMPA estimate £1.83m, with ticks at
  £1.32m, £1.56m and £1.83m) and other staff.
- **Lifeguard and Heath salaries.** The papers publish no lifeguard pay. Corporate
  pay scales are summarised in commentary.md.
- **Endowment size and income.** The 1989 £15m Trust Fund was worth about £44m by
  2026. It pays a capped contribution of about £1.4–1.5m a year to running costs.
- **Men's Pond maintenance items.** The 2026/27 Cyclical Works Programme (CWP) has
  £49k across 7 items; the items and costs are listed in commentary.md.
- **CWP pie charts.** `scripts/extract-cwp.py` builds `finance/cwp.csv`;
  `--chart cwp` draws the pies, with notes in [finance/cwp.md](../finance/cwp.md):
  - The 2020/21 list is actual spending (£778,200).
  - The 2021/22 lists are deferred items and a reserve list, not funded projects.
  - The 2026/27 list (£1.51m) is planned.
  - cwp.md also traces the Men's Pond diving board and jetty history.
- **Switching to a cheaper model for chart work.** Possible: start a fresh session
  that points at these docs, so the lost context is small.

## Part B: recent prompts (verbatim)

### City contribution, the new funding model, and grants (23 Nov 2026)

> Check that we have downloaded all the latest meeting docs / reports from the HHHHWQP
> meetings since October, and download any we have missed. In the 3 Feb 2026 HHHWQP
> meeting in the Heath Operational Budget it says the city contributed (or was
> projected to contribute) £7.06m pounds. We understand the "new funding model" is
> going to set a declining level of funding going forward. Can you find any
> statements about what this is going to be, or a formula, and the wording used to
> refer to it? Extract from the previous years any statements about each year's
> contribution. … Record these in a CSV, with the source doc, and the wording they
> use to describe the contribution, eg do they sometimes call it "local risk"? If
> possible include the source of the funds - I think this is always the City's
> Estate Fund, and this was previously known as "City's Cash". But please list any
> aberrations. Extract any mentions of external grants - eg I think they got external
> funding from Sport England for the resurfacing of the running track.

- **New papers:** nothing new since October; the next meeting is on 1 Feb 2027.
- **No formula has been published.** The Grant Funding Model (GFM) principles paper
  was taken in private at HHHWQP (8 Dec 2025) and at the Finance Committee
  (13 Jan 2026).
- **The 2026/27 grant from City's Estate is £5.478m.** That is 9.42% (£340k) less
  than 2025/26. It is made up of the Core Grant (Local Risk) of £1.828m, plus
  Additional Grants of £1.956m for City Surveyor works and £1.694m for recharges and
  support services. The core grant is last year's core grant plus a 3% uplift and
  adjustments (`2026-0203/12` appendix 2).
- **Future years:** the grant is "fixed" for a three-year grant period, and a
  baseline increase is "extremely unlikely" in years 2 and 3 (`2026-1027/11`). So
  the funding is flat in cash terms, which is a decline in real terms.
- **The £7.06m** is the Q3 2025/26 projected outturn of Total Net Expenditure.
- **Wording:**
  - The accounts say "contribution towards the running costs of the charity".
  - Outturn reports say "deficit funding".
  - From 2026/27 the papers say "grant funding", "Core Grant (Local Risk)" and
    "Additional Grant".
  - "Local risk" means the budget Heath managers control; it is not the City
    contribution.
- **Source fund:** always City's Cash, renamed City's Estate (the accounts change
  name between 2022/23 and 2023/24).
- **Other aberrations:**
  - Budget tables before 2025 cover the whole committee (Heath plus Highgate Wood
    and Queen's Park).
  - Some years include capital funding.
  - Bases are restated between papers.
- **Grants:** no Sport England grant for the athletics track. The £2m resurfacing
  was a City capital bid; Sport England and others were only to be approached. The
  external money found is small: cricket boards (£46,845 and £23,000), Barnet CIL
  (£65k), and pond and playground donations.
- **Outputs:**
  - [finance/city-contribution.csv](../finance/city-contribution.csv)
  - [finance/external-grants.csv](../finance/external-grants.csv)
  - [finance/funding-model.md](../finance/funding-model.md)

### Finance Committee papers

> Create a folder tree for downloading the Finance Committee papers and code to
> support downloads in a similar way to the hhhwqp. Download papers from 2025 and 2026.

- Downloaded with `city-download.py --committee finance --years 2025-2026`: 15
  meetings and 265 files, saved under `col-pdfs/finance/`.
- The City's Estate tables by committee add Hampstead, Queen's Park and Highgate
  Wood figures: £9.3m (2025/26 budget) and £8.4m (2026/27 original budget).

### City contribution chart

> Write the code to make a chart of the city contributions. … You could perhaps label
> the name change of the fund in 23/24. Run the chart and upload it.

- `--chart contribution` draws `charts/city-contribution.png`. Bars show the amount
  received each year, coloured City's Cash or City's Estate, with the rename marked.
  2026/27 shows the grant split into its parts.
- Every bar except 2026/27 is the total actually received. 2026/27 is the budgeted
  grant.

> Can you glean how much was spent on capital projects and cyclical works in 23/24
> and 25/26? You have illustrated it with cross-hatching which appears to cover the
> whole contribution.

- **2023/24:** received £8.59m. Of that, CWP was £0.70m and capital additions
  £3.23m (athletics track, swimming facilities, Mixed Pond rewire, vehicles),
  leaving about £4.66m for other costs.
- **2025/26:** received £8.25m. CWP was £3.57m (budgeted at £1.71m originally) and
  capital additions £0.24m, leaving about £4.44m.
- The bars are now split into CWP (hatched), capital additions and the remainder.

> the .venv seems to be missing google packages - what should I install? Give me the
> command for the upload please, including the full path to the python.

- The project environment is `ve312pond`, which already has the Google packages.
  Run `/home/jeremy/projects/pond/ve312pond/bin/python scripts/upload-charts-drive.py`
  (add `--force` to upload all charts, or `--reauth` to sign in again).

> Please explain again why we have £7.06m in the hh-budget-sankey chart for 25/26,
> but in city-contribution we have £8.25m for 25/26.

- Both are Total Net Expenditure. The Sankey uses the Q3 projected outturn
  (£7,058k). The outturn was £8,246k, and the accounts show £8,250,811 received.
- The £1.19m gap (£000):
  - Heath operations: +340
  - CWP: +617
  - Recharges: +284
  - City Surveyor repairs: −70
  - Central risk: +17

### Ponds Project (dams), 2014–2018 papers

> Download the 5 previous years from HHHWQP (if available). Scan for evidence of the
> "dams project" … Create a CSV to summaries dam works expenditure, with the usual
> references to source documents. Create a chart.

- **Download:** 25 meetings (2014–2018), about 640 PDFs.
- **Budget history:**
  - Jul 2011: £15.2m ±20% at 2010 prices.
  - Jan 2015: estimate £21.2m against an £18.54m allocation, with £2.66m more
    requested.
  - Sep 2015: revised budget £21,161,334.
- **Works:** on site from 13 Apr 2015 to 12 Oct 2016.
- **Capitalised spend:** £1.06m (2013/14), £2.70m (2014/15), £8.67m (2015/16) and
  £6.78m (2016/17), plus £0.54m earlier work in progress. Total £19.74m.
- **No published final cost:** the Gateway 7 closure report (Sept 2018) was taken
  in private.
- This explains the high City contributions of £14.84m (2015/16) and £11.99m
  (2016/17).
- **Outputs:** [finance/dams-project.csv](../finance/dams-project.csv) and
  `--chart dams`. The contribution chart now starts in 2012/13.

> tell me the legislation wihch prompted the dam reinforcement works

- The Reservoirs Act 1975, as amended by the Flood and Water Management Act 2010. In
  Jan 2014 the papers say the 2010 Act "had changed the threshold for what
  constituted high risk reservoirs and dams down to the requirement to prevent even
  one loss of life in the event of failure".
- **Design standard:** ICE (Institution of Civil Engineers) floods and reservoir
  safety guidance, with the statutory Panel Engineer inspecting the dams.
- **Constraint:** the Hampstead Heath Act 1871 duty to preserve the Heath's natural
  aspect.
- **Objectors:** argued there was no legal basis for works at that scale; there was
  also a judicial review.

> Can you tell if all the dams project funding came from city's cash / estate fund or
> was any funding taken from the Heath Endowment (beyond the usual income)

- **City's Cash funded it.** The accounting policy says City's Cash "provides grant
  funding for certain capital works". The £2.66m overrun was requested "from the
  City's Cash provisions for new schemes". In 2016/17 the City's "Funding for
  Capital" income was £6,781,793, matching that year's project spending.
- **The endowment wasn't used.** It paid only income to running costs and had no
  transfers out during the project.
- **The one draw on endowment capital** (£336,847 in 2014/15) was described as
  "towards the operational costs".

### Endowment history and consistency

> Provide a chart of the level of the endowment, and the dividend / income paid out,
> and any other outgoings, over the available years downloaded. Illustrate whether
> the available figures are consistent or where there is an anomaly.

- **Value:** the endowment went from £28.9m (2014) to £44.2m (2026). It lost £6.3m
  in the March 2020 crash.
- **Payments:** about £1.1–1.5m a year goes to running costs, plus £0.16–0.23m in
  investment fees.
- **What is consistent:**
  - Each year's own fund-movement table adds up.
  - In 2015/16–2018/19 the endowment's spending equals the payment to the Heath plus
    fees, to the pound.
- **Anomalies:**
  - 2014/15: the opening balance is restated −£310,643 (Barratt bequest split out),
    and £336,847 was drawn from capital.
  - 2018/19: £166,821 of surplus income was transferred to the Heath.
  - 2021/22: the narrative says £34,358,804, the table £34,551,690.
  - 2023/24: the comparison table printed in the 2024/25 accounts reuses 2024/25
    movements, so it doesn't add up. Confirmed from the page image.
  - 2025/26: the opening balance is +£188,949 above the prior closing figure, and
    three different totals are given (£44.21m, £43.10m and £42.15m).
  - From 2022/23 fees are charged to the endowment's capital.
- **Outputs:**
  - [finance/endowment-history.csv](../finance/endowment-history.csv)
  - `--chart endowment`
  - Notes in [finance/README.md](../finance/README.md#endowment-consistency)

### Endowment against inflation

> Add dashed lines for RPI and CPI-H inflation to the heath endowment value chart,
> rebased to the first available value (I see £28.9m in 2013/14; pick an appropriate
> month; add notes to the legend.)

- **Rebasing:** both lines start at the 31 March 2014 value (£28.87m) and use March
  index values each year, to match the 31 March year-end. Sources are ONS RPI CHAW
  (254.8 → 411.4) and CPIH L522 (99.3 → 140.8).
- **By March 2026:** RPI-adjusted £46.6m, CPIH-adjusted £40.9m, against an actual
  £44.2m (£43.1m excluding unspent income). The endowment has beaten CPIH but not RPI.
- **Display:** the lines and their end labels are drawn at 50% opacity.
- **Caveat:** the 2013/14 figure is from before the restatement. The 2014/15
  accounts restate it as £28.56m permanent plus £0.68m expendable, £29.25m in total.
  Against later totals that include the expendable fund, the £28.87m base is about
  £0.37m (1.3%) low, so the inflation lines would end about 1.3% higher.

### CWP timing and cycle

> I note that the CWP costs appearing in the "swimming buildings" chart are for 21/22
> and 26/27 which are 5y apart. Is there any indication of when these works are
> actually performed? Is there any CWP information available in earlier years? Does
> it run for a 5y cycle?

- **The five-year gap is coincidence:** those are just the two Heath lists found
  with full item detail.
- **Cycle:** the CWP was an annual bid (each list is for the coming financial year,
  drawn from 20-year maintenance plans), then a three-year rolling programme from
  about 2018, then a City Estate five-year programme from 2024/25 (2026/27 is
  Year 3).
- **When works happen:** no list gives completion dates. Rephasing, slippage and
  repeat items show many works happen a year or more late. For example, the Lido
  fire alarm (£36k) was listed in 2020/21 and is still on the 2026/27 list (£55k).
- **Earlier lists:** bid lists for 2015/16, 2016/17, 2017/18 and 2018/19 were found
  in the 2014–2018 papers. Details are in
  [finance/cwp.md](../finance/cwp.md#timing-earlier-lists-and-the-programme-cycle).

### CWP lists and timeline chart

> Yes please add them to the CWP csv and provide a CWP timeline chart in addition to
> the existing ones. Try to indicate where information is missing, or where items
> have been moved between years, when items are introduced, when their estimate or
> budget changes, and where possible, when they are completed.

- **`cwp.csv`:** now has seven lists (608 items). The 2015/16–2018/19 lists come
  from a new column parser in `extract-cwp.py`; all 17 printed subtotals match. The
  2016/17 list is OCR'd.
- **`cwp-events.csv`:** 13 dated pieces of evidence from outside the lists:
  - 2025/26 forecasts;
  - Lido café works due to finish May 2015;
  - Lido roof works started March 2018;
  - café/Lido works slipped to 2018/19;
  - Covid delays in 2020;
  - Men's Pond works rephased in 2022/23;
  - Men's Pond jetty (£32k) and Ladies' showers/kitchen (£57k) spent in 2024/25;
  - jetty completed November 2025.
- **`--chart cwp-timeline`:** shows these items and events by year.
- **Examples:**
  - The Lido info-centre fire alarm went £36k (2020/21) → deferred (2021/22) →
    £55k (2025/26 forecast and the 2026/27 list).
  - The Lido rewire went £30k (2021/22 reserve) → £180k (2025/26, 2026/27).
  - Men's Pond changing-enclosure sewage pump: £8k bid in 2015/16, £25k on the
    2021/22 reserve list.
  - Lido fabric repairs: £100k → £60k → £120k → £36k.

### Pond aerators

> Can you find anything related to the replacement / refurbishment of the pond
> aerators? I believe they have been recently replaced across all the ponds; I think
> the men's was completed early this year.

- **Original aerators:** installed in all ponds by the Ponds Project (2016). The
  Mixed Pond's unit wasn't working by 2020 (power supply).
- **Replacements:** new diffuser systems went in at the Ladies' Pond first (by April
  2025), then the Men's, Mixed and Hampstead No. 2 Ponds at the end of November
  2025. All three bathing ponds, Hampstead No. 2 and the Model Boating Pond had them
  by April 2026.
- **Men's Pond:** Oct 2026 reports ducting across the Men's/Boating Pond causeway
  for a further diffused system. The Ladies' Pond had defective diffusers repaired
  in Aug 2026.
- **Funding:** from the Heath's local risk budget, including a £53k carry-forward
  "to replace the Pond Aerators" (2024/25 to 2025/26). No total cost is given.
- **Details:**
  [finance/commentary.md](../finance/commentary.md#pond-aerators)

### Angling

> Can you collate any mentions of angling and any related income or expenditure.

- **No angling income or spending figure is reported.**
- **Fees and permits:** permits were free until 2019/20 (345, 300 and 283 issued in
  2013/14–2015/16). A £10 fee "covering the administration" came in from 2020/21
  (300+ permits that year). It rose with inflation to £12 (2025/26), then to £30 in
  2026/27, with £50 to follow. Implied income is roughly £3–3.6k a year at £10–12,
  about £9k at £30.
- **Costs:** mentioned but never priced: tackle removal by boat, tackle bins,
  constabulary checks, KHV disinfection, and pegs and disabled access in the Ponds
  Project.
- **Where:** angling is allowed at the Men's, Model Boating, Vale of Health,
  Viaduct and Hampstead No. 2 Ponds.
- **Timeline:**
  - 2014: fishing banned from the Mixed Pond and restricted at the Men's Pond, after
    the Ladies' Pond fatality report.
  - 2017: KHV suspension.
  - c. 2017: Men's Pond north bank closed after a swimmer was hooked.
  - 2020: closed-season petition from HAHAS.
  - Oct 2022: float-fishing trial on the north bank.
  - Oct 2026: problems at both Men's Pond banks under review.
- **Details:** [finance/angling.md](../finance/angling.md) and
  [finance/angling.csv](../finance/angling.csv).

### Other facilities and activities

> What financial information can you find relating to the following: the Golders
> Hill Park Zoo; tennis courts; bowling; running track; activities on the heath like
> the rugby club, quidditch, football clubs etc; litter bins (I believe many were
> removed during covid); general grounds care like mowing; treecare; playgrounds;
> outdoor gym / trimtrail; path maintenance / improvement / creation / removal …
> Search all the years available locally. Suggest whether there is sufficient
> information to chart the timeline, or make a comparison between the different
> activities / facilities.

- **Method:** `scripts/topic-finance.py` scans every HHHWQP paper (2014–2026) and
  the CWP lists. It writes raw evidence to `finance/topics/<topic>.csv`, with 81
  curated, page-checked figures in `finance/topics/key-figures.csv` and a summary
  for each topic.
- **Highlights:**
  - Zoo: £120k a year running budget (2022).
  - Bowling green: cost £40k a year against £2.7k income (2010), so it was leased
    to the club.
  - Athletics track: £290k (2004) and £2m + £397k (2021–24); lifecycle resurfacing
    £230k every 10 years.
  - Bins were removed in the 2020 lockdown, and the Heath moved to 9 strategic waste
    points.
  - Grounds maintenance non-staff budget is £65–87k, with +£102k in 2025/26 "to
    bring Hampstead up to standard".
  - OPM: £14,300 for 428 nests (2019).
  - Outdoor gym: a single £10k Camden grant (2017/18).
- **Comparison:** running costs can't be compared, because staff costs aren't split
  by facility. Fees (tennis, pitches, track) and CWP building items can be compared
  and charted. Details: [finance/topics/README.md](../finance/topics/README.md).

### Fee tables 2016/17–2019/20

> OK extract the image-based fee tables.

- **Not images after all:** the 2016/17–2019/20 schedules have extractable text;
  they had been missed because their row labels differ ("Court Hourly Charge",
  "Reserved match pitch - Parliament Hill, weekends", "Day Ticket - Adults").
- **`finance/topics/fees.csv`:** 59 verified points.
  - Tennis adult court hour: £6.50 (2013/14) → £11.10 (2025/26).
  - Parliament Hill reserved pitch: £92.50 → £126.
  - Track session ticket: £3.50 (2015/16) → £5.40.
  - Track meeting hire: £244 → £317.
  - Track adult season ticket: £60 → £95.10, then £150 in 2026/27 and £200
    planned for 2027/28.

### Fee trajectories across activities

> Provide a fee trajectory chart … to plot the various track fees (under PAYG),
> across the sporting activities, including swimming. Include RPI rebased to … the
> adult full price PAYG pond ticket. Include a second axes for the available season
> tickets … RPI rebased to the pond adult season ticket … track hire fees … on the
> season ticket axes … Run the plot from 2012 to the present … I'm expecting to find
> above inflation ticket price rises for some of the other activities in 26/27
> whereas I think for swimming they only appear in 27/28.

- **Chart:** `price-chart.py --activities` → `charts/activity_fees_from_2012.png`.
  Pond and Lido data are verified from 2011, so 2012 is fine (ponds 2019 is an
  assumption).
- **Above-inflation rises in 2026/27 (non-swimming):** the general rise was 4.5%.
  The exceptions are:
  - track adult season ticket £95.10 → £150 (+58%), then £200 in 2027/28;
  - angling permit £12 → £30 (+150%), then £50.
  - The sauna rose from £5 to £7; it isn't charted.
- **Swimming:** in line with inflation in 2026/27 (ponds £4.80 → £5.00, season
  £150.50 → £157). The above-inflation rises are proposed for 2027/28 onwards: ponds
  PAYG +25% then +20%; season +65% then +39%.
- **Estimates:** tennis, pitch and track session/hire 2026/27 values are estimates
  (+4.5%), because the 2026/27 fee table is not public.
- **Growth to 2026/27, compared with RPI from each series' first year:**
  - Above RPI:
    - ponds PAYG ×2.50 (RPI ×1.71), all from the 2020 doubling;
    - Lido off-peak ×2.50 (×1.71);
    - track season ×2.50 (×1.66, from the £150 step);
    - angling ×3.00 (×1.42);
    - tennis ×1.78 (×1.66);
    - Lido season ×1.80 (×1.71).
  - About level: track session ×1.61 (×1.61).
  - Below RPI:
    - ponds season ×1.37 (×1.71);
    - Lido peak ×1.60 (×1.71);
    - pitch hire ×1.42 (×1.66);
    - track meeting hire ×1.36 (×1.53).
  - The chart's RPI lines are rebased to the pond tickets only, so other series
    should be compared with RPI by growth, as here, not by line height.

### This log

> If you haven't already, please record the my prompts / queries and your textual
> responses / findings in an appropriate markdown document.

- This file. Add new entries under Part B.
