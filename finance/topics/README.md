# Heath facilities and activities: financial evidence

One markdown summary and one raw evidence CSV per topic. The CSVs are made by
[`scripts/topic-finance.py`](../../scripts/topic-finance.py):

```
./ve312pond/bin/python scripts/topic-finance.py            # all topics
./ve312pond/bin/python scripts/topic-finance.py --topics zoo tennis
```

**Raw CSVs** (`<topic>.csv`) hold every sentence in the HHHWQP papers (2014–2026,
62 meetings) that matches the topic and contains a £ amount, plus the topic's items
from [../cwp.csv](../cwp.csv). The columns are `fiscal_year`, `kind`
(`paper`/`cwp_<list>`), `report_date`, `source`, `page`, `amounts` and `text`.
These are unfiltered: they include benchmarking tables of other boroughs and
mentions of other City open spaces.

**[fees.csv](fees.csv)** has fee series by year (`series`, `fiscal_year`, `value_gbp`,
`source`, `page`); each value was found on one line with its row label.

**[key-figures.csv](key-figures.csv)** has 81 curated figures (`topic`,
`fiscal_year`, `measure`, `value_gbp`, `kind`, `charity`, `note`, `source`, `page`).
Each was checked against its cited page. `charity` separates Hampstead Heath from
the Highgate Wood & Queen's Park charity and from department-wide figures.

| Topic | Summary | What exists | Enough to chart a timeline? |
| --- | --- | --- | --- |
| Golders Hill Park Zoo | [zoo.md](zoo.md) | £120k a year running budget (2022), donations £2k a year, CWP building items, an unfunded £150–250k enclosure plan | No: single figures |
| Tennis | [tennis.md](tennis.md) | Adult court fee 2013/14–2025/26, resurfacing bid £100k; Queen's Park income | **Fees yes**; income no |
| Bowling | [bowling.md](bowling.md) | 2010 cost £40k a year vs income £2.7k → lease to the club (saves £40k a year); pavilion CWP (£71k in 2026/27) | No |
| Athletics track | [running-track.md](running-track.md) | Resurfacing 2004 (£290k), 2015 proposal (£250k), £2m project 2021–24 + £397k overrun, lifecycle costs, meeting fees | **Yes**: capital timeline and fees |
| Sports clubs and pitches | [sports-clubs.md](sports-clubs.md) | Parliament Hill pitch fee 2014/15–2025/26, rugby costs, cricket grants, changing-room CWP | **Fees yes** |
| Litter and bins | [litter-bins.md](litter-bins.md) | Covid bin removal and the 9-location policy (2020), cleaning supplies line 2022–2026 | Policy timeline only |
| Grounds care | [grounds-care.md](grounds-care.md) | "Grounds Maintenance Costs" line 2022/23–2025/26, cuts in 2015/16 and 2018/19, +£102k in 2025/26 | Short series only |
| Tree care | [trees.md](trees.md) | OPM costs 2018–2019, sponsorship price, grants | No |
| Playgrounds | [playgrounds.md](playgrounds.md) | Many project figures: donations, CIL/NCIL, capital additions, CWP items | **Yes**: a project timeline |
| Outdoor gym | [outdoor-gym.md](outdoor-gym.md) | One £10k Camden grant (2017/18) | No |
| Paths | [paths.md](paths.md) | Path CWP items by list year, East Heath car park £351k, five-year programme £90k | **Yes** (CWP totals, with gaps) |

## Can the activities be compared?

- **Costs: not reliably.** Most of these activities are run by in-house staff, and
  the papers report staff, premises and supplies costs for the Heath as a whole, not
  by facility. The only costs given per facility are one-offs: the zoo (£120k a
  year, 2022) and the bowling green (£40k a year, 2010). There's no matching figure
  for tennis, pitches, the track or playgrounds.
- **Charges: yes.** The fee schedules give a consistent series for tennis courts,
  pitches, the track (and the ponds and Lido, in [../../prices](../../prices)). A
  chart of fee indices (2014/15 = 100) against RPI/CPIH would compare like with
  like. [fees.csv](fees.csv) has complete 2013/14–2025/26 series for tennis
  (adult court hour), the Parliament Hill pitch, and the track season and session
  tickets, plus track meeting hire. The 2016/17–2019/20 schedules turned out to be
  text, not images; they had simply been missed.
- **Buildings: yes.** The CWP lists can be compared per facility: total listed per
  year for the track pavilion, sports changing rooms, bowling pavilions, zoo
  buildings, playgrounds and paths. This is like `--chart cwp-timeline`, but with
  the same list gaps (2019/20, 2022/23–2024/25).
- **Income: no.** Income by facility appears only occasionally (Queen's Park tennis
  2014–15; bowling 2010).
