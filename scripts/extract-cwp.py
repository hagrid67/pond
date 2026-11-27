"""Extract Cyclical Works Programme (CWP) project lists for Hampstead Heath to finance/cwp.csv.

Reads the cached page text from city-scan.py (col-pdfs/hhhwqp/text/...) for each list below.
Long entries wrap onto following lines. In LISTS a wrapped cell is assigned to the property
(left column) or the project title by its horizontal position; in COLUMN_LISTS (2015/16-2018/19
bid lists, one row per item with wrapped cells under each column) it is assigned to the column
whose header starts nearest. Totals and printed subtotals are checked.
"""

import argparse
import csv
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TEXT_DIR = REPO_ROOT / 'col-pdfs' / 'hhhwqp' / 'text'
DEFAULT_OUTPUT = REPO_ROOT / 'finance' / 'cwp.csv'
# (fiscal year, list name, committee date, source PDF relative to col-pdfs/hhhwqp, published totals by list)
LISTS = (
    ('2020/21', 'actual_list', '2019-09-11',
     '2019-0911/12-s120746-appendix-a-hampstead-heath-management-committee.pdf', {'actual_list': 778_200}),
    ('2021/22', 'deferred_list', '2021-02-24',
     '2021-0224/11-s148032-appendix-a-hampstead-heath-highgate-wood-and-queens-park-com.pdf',
     {'deferred_list': 187_300, 'reserve_list': 2_008_000}),
    ('2026/27', 'project_list', '2026-02-03',
     '2026-0203/12-s228675-appendix-3-hh-cwp-2627-project-list.pdf', {'project_list': 1_510_000}),
)
# (fiscal year, list name, committee date, source PDF, text suffix, columns to keep, expected subtotals)
COLUMN_LISTS = (
    ('2015/16', 'bid_list', '2014-04-14', '2014-0414/14-s34388-appendix.pdf', '.txt',
     ('Property', 'Location', 'Description'), (1_117_200, 28_500, 116_100)),
    ('2016/17', 'bid_list', '2015-07-20',
     '2015-0720/b56488-late-paper-additional-works-programme-2016-17-20th-jul-2015.pdf', '.ocr-tesseract.txt',
     ('Location', 'Building', 'Description'), (555_500,)),
    ('2017/18', 'bid_list', '2016-07-18', '2016-0718/11-s66526-appendix-a.pdf', '.txt',
     ('Property', 'Location', 'Description'), ()),
    ('2018/19', 'actual_list', '2017-07-17',
     '2017-0717/15-s81901-appendix-a-hampstead-heath-highgate-wood-and-queens-park-com.pdf', '.txt',
     ('Property', 'Location', 'Project Title'), ()),
)
HEADER_WORDS = ('Committee', 'Property', 'Location', 'Building', 'Description', 'Project Title', 'Cost', 'Bid')
COST = re.compile(r'^£?(\d{1,3}(?:,\d{3})*|0)$')
SKIP_FIRST_CELLS = {'Property', 'Building', 'Project Name'}
# Wrapped cells starting left of this column belong to the property name.
PROPERTY_COLUMN_END = 16


def cells_with_positions(line: str) -> list[tuple[int, str]]:
    return [(match.start(), match.group().strip(' |'))
            for match in re.finditer(r'\S+(?: \S+)*', line) if match.group().strip(' |')]


def parse_list(year: str, list_name: str, report_date: str, source: str) -> list[dict]:
    text = (TEXT_DIR / source).with_suffix('.txt').read_text(encoding='utf-8')
    chunks = re.split(r'=====PAGE (\d+)=====\n', text)[1:]
    rows: list[dict] = []
    current = None
    section = list_name
    for page, body in zip(chunks[::2], chunks[1::2]):
        for raw in body.splitlines():
            if not raw.strip():
                continue
            if raw.strip().startswith('Reserve List'):
                section, current = 'reserve_list', None
                continue
            # The 2026/27 list sometimes runs the cost into the title.
            line = re.sub(r'([A-Z)])(\d{1,3},\d{3})\s*$', r'\1  \2', raw)
            cells = cells_with_positions(line)
            values = [value for _, value in cells]
            if (values[0] in SKIP_FIRST_CELLS or 'Total' in values or 'Appendix' in line
                    or line.strip().startswith('CWP ') or values[0].startswith('£')):
                current = None
                continue
            if len(values) >= 2 and COST.match(values[-1]):
                current = {'parts': values[:-1], 'value': int(values[-1].strip('£').replace(',', '')),
                           'page': page, 'list': section}
                rows.append(current)
            elif current is not None and len(values) <= 2:
                for position, value in cells:
                    index = 0 if position < PROPERTY_COLUMN_END and len(current['parts']) > 1 else -1
                    current['parts'][index] += ' ' + value
            else:
                current = None
    return [{
        'fiscal_year': year, 'list': row['list'], 'item': ' - '.join(row['parts']), 'value_gbp': row['value'],
        'report_date': report_date, 'source': source, 'page': row['page'],
    } for row in rows]


def parse_columns(year: str, list_name: str, report_date: str, source: str, suffix: str,
                  keep: tuple[str, ...], expected: tuple[int, ...]) -> list[dict]:
    """Parse a column-layout list; check sections against printed subtotals."""
    text = (TEXT_DIR / source).with_suffix(suffix).read_text(encoding='utf-8')
    chunks = re.split(r'=====PAGE (\d+)=====\n', text)[1:]
    rows: list[dict] = []
    header: list[tuple[int, str]] = []
    current = None
    section_sum, subtotals = 0, []
    for page, body in zip(chunks[::2], chunks[1::2]):
        for raw in body.splitlines():
            line = re.sub(r'[|{}\[\]]|_{2,}', ' ', raw).rstrip()
            if not line.strip() or line.strip().startswith(('[OCR', 'Page ')):
                continue
            if sum(word in line for word in HEADER_WORDS) >= 3:
                header = [(line.index(w), w) for w in HEADER_WORDS if w in line]
                current = None
                continue
            if not header:
                continue
            cells = cells_with_positions(line)
            cost = re.search(r'£?\s?(\d{1,3}(?:,\d{3})+|\d{3,4})\)?\s*$', line)
            if cost and ('total' in line.lower() or len(cells) == 1 or line.lstrip().startswith('£')):
                printed = int(cost.group(1).replace(',', ''))
                # OCR can drop a digit or comma ("£59,000" read as "C5900").
                ocr_match = 'ocr' in suffix and str(printed).rstrip('0') == str(section_sum).rstrip('0')
                if printed == section_sum or ocr_match:
                    subtotals.append(section_sum)
                elif printed != sum(subtotals):
                    raise SystemExit(f'{year} p{page}: printed subtotal £{printed:,} but items sum to £{section_sum:,}')
                section_sum, current = 0, None
                continue
            if cost and len(cells) >= 3:
                value = int(cost.group(1).replace(',', ''))
                cells = cells_with_positions(line[:cost.start()])
                names = [h for _, h in header if h not in ('Cost', 'Bid')]
                # The first line has one cell per column; later lines wrap under those cells.
                anchors = list(zip([pos for pos, _ in cells], names[-len(cells):] if len(cells) <= len(names)
                                   else names))
                current = {'cols': {}, 'value': value, 'page': int(page), 'list': list_name, 'anchors': anchors}
                rows.append(current)
                section_sum += value
            elif current is None or cost or 'Appendix' in line:
                current = None
                continue
            for position, value in cells:
                column = min(current['anchors'], key=lambda a: abs(a[0] - position))[1]
                current['cols'].setdefault(column, []).append(value)
    for total in expected:
        if total not in subtotals:
            raise SystemExit(f'{year}: no section sums to the printed subtotal £{total:,} (sections {subtotals})')
    print(f'  {year} printed subtotals matched: {", ".join(f"£{t:,}" for t in subtotals) or "none printed"}')
    return [{
        'fiscal_year': year, 'list': row['list'],
        'item': re.sub(r' \d{1,2}$', '', ' - '.join(
            re.sub(r'\s+', ' ', ' '.join(row['cols'].get(c, []))).replace('/ ', '/').replace('INTERN AL', 'INTERNAL')
            for c in keep if row['cols'].get(c))),
        'value_gbp': row['value'], 'report_date': report_date, 'source': source, 'page': row['page'],
    } for row in rows]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    rows = []
    for year, list_name, report_date, source, suffix, keep, expected in COLUMN_LISTS:
        parsed = parse_columns(year, list_name, report_date, source, suffix, keep, expected)
        rows += parsed
        print(f'{year}: {len(parsed)} items, £{sum(r["value_gbp"] for r in parsed):,}')
    for year, list_name, report_date, source, totals in LISTS:
        parsed = parse_list(year, list_name, report_date, source)
        for name, expected in totals.items():
            actual = sum(row['value_gbp'] for row in parsed if row['list'] == name)
            if actual != expected:
                raise SystemExit(f'{year} {name}: parsed £{actual:,} but the list totals £{expected:,}')
        rows += parsed
        print(f'{year}: {len(parsed)} items, totals match {totals}')
    with args.output.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f'Wrote {len(rows)} rows to {args.output}')


if __name__ == '__main__':
    main()
