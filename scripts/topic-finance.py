"""Collect financial mentions of Heath facilities and activities from the committee papers.

For each topic in TOPICS, scans the cached page text written by city-scan.py
(col-pdfs/hhhwqp/text/<meeting>/<doc>.txt and OCR files). It keeps sentences that
mention the topic and contain a £ amount, plus the topic's items from finance/cwp.csv.
Writes one CSV per topic to finance/topics/<topic>.csv for review. These are raw
evidence lists: the curated summaries live in finance/topics/<topic>.md.
"""

import argparse
import csv
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TEXT_DIR = REPO_ROOT / 'col-pdfs' / 'hhhwqp' / 'text'
OUT_DIR = REPO_ROOT / 'finance' / 'topics'
CWP_CSV = REPO_ROOT / 'finance' / 'cwp.csv'
# topic -> (regex matched against sentences, regex matched against CWP item names)
TOPICS = {
    'zoo': (r'Golders Hill (Park )?Zoo|\bzoo\b|animal enclosure|deer enclosure|butterfly house|aviary',
            r'\bZoo\b|Butterfly|Aviary|Animal'),
    'tennis': (r'\btennis\b', r'TENNIS'),
    'bowling': (r'\bbowling\b|\bbowls\b', r'Bowling'),
    'running-track': (r'athletics? track|running track', r'Athletic|RUNNING TRACK'),
    'sports-clubs': (r'\brugby\b|quidditch|\bfootball\b|\bcricket\b|\bhockey\b|frisbee|softball|rounders|'
                     r'cross[- ]country|parkrun|sports? (club|pitch|pitches)|pitch hire|\bpitches\b|changing rooms?',
                     r'Football|Cricket|PITCH|Rugby|Sports Pavilion|Changing Room(?!.*Lido)'),
    'litter-bins': (r'litter|\bbins?\b|waste collection|fly[- ]?tipping|dog waste', r'\bBIN|LITTER'),
    'grounds-care': (r'mowing|grass cutting|grassland|grounds maintenance|hedge ?(laying|cutting|row)|'
                     r'meadow|scrub (clearance|management)|horticultur|bedding', r'GRASS|HEDGE|MEADOW'),
    'trees': (r'\btrees?\b|arboric|veteran tree|oak processionary|ash dieback|tree (safety|survey|works)|'
              r'woodland management', r'\bTREE'),
    'playgrounds': (r'playground|play area|play equipment|sandpit|paddling pool|play space|play facilit',
                    r'Playground|PLAY|Paddling|SANDPIT'),
    'outdoor-gym': (r'outdoor gym|trim ?trail|fitness (equipment|trail|station)|calisthenic|green gym',
                    r'GYM|TRIM TRAIL|FITNESS'),
    'paths': (r'\bpaths?\b|footpaths?|path (resurfac|network|repair|works|improvement)|desire lines?|'
              r'\bresurfac', r'PATH|FOOTPATH|PAVING|RESURFAC'),
}
MONEY = re.compile(r'£\s?\d[\d,]*(?:\.\d+)?\s?(?:m\b|k\b|million|bn)?', re.I)
SPLIT = re.compile(r'(?<=[.;])\s+(?=[A-Z•(0-9£])')


def meeting_date(folder: str) -> str:
    return f'{folder[:4]}-{folder[5:7]}-{folder[7:9]}'


def fiscal_year(date: str) -> str:
    year, month = int(date[:4]), int(date[5:7])
    start = year if month >= 4 else year - 1
    return f'{start}/{(start + 1) % 100:02d}'


def scan_sentences(patterns: dict[str, re.Pattern]) -> dict[str, list[dict]]:
    found = {topic: [] for topic in patterns}
    seen = {topic: set() for topic in patterns}
    for path in sorted(TEXT_DIR.glob('*/*.txt')):
        if 'pack' in path.name or 'printed-minutes' in path.name:
            continue  # packs duplicate the individual documents
        text = path.read_text(encoding='utf-8', errors='ignore')
        doc = path.name.split('.')[0]
        for page, body in re.findall(r'=====PAGE (\d+)=====(.*?)(?======PAGE|\Z)', text, re.S):
            for sentence in SPLIT.split(re.sub(r'\s+', ' ', body)):
                if len(sentence) > 700 or not MONEY.search(sentence):
                    continue
                for topic, pattern in patterns.items():
                    if pattern.search(sentence):
                        key = re.sub(r'\W', '', sentence.lower())[:120]
                        if key in seen[topic]:
                            continue
                        seen[topic].add(key)
                        date = meeting_date(path.parent.name)
                        found[topic].append({
                            'fiscal_year': fiscal_year(date), 'kind': 'paper', 'report_date': date,
                            'source': f'{path.parent.name}/{doc}.pdf', 'page': int(page),
                            'amounts': '; '.join(m.group().replace(' ', '') for m in MONEY.finditer(sentence)),
                            'text': sentence.strip()[:600],
                        })
    return found


def cwp_items(patterns: dict[str, re.Pattern]) -> dict[str, list[dict]]:
    found = {topic: [] for topic in patterns}
    with CWP_CSV.open(newline='', encoding='utf-8') as handle:
        for row in csv.DictReader(handle):
            for topic, pattern in patterns.items():
                if pattern.search(row['item']):
                    found[topic].append({
                        'fiscal_year': row['fiscal_year'], 'kind': f'cwp_{row["list"]}',
                        'report_date': row['report_date'], 'source': row['source'], 'page': row['page'],
                        'amounts': f'£{int(row["value_gbp"]):,}', 'text': row['item'],
                    })
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--topics', nargs='+', choices=TOPICS, default=list(TOPICS))
    parser.add_argument('--out-dir', type=Path, default=OUT_DIR)
    args = parser.parse_args()
    text_patterns = {t: re.compile(TOPICS[t][0], re.I) for t in args.topics}
    cwp_patterns = {t: re.compile(TOPICS[t][1]) for t in args.topics}
    sentences, items = scan_sentences(text_patterns), cwp_items(cwp_patterns)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for topic in args.topics:
        rows = sorted(items[topic] + sentences[topic], key=lambda r: (r['fiscal_year'], r['kind'], r['source']))
        path = args.out_dir / f'{topic}.csv'
        with path.open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ['fiscal_year'])
            writer.writeheader()
            writer.writerows(rows)
        years = sorted({r['fiscal_year'] for r in rows})
        print(f'{topic:14} {len(items[topic]):4} CWP items, {len(sentences[topic]):4} sentences, '
              f'{years[0] if years else "-"}–{years[-1] if years else "-"} -> {path.relative_to(REPO_ROOT)}')


if __name__ == '__main__':
    main()
