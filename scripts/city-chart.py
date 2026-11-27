"""Charts of Hampstead Heath finances from City of London committee papers.

--chart sankey (default): Sankey diagram of the Hampstead Heath operating budget.
--chart income: evolving Lido/Ponds income budgets, projections and actuals per
fiscal year, from finance/swimming-income.csv, flagging contradictory restatements.
--chart costs: Lido/Ponds staff, running and one-off costs against income (subsidy shaded).
--chart per-swim: cost and income per swim where swim counts were published.
--chart capital: budget timeline of the swimming facilities safety/access capital project.
--chart maintenance: cyclical works for swimming buildings, 2021/22 deferred/reserve lists vs 2026/27 list.
--chart staff: Heath staff costs (salaries, NI, pension) with swimming staff costs and an estimate.
--chart cwp: Cyclical Works Programme list by site, with a project breakdown pie for each site.
--chart cwp-timeline: swimming-related CWP items across the 2015/16-2026/27 lists, with slippage and completions.
--chart contribution: City's Cash / City's Estate funding of the Hampstead Heath charity by year.
--chart endowment: Hampstead Heath Trust Fund endowment value, income, payouts and consistency checks.
--chart dams: Hampstead Heath Ponds Project (dam safety works, 2013-2017): budget history and spend.

Sankey data: 2025/26 projected outturn from the Hampstead Heath Operating Budget table
(Finance Progress Report Q3, Appendix 1), page 147 of the HHHWQP Committee
reports pack for 3 Feb 2026 (col-pdfs/hhhwqp/2026-0203/reports-pack.pdf).

Income sources flow in from the left, through the Heath in the centre, and out
to expenditure categories on the right, broken down by subtotal level.
"""

import argparse
import csv
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MplPath
from matplotlib.ticker import FuncFormatter

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / 'charts' / 'hh-budget-sankey-2025-26.png'
DEFAULT_INCOME_DATA = REPO_ROOT / 'finance' / 'swimming-income.csv'
FINANCE_DIR = REPO_ROOT / 'finance'
CHART_OUTPUTS = {
    'income': 'swimming-income-forecasts.png',
    'costs': 'swimming-costs.png',
    'per-swim': 'swimming-per-swim.png',
    'capital': 'swimming-capital.png',
    'maintenance': 'swimming-maintenance.png',
    'staff': 'heath-staff-costs.png',
    'cwp': 'cwp-2026-27.png',
    'contribution': 'city-contribution.png',
    'cwp-timeline': 'cwp-timeline.png',
    'dams': 'ponds-project-dams.png',
    'endowment': 'endowment-history.png',
}
DEFAULT_FIGSIZES = {
    'sankey': (18.0, 10.0), 'income': (14.0, 13.0), 'costs': (14.0, 10.0), 'per-swim': (12.0, 9.0),
    'capital': (14.0, 10.0), 'maintenance': (12.0, 6.5), 'staff': (14.0, 8.0),
    'cwp': (22.0, 15.0), 'contribution': (14.0, 8.0), 'cwp-timeline': (17.0, 19.0), 'dams': (14.0, 11.0), 'endowment': (15.0, 14.0),
}
SOURCE_NOTE = (
    'Source: City of London, Hampstead Heath, Highgate Wood & Queen\'s Park Committee, 3 Feb 2026 — '
    'Hampstead Heath Operating Budget 2025/26 (reports pack p147), projected outturn.\n'
    'City of London funding is the table\'s "Total Net Expenditure": the costs not met by the Heath\'s own '
    'income, which the City of London covers.'
)
SANKEY_FONTSIZE_OUTER, SANKEY_FONTSIZE_INNER, SANKEY_FONTSIZE_HIGHLIGHT = 11, 10.5, 13.5
# Labels drawn larger and bold: swimming income, the City's contribution and staff costs.
SANKEY_HIGHLIGHTS = {'Lido', 'Ponds', 'City of London funding', 'Employees', 'Swimming staff (HMPA estimate)'}


@dataclass
class Node:
    label: str
    amount: int | None = None
    children: list['Node'] = field(default_factory=list)
    # Subtotal printed in the published table, used to check the encoded hierarchy.
    published: int | None = None
    color: str | None = None
    passthrough: bool = False

    @property
    def value(self) -> int:
        if self.children:
            return sum(child.value for child in self.children)
        return self.amount or 0


def leaf(label: str, amount: int) -> Node:
    return Node(label, amount=amount)


def group(label: str, children: list[Node], published: int | None = None, color: str | None = None) -> Node:
    return Node(label, children=children, published=published, color=color)


def income_tree() -> Node:
    """Income by source; amounts are positive £ (the table shows income in brackets)."""
    operating = group('Operating income\n(Local Risk)', [
        group('Swimming', [leaf('Lido', 1_260_000), leaf('Ponds', 1_140_000)]),
        leaf('Parking', 963_000),
        group('Other operating income', [
            leaf('Facilities', 287_000),
            leaf('Rents, wayleaves & tolls', 210_000),
            leaf('Licences/certificates', 187_000),
            leaf('Film', 137_000),
            leaf('Other', 50_000),
            leaf('Grants & donations', 5_000),
            leaf('Sales', 1_000),
        ]),
    ], published=4_240_000, color='#1f77b4')
    central = group('Investment income\n(Central Risk)', [leaf('Investment income', 1_459_000)],
                    published=1_459_000, color='#2ca02c')
    recharges = group('Recharge income', [leaf('Corporate & Democratic Core', 160_000)],
                      published=160_000, color='#9467bd')
    # The table's Total Net Expenditure is the shortfall funded by the City of London.
    city = group('City of London funding', [leaf('City of London funding', 7_058_000)],
                 published=7_058_000, color='#7f7f7f')
    return group('Income', [operating, central, recharges, city], published=12_917_000)


def expenditure_tree() -> Node:
    local = group('Operating costs\n(Local Risk)', [
        group('Employees', [leaf('Direct employees', 5_750_000), leaf('Indirect employees', 40_000)]),
        group('Premises', [
            leaf('Energy', 275_000), leaf('Water', 150_000), leaf('Cleaning & domestic', 87_000),
            leaf('Rates/council tax', 46_000), leaf('Repairs & maintenance', 5_000),
            leaf('Grounds maintenance', 5_000),
        ], published=568_000),
        group('Transport', [leaf('Direct transport', 70_000), leaf('Other transport', 10_000)],
              published=80_000),
        group('Supplies & services', [
            leaf('Equipment, furniture & materials', 500_000), leaf('Fees & services', 278_000),
            leaf('Other supplies', 105_000),
        ], published=883_000),
    ], published=7_321_000, color='#d62728')
    central = group('Capital charges\n(Central Risk)', [leaf('Capital charges', 408_000)],
                    published=408_000, color='#8c564b')
    recharges = group('Recharges', [
        group('Support services', [
            leaf('Support services', 468_000), leaf('IT recharge', 287_000),
            leaf("Surveyors' employee recharge", 273_000), leaf('Insurance', 97_000),
        ], published=1_125_000),
        leaf('Natural Environment Directorate', 654_000),
        leaf('Structural maintenance (Open Spaces)', 30_000),
    ], published=1_809_000, color='#ff7f0e')
    surveyor = group("City Surveyor's works", [
        leaf('Cyclical Works Programme', 2_952_000),
        group('Facilities management', [leaf('Repairs & maintenance', 412_000),
                                         leaf('Cleaning & pest control', 15_000)], published=427_000),
    ], published=3_379_000, color='#e377c2')
    return group('Expenditure', [local, central, recharges, surveyor], published=12_917_000)


def validate(node: Node, path: str = '') -> list[str]:
    errors = []
    where = f'{path}/{node.label}'.replace('\n', ' ')
    if node.published is not None and node.value != node.published:
        errors.append(f'{where}: sum {node.value:,} != published {node.published:,}')
    for child in node.children:
        errors.extend(validate(child, where))
    return errors


def simplify(node: Node, depth: int, total: int, min_share: float, inherited_color: str | None = None) -> Node:
    """Return a display tree: truncate to depth, merge small siblings, pad short branches."""
    color = node.color or inherited_color
    out = Node(node.label, amount=node.value, color=color, passthrough=node.passthrough)
    children = node.children
    if depth > 0 and children:
        small = [child for child in children if child.value < min_share * total]
        if len(small) >= 2:
            other = Node(f'Other {node.label.split(chr(10))[0].lower()}', amount=sum(c.value for c in small))
            children = [child for child in children if child not in small] + [other]
        largest = max(child.value for child in children)
        if len(children) > 1 and largest < 0.9 * node.value:
            out.children = [simplify(child, depth - 1, total, min_share, color) for child in children]
    if depth > 0 and not out.children:
        # Pad leaves to the outermost column so bands never skip a column; only the outer copy is labelled.
        out.passthrough = True
        out.children = [simplify(Node(node.label, amount=node.value), depth - 1, total, min_share, color)]
    return out


def format_gbp(value: int) -> str:
    return f'£{value / 1e6:.2f}m' if value >= 1_000_000 else f'£{value / 1e3:,.0f}k'


@dataclass
class Placed:
    node: Node
    column: int
    top: float
    height: float


def columns_of(root: Node, sign: int) -> dict[int, list[Node]]:
    columns: dict[int, list[Node]] = {}

    def visit(node: Node, level: int) -> None:
        for child in node.children:
            columns.setdefault(sign * level, []).append(child)
            visit(child, level + 1)

    visit(root, 1)
    return columns


def band(ax, waypoints: list[tuple[float, float]], height: float, color: str) -> None:
    """Fill a band of constant height through (x, top) waypoints joined by S-curves."""
    vertices = [waypoints[0]]
    codes = [MplPath.MOVETO]
    for (x0, y0), (x1, y1) in zip(waypoints, waypoints[1:]):
        mid = (x0 + x1) / 2
        vertices += [(mid, y0), (mid, y1), (x1, y1)]
        codes += [MplPath.CURVE4] * 3
    bottom = [(x, y - height) for x, y in reversed(waypoints)]
    vertices.append(bottom[0])
    codes.append(MplPath.LINETO)
    for (x0, y0), (x1, y1) in zip(bottom, bottom[1:]):
        mid = (x0 + x1) / 2
        vertices += [(mid, y0), (mid, y1), (x1, y1)]
        codes += [MplPath.CURVE4] * 3
    vertices.append(waypoints[0])
    codes.append(MplPath.CLOSEPOLY)
    ax.add_patch(PathPatch(MplPath(vertices, codes), facecolor=color, edgecolor='none', alpha=0.35))


SWIMMING_STAFF_COLOR = '#1f77b4'
SWIMMING_STAFF_NOTE = (
    'HMPA estimate (not a City of London figure): swimming staff costs scaled from the 2022/23 annual swimming '
    'review with Heath staff costs (charity accounts), split at the upper estimate (central + 2025/26 '
    'seasonal lifeguard overspend); see charts/heath-staff-costs.png.'
)


def swimming_staff_estimate(year: str = '2025/26') -> dict:
    """Swimming staff cost estimate for `year`, as drawn by --chart staff."""
    data = staff_series(read_rows(FINANCE_DIR / 'heath-costs.csv'), read_rows(FINANCE_DIR / 'swimming-costs.csv'))
    estimate = data['estimates'][year]
    return {'year': year, **estimate}


SWIMMING_STAFF_LABEL = 'Swimming staff (HMPA estimate)'


def split_employees(expenditure: Node, swimming: int) -> None:
    """Replace the Employees breakdown with swimming (HMPA estimate) and other staff."""
    def find(node: Node) -> Node | None:
        if node.label == 'Employees':
            return node
        return next((found for child in node.children if (found := find(child))), None)

    employees = find(expenditure)
    if employees is None:
        raise ValueError('No Employees node in the expenditure tree')
    total = employees.value
    employees.children = [
        Node(SWIMMING_STAFF_LABEL, amount=swimming, color=SWIMMING_STAFF_COLOR),
        Node('Other staff', amount=total - swimming),
    ]


def mark_swimming_range(ax, place, width: float, estimate: dict) -> None:
    """Shade the part of the swimming staff bar above the lower estimate and tick the lower/central values."""
    per_pound = place.height / place.node.value
    low, central = estimate['low'] * per_pound, estimate['central'] * per_pound
    x = place.column - width / 2
    ax.add_patch(Rectangle((x, place.top - place.height), width, place.height - low, facecolor='white',
                           alpha=0.55, edgecolor='none', zorder=3))
    # Solid from the top down to the lower estimate; lighter below it, up to the upper estimate.
    for height in (low, central, place.height):
        y = place.top - height
        ax.plot([x - width * 0.4, x + width], [y, y], color='black', linewidth=1.2, zorder=4)


def draw_sankey(income: Node, expenditure: Node, figsize: tuple[float, float], title: str,
                swimming_staff: dict | None = None) -> plt.Figure:
    """swimming_staff: estimate dict when Employees has been split with split_employees()."""
    total = income.value
    columns = {0: [Node('Hampstead Heath', amount=total, color='#444444')]}
    columns.update(columns_of(income, -1))
    columns.update(columns_of(expenditure, 1))
    gap = 0.018
    max_nodes = max(len(nodes) for nodes in columns.values())
    scale = (1.0 - gap * (max_nodes - 1)) / total
    placed: dict[int, Placed] = {}
    for column, nodes in columns.items():
        height = sum(node.value for node in nodes) * scale + gap * (len(nodes) - 1)
        y = 0.5 + height / 2
        for node in nodes:
            placed[id(node)] = Placed(node, column, y, node.value * scale)
            y -= node.value * scale + gap

    fig, ax = plt.subplots(figsize=figsize)
    width = 0.06
    centre = placed[id(columns[0][0])]

    def link(parent: Placed, children: list[Node], outward: int) -> None:
        offset = parent.top
        for child in children:
            child_place = placed[id(child)]
            # Follow pass-through copies so the band is drawn as one continuous shape.
            chain = [child_place]
            while chain[-1].node.passthrough:
                chain.append(placed[id(chain[-1].node.children[0])])
            waypoints = [(parent.column + outward * width / 2, offset)]
            for place in chain[:-1]:
                waypoints.append((place.column, place.top))
            waypoints.append((chain[-1].column - outward * width / 2, chain[-1].top))
            if outward < 0:
                waypoints.reverse()
            band(ax, waypoints, child_place.height, child.color or '#999999')
            offset -= child_place.height
            link(chain[-1], chain[-1].node.children, outward)

    link(centre, income.children, -1)
    link(centre, expenditure.children, 1)

    outer_left, outer_right = min(columns), max(columns)
    for place in placed.values():
        node = place.node
        color = node.color or '#444444'
        if node.passthrough:
            continue
        ax.add_patch(Rectangle((place.column - width / 2, place.top - place.height), width, place.height,
                               facecolor=color, alpha=0.95, edgecolor='none'))
        is_outer = not node.children
        text = f'{node.label}\n{format_gbp(node.value)}'
        y = place.top - place.height / 2
        if is_outer and place.column in (outer_left, outer_right):
            left = place.column == outer_left
            highlight = node.label in SANKEY_HIGHLIGHTS
            label_x = place.column + (-1 if left else 1) * (width / 2 + 0.04)
            swimming = swimming_staff is not None and node.label == SWIMMING_STAFF_LABEL
            ax.text(label_x, y + (0.012 if swimming else 0), f'{node.label.replace(chr(10), " ")}  {format_gbp(node.value)}',
                    ha='right' if left else 'left', va='bottom' if swimming else 'center',
                    fontsize=SANKEY_FONTSIZE_HIGHLIGHT if highlight else SANKEY_FONTSIZE_OUTER,
                    fontweight='bold' if highlight else 'normal', color=SWIMMING_STAFF_COLOR if swimming else 'black')
            if swimming:
                mark_swimming_range(ax, place, width, swimming_staff)
                e = swimming_staff
                ax.text(label_x, y, f'Range {format_gbp(e["low"])}–{format_gbp(e["high"])} (ticks):\n'
                        f'{format_gbp(e["low"])} lowest observed share; {format_gbp(e["central"])} scaled with Heath\n'
                        f'staff costs; {format_gbp(e["high"])} = central + £{e["overspend"] / 1000:,.0f}k lifeguard overspend',
                        ha='left', va='top', fontsize=9, color='#333333')
        else:
            highlight = node.label in SANKEY_HIGHLIGHTS
            ax.text(place.column, y, text, ha='center', va='center',
                    fontsize=SANKEY_FONTSIZE_HIGHLIGHT if highlight else SANKEY_FONTSIZE_INNER,
                    fontweight='bold' if place.column == 0 or highlight else 'normal',
                    bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor=color, alpha=0.9))

    ax.set_xlim(outer_left - 1.35, outer_right + 1.6)
    ax.set_ylim(-0.02, 1.02)
    ax.axis('off')
    ax.text(outer_left - 0.5, 1.03, 'Income', ha='center', va='bottom', fontsize=12, fontweight='bold')
    ax.text(outer_right + 0.5, 1.03, 'Expenditure', ha='center', va='bottom', fontsize=12, fontweight='bold')
    fig.suptitle(title, fontsize=14, fontweight='bold')
    note = SOURCE_NOTE + (f'\n{SWIMMING_STAFF_NOTE}' if swimming_staff else '')
    fig.text(0.5, 0.012, note, ha='center', fontsize=9, style='italic', color='#444444')
    fig.tight_layout(rect=(0, 0.065 if swimming_staff else 0.045, 1, 0.97))
    return fig


# --- Swimming income forecasts vs outcomes ---------------------------------------------------

FACILITIES = ('lido', 'ponds', 'combined')
FACILITY_TITLES = {'lido': 'Parliament Hill Lido', 'ponds': 'Bathing Ponds', 'combined': 'Lido + Ponds combined'}
FINAL_FIGURES = ('annual_review_actual', 'actual', 'outturn_derived')
# Plot order within a report: budget first, then year-to-date, projection, and final figures.
FIGURE_ORDER = {'latest_budget': 0, 'actual_to_date': 1, 'projected_outturn': 2,
                'annual_review_actual': 3, 'actual': 4, 'outturn_derived': 5}
FIGURE_STYLES = {
    'latest_budget': dict(marker='s', s=60, label='Budget (hollow)'),
    'actual_to_date': dict(marker='^', s=38, label='Actual to date (part year)'),
    'projected_outturn': dict(marker='o', s=55, label='Projected outturn'),
    'annual_review_actual': dict(marker='D', s=95, label='Actual: annual swimming review'),
    'actual': dict(marker='D', s=95, label='Actual: later revenue report'),
    'outturn_derived': dict(marker='P', s=120, label='Outturn derived from budget + variance'),
}
CONTRADICTION_TOLERANCE = 0.05
INCOME_SOURCE_NOTE = (
    'Source: Hampstead Heath, Highgate Wood & Queen\'s Park Committee papers 2020–2026 (finance/swimming-income.csv). '
    'Points within a year are ordered by report date; colour = report date.'
)


@dataclass(frozen=True)
class Estimate:
    fiscal_year: str
    facility: str
    figure: str
    value: int
    report_date: date

    @property
    def is_final(self) -> bool:
        return self.figure in FINAL_FIGURES


def load_income(path: Path) -> list[Estimate]:
    with path.open(newline='', encoding='utf-8') as handle:
        return [
            Estimate(row['fiscal_year'], 'combined' if row['facility'] == 'ponds+lido' else row['facility'],
                     row['figure'], int(row['value_gbp']), date.fromisoformat(row['report_date']))
            for row in csv.DictReader(handle) if row['figure'] in FIGURE_ORDER
        ]


def with_combined(estimates: list[Estimate]) -> list[Estimate]:
    """Add combined figures summing Lido and Ponds from the same report, unless stated directly."""
    stated = {(e.fiscal_year, e.figure, e.report_date) for e in estimates if e.facility == 'combined'}
    parts: dict[tuple, dict[str, int]] = defaultdict(dict)
    for e in estimates:
        if e.facility in ('lido', 'ponds'):
            parts[(e.fiscal_year, e.figure, e.report_date)][e.facility] = e.value
    combined = [
        Estimate(year, 'combined', figure, values['lido'] + values['ponds'], report_date)
        for (year, figure, report_date), values in parts.items()
        if len(values) == 2 and (year, figure, report_date) not in stated
    ]
    return estimates + combined


def drop_repeats(estimates: list[Estimate]) -> list[Estimate]:
    """Keep only the first report of an identical restated figure."""
    seen = set()
    kept = []
    for e in sorted(estimates, key=lambda item: item.report_date):
        key = (e.fiscal_year, e.facility, e.figure, e.value)
        if key not in seen:
            seen.add(key)
            kept.append(e)
    return kept


def find_contradictions(estimates: list[Estimate]) -> dict[Estimate, str]:
    """Flag final figures that disagree with an earlier final figure, or fall below a year-to-date actual."""
    groups: dict[tuple[str, str], list[Estimate]] = defaultdict(list)
    for e in estimates:
        groups[(e.facility, e.fiscal_year)].append(e)
    flags = {}
    for items in groups.values():
        items.sort(key=lambda item: (item.report_date, FIGURE_ORDER[item.figure]))
        finals = [e for e in items if e.is_final]
        for index, final in enumerate(finals):
            reasons = []
            for earlier in finals[:index]:
                if abs(final.value - earlier.value) > CONTRADICTION_TOLERANCE * earlier.value:
                    reasons.append(f'≠ {format_k(earlier.value)} ({earlier.report_date:%b %Y})')
            year_to_date = [e for e in items if e.figure == 'actual_to_date' and e.report_date <= final.report_date]
            highest = max(year_to_date, key=lambda item: item.value, default=None)
            if highest is not None and final.value < (1 - CONTRADICTION_TOLERANCE) * highest.value:
                reasons.append(f'< YTD {format_k(highest.value)} ({highest.report_date:%b %Y})')
            if reasons:
                flags[final] = '; '.join(reasons)
    return flags


def format_k(value: float) -> str:
    return f'£{value / 1000:,.0f}k'


def fiscal_start(fiscal_year: str) -> int:
    return int(fiscal_year[:4])


def draw_income_forecasts(
    estimates: list[Estimate], facilities: list[str], show_ytd: bool, figsize: tuple[float, float],
) -> plt.Figure:
    unique = drop_repeats(estimates)
    flags = find_contradictions(unique)
    shown = [e for e in unique if show_ytd or e.figure != 'actual_to_date']
    first_year = min(fiscal_start(e.fiscal_year) for e in shown)
    years = list(range(first_year, max(fiscal_start(e.fiscal_year) for e in shown) + 1))
    dates = [mdates.date2num(e.report_date) for e in shown]
    norm = plt.Normalize(min(dates), max(dates))
    cmap = plt.get_cmap('viridis')
    fig, axes = plt.subplots(len(facilities), 1, figsize=figsize, sharex=True, squeeze=False,
                             layout='constrained')
    for ax, facility in zip(axes[:, 0], facilities):
        groups: dict[str, list[Estimate]] = defaultdict(list)
        for e in shown:
            if e.facility == facility:
                groups[e.fiscal_year].append(e)
        for fiscal_year, items in groups.items():
            items.sort(key=lambda item: (item.report_date, FIGURE_ORDER[item.figure]))
            offsets = np.linspace(-0.32, 0.32, len(items)) if len(items) > 1 else [0.0]
            xs = [fiscal_start(fiscal_year) + offset for offset in offsets]
            trail = [(x, e.value / 1000) for x, e in zip(xs, items) if e.figure != 'actual_to_date']
            if len(trail) > 1:
                ax.plot(*zip(*trail), color='#999999', linewidth=1, zorder=1)
            # Label the last projection when the year has no final figure yet.
            unfinished = not any(e.is_final for e in items)
            last_projection = next((e for e in reversed(items) if e.figure == 'projected_outturn'), None)
            labelled = 0
            for x, e in zip(xs, items):
                style = dict(FIGURE_STYLES[e.figure])
                style.pop('label')
                color = cmap(norm(mdates.date2num(e.report_date)))
                hollow = e.figure == 'latest_budget'
                ax.scatter(x, e.value / 1000, facecolors='none' if hollow else [color],
                           edgecolors=[color] if hollow else 'black', linewidths=1.6 if hollow else 0.6,
                           zorder=3, **style)
                if e.is_final or (unfinished and e is last_projection):
                    # Alternate above/below so adjacent actuals in the same year stay legible.
                    below = labelled % 2 == 1 and e not in flags
                    ax.annotate(format_k(e.value), (x, e.value / 1000), xytext=(0, -11 if below else 9),
                                textcoords='offset points', ha='center', va='top' if below else 'baseline',
                                fontsize=8, fontweight='bold')
                    labelled += 1
                if e in flags:
                    ax.scatter(x, e.value / 1000, marker='x', s=190, color='#d62728', linewidths=2.2, zorder=4)
                    ax.annotate(flags[e], (x, e.value / 1000), xytext=(8, -14), textcoords='offset points',
                                fontsize=7.5, color='#d62728', ha='left',
                                bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='none', alpha=0.85))
        for year in years:
            if f'{year}/{(year + 1) % 100:02d}' not in groups:
                ax.text(year, 0.04, 'no figures\nfound', transform=ax.get_xaxis_transform(), ha='center',
                        va='bottom', fontsize=8, color='#888888', style='italic')
        ax.set_title(FACILITY_TITLES[facility], fontweight='bold', loc='left')
        ax.set_ylabel('Income (£k)')
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'£{value:,.0f}k'))
        ax.grid(True, axis='y', linestyle=':', alpha=0.6)
        for year in years[:-1]:
            ax.axvline(year + 0.5, color='#e2e2e2', linewidth=0.8, zorder=0)
    last = axes[-1, 0]
    last.set_xticks(years)
    last.set_xticklabels([f'{year}/{(year + 1) % 100:02d}' for year in years])
    last.set_xlim(years[0] - 0.5, years[-1] + 0.5)
    last.set_xlabel('Fiscal year (April–March)')
    handles = [Line2D([], [], linestyle='none', markerfacecolor='none' if key == 'latest_budget' else '#888888',
                      markeredgecolor='#555555', marker=style['marker'], markersize=8, label=style['label'])
               for key, style in FIGURE_STYLES.items() if show_ytd or key != 'actual_to_date']
    handles.append(Line2D([], [], linestyle='none', marker='x', color='#d62728', markersize=10, markeredgewidth=2,
                          label='Contradicts earlier figure'))
    legend = fig.legend(handles=handles, loc='outside lower center', fontsize=8.5, frameon=False, ncol=4,
                        title=INCOME_SOURCE_NOTE, title_fontsize=8)
    legend.get_title().set(style='italic', color='#444444')
    colorbar = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axes[:, 0], pad=0.01, aspect=40)
    colorbar.set_label('Report date')
    colorbar.ax.yaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    fig.suptitle('Hampstead Heath swimming income: budgets, forecasts and actuals by report',
                 fontsize=14, fontweight='bold')
    return fig


# --- Shared helpers for the finance CSVs ------------------------------------------------------

COLOR_STAFF, COLOR_RUNNING, COLOR_ONE_OFF = '#4c72b0', '#dd8452', '#8172b3'
COLOR_SUBSIDY, COLOR_CONTRADICTION = '#c44e52', '#d62728'
FINANCE_NOTE = 'Source: Hampstead Heath, Highgate Wood & Queen\'s Park Committee papers (finance/*.csv, with page references).'


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def year_label(year: int) -> str:
    return f'{year}/{(year + 1) % 100:02d}'


def money_axis(ax, unit: str = 'k') -> None:
    if unit == 'k':
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'£{value:,.0f}k'))
    else:
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'£{value:,.2f}'))
    ax.grid(True, axis='y', linestyle=':', alpha=0.6)


def income_by_year(income_rows: list[dict[str, str]], facility: str) -> dict[str, dict[str, int]]:
    """Per fiscal year: annual review income, first-reported ledger actual, and latest projection."""
    result: dict[str, dict[str, int]] = defaultdict(dict)
    for row in sorted(income_rows, key=lambda item: item['report_date']):
        if row['facility'] != facility:
            continue
        value, year = int(row['value_gbp']), row['fiscal_year']
        if row['figure'] == 'annual_review_actual':
            result[year]['review'] = value
        elif row['figure'] == 'actual':
            result[year].setdefault('ledger', value)
        elif row['figure'] in ('projected_outturn', 'outturn_derived'):
            result[year]['projection'] = value
    return result


# --- Costs vs income (--chart costs) ----------------------------------------------------------

COST_COMPONENTS = (('employee', 'Staff', COLOR_STAFF), ('operational', 'Running costs', COLOR_RUNNING),
                   ('one_off', 'One-off capital contribution (access project) included in opex', COLOR_ONE_OFF))


def costs_by_year(cost_rows: list[dict[str, str]], facility: str) -> dict[str, dict[str, int]]:
    result: dict[str, dict[str, int]] = defaultdict(dict)
    for row in cost_rows:
        if row['facility'] == facility:
            result[row['fiscal_year']][row['category']] = int(row['value_gbp'])
    return result


def draw_costs(cost_rows, income_rows, figsize) -> plt.Figure:
    facilities = (('ponds', 'Bathing Ponds'), ('lido', 'Parliament Hill Lido'))
    years = list(range(2018, 2026))
    fig, axes = plt.subplots(len(facilities), 1, figsize=figsize, sharex=True, layout='constrained')
    for ax, (facility, title) in zip(axes, facilities):
        costs, income = costs_by_year(cost_rows, facility), income_by_year(income_rows, facility)
        top = 0
        for year in years:
            label = year_label(year)
            parts, incomes = costs.get(label, {}), income.get(label, {})
            bottom = 0
            for key, name, color in COST_COMPONENTS:
                if key in parts:
                    ax.bar(year, parts[key] / 1000, 0.6, bottom=bottom, color=color, label=name)
                    bottom += parts[key] / 1000
            if not bottom and 'total_expenditure' in parts:
                bottom = parts['total_expenditure'] / 1000
                ax.bar(year, bottom, 0.6, color='#bbbbbb', label='Total cost (no breakdown)')
            if bottom:
                ax.annotate(f'£{bottom:,.0f}k', (year, bottom), xytext=(0, 3), textcoords='offset points',
                            ha='center', fontsize=8, fontweight='bold')
            elif year >= 2023:
                ax.text(year, 0.04, 'cost breakdown\nno longer\npublished', transform=ax.get_xaxis_transform(),
                        ha='center', va='bottom', fontsize=8, color='#888888', style='italic')
            else:
                ax.text(year, 0.04, 'no figures\nfound', transform=ax.get_xaxis_transform(),
                        ha='center', va='bottom', fontsize=8, color='#888888', style='italic')
            review = incomes.get('review')
            actual = review or incomes.get('ledger')
            if bottom and actual is not None and actual < bottom * 1000:
                subsidy = parts.get('subsidy', bottom * 1000 - actual)
                ax.bar(year, bottom - actual / 1000, 0.6, bottom=actual / 1000, facecolor='none',
                       edgecolor=COLOR_SUBSIDY, hatch='///', linewidth=0, label='Subsidy (cost − income)')
                ax.annotate(f'subsidy £{subsidy / 1000:,.0f}k ({subsidy / (bottom * 1000):.0%})', (year, bottom),
                            xytext=(0, 14), textcoords='offset points', ha='center', fontsize=7.5,
                            color=COLOR_SUBSIDY)
            if 'one_off' in parts:
                # The annual review counts a capital contribution as operating expenditure; show the effect.
                one_off = parts['one_off'] / 1000
                net = (actual or 0) / 1000 - (bottom - one_off)
                ax.annotate(f'£{one_off:,.0f}k capital contribution to the\naccess project counted as\n'
                            f'operating expenditure. Without it:\n'
                            f'{"surplus" if net >= 0 else "subsidy"} £{abs(net):,.0f}k',
                            (year + 0.3, bottom - one_off / 2), xytext=(18, 0), textcoords='offset points',
                            va='center', fontsize=7.5, color=COLOR_ONE_OFF,
                            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=COLOR_ONE_OFF),
                            arrowprops=dict(arrowstyle='->', color=COLOR_ONE_OFF))
            if review is not None:
                ax.scatter(year, review / 1000, marker='D', s=70, color='black', zorder=4,
                           label='Income: annual swimming review')
            ledger = incomes.get('ledger')
            if ledger is not None and (review is None or abs(ledger - review) > 0.05 * review):
                contradicts = review is not None
                ax.scatter(year, ledger / 1000, marker='D', s=70, zorder=4,
                           facecolor='white', edgecolor=COLOR_CONTRADICTION if contradicts else 'black',
                           linewidths=1.8, label='Income: revenue report actual')
                if contradicts:
                    ax.plot([year, year], [review / 1000, ledger / 1000], color=COLOR_CONTRADICTION,
                            linestyle='--', linewidth=1.2, zorder=3)
                    ax.annotate(f'revenue report:\n£{ledger / 1000:,.0f}k', (year - 0.3, ledger / 1000), xytext=(-4, 0),
                                textcoords='offset points', ha='right', va='center', fontsize=7.5,
                                color=COLOR_CONTRADICTION)
            elif review is None and ledger is None and 'projection' in incomes:
                ax.scatter(year, incomes['projection'] / 1000, marker='o', s=60, facecolor='white',
                           edgecolor='black', linewidths=1.5, zorder=4, label='Income: latest projection')
            top = max(top, bottom, *(value / 1000 for value in incomes.values()))
        ax.set_title(title, fontweight='bold', loc='left')
        ax.set_ylabel('£k per year')
        ax.set_ylim(0, top * 1.18)
        money_axis(ax)
    axes[-1].set_xticks(years, [year_label(year) for year in years])
    axes[-1].set_xlabel('Fiscal year (April–March)')
    handles: dict[str, object] = {}
    for ax in axes:
        for handle, label in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(label, handle)
    legend = fig.legend(handles.values(), handles.keys(), loc='outside lower center', ncol=4, fontsize=8.5,
                        frameon=False, title=FINANCE_NOTE + ' Costs from the annual swimming reviews; '
                        '2020/21 affected by Covid closures.', title_fontsize=8)
    legend.get_title().set(style='italic', color='#444444')
    fig.suptitle('Hampstead Heath swimming: costs against income', fontsize=14, fontweight='bold')
    return fig


# --- Cost and income per swim (--chart per-swim) ----------------------------------------------

def per_swim_figures(cost_rows, income_rows, swim_rows) -> list[dict]:
    """Join swims with total cost and income for each facility-year where swims were published."""
    results = []
    for row in swim_rows:
        year, facility, swims = row['fiscal_year'], row['facility'], int(row['swims'])
        parts = ('lido', 'ponds') if facility == 'ponds+lido' else (facility,)
        cost = one_off = income = 0
        has_cost = has_income = True
        for part in parts:
            costs = costs_by_year(cost_rows, part).get(year, {})
            incomes = income_by_year(income_rows, part).get(year, {})
            has_cost &= 'total_expenditure' in costs
            cost += costs.get('total_expenditure', 0)
            one_off += costs.get('one_off', 0)
            value = incomes.get('review', incomes.get('projection'))
            has_income &= value is not None
            income += value or 0
        results.append({
            'year': year, 'facility': facility, 'swims': swims,
            'cost': cost / swims if has_cost else None, 'one_off': one_off / swims,
            'income': income / swims if has_income else None,
            'caveat': bool(row.get('note')),
        })
    return results


def draw_per_swim(cost_rows, income_rows, swim_rows, figsize) -> plt.Figure:
    figures = per_swim_figures(cost_rows, income_rows, swim_rows)
    panels = [('ponds', 'Bathing Ponds'), ('lido', 'Parliament Hill Lido'), ('ponds+lido', 'Lido + Ponds combined')]
    years = sorted({int(item['year'][:4]) for item in figures})
    fig, axes = plt.subplots(len(panels), 1, figsize=figsize, sharex=True, layout='constrained')
    for ax, (facility, title) in zip(axes, panels):
        for item in (f for f in figures if f['facility'] == facility):
            x = int(item['year'][:4])
            if item['cost'] is not None:
                recurring = item['cost'] - item['one_off']
                ax.bar(x, recurring, 0.6, color=COLOR_STAFF, label='Cost per swim')
                if item['one_off']:
                    ax.bar(x, item['one_off'], 0.6, bottom=recurring, color=COLOR_ONE_OFF,
                           label='One-off capital contribution (access project) per swim, included in opex')
                ax.annotate(f'£{item["cost"]:.2f}', (x, item['cost']), xytext=(0, 3), textcoords='offset points',
                            ha='center', fontsize=8.5, fontweight='bold')
            top = max(value for value in (item['cost'], item['income']) if value is not None)
            ax.annotate(f'{item["swims"]:,} swims{"*" if item["caveat"] else ""}', (x, top), xytext=(0, 16),
                        textcoords='offset points', ha='center', fontsize=7.5, color='#555555')
            if item['income'] is not None:
                ax.scatter(x, item['income'], marker='D', s=70, color='black', zorder=4, label='Income per swim')
                ax.annotate(f'£{item["income"]:.2f}', (x, item['income']), xytext=(9, 0),
                            textcoords='offset points', va='center', fontsize=8.5)
                if item['cost'] is not None and item['income'] < item['cost']:
                    ax.bar(x, item['cost'] - item['income'], 0.6, bottom=item['income'], facecolor='none',
                           edgecolor=COLOR_SUBSIDY, hatch='///', linewidth=0, label='Subsidy per swim')
        ax.set_title(title, fontweight='bold', loc='left')
        ax.set_ylabel('£ per swim')
        money_axis(ax, unit='£')
        ax.set_ylim(0, ax.get_ylim()[1] * 1.25)
    axes[-1].set_xticks(years, [year_label(year) for year in years])
    axes[-1].set_xlim(years[0] - 0.6, years[-1] + 0.6)
    axes[-1].set_xlabel('Fiscal year (April–March); only years with published swim counts')
    handles: dict[str, object] = {}
    for ax in axes:
        for handle, label in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(label, handle)
    legend = fig.legend(handles.values(), handles.keys(), loc='outside lower center', ncol=4, fontsize=8.5,
                        frameon=False, title=FINANCE_NOTE + ' *2018/19 swims estimated; 2020/21 swims Jul–Jan only (Covid); '
                        '2025/26 income is the Feb 2026 projection.', title_fontsize=8)
    legend.get_title().set(style='italic', color='#444444')
    fig.suptitle('Hampstead Heath swimming: cost and income per swim', fontsize=14, fontweight='bold')
    return fig


# --- Capital project timeline (--chart capital) -----------------------------------------------

SWIMMING_PROJECT = 'Swimming Facilities - Safety, Access & Security Improvements'
LIDO_PV_PROJECT = 'Parliament Hill Lido Photovoltaic Panels'
CAPITAL_GAP_DAYS = 450
CAPITAL_MILESTONES = (
    ('2022-02-09', 'Gateway 2:\n£697k (£755k incl. risk)'),
    ('2022-06-15', 'Gateway 3/4:\n£691k'),
    ('2023-02-08', 'All tenders above\n£490k estimate'),
    ('2023-07-17', '£257k from Heath\nlocal risk budget'),
    ('2025-10-21', 'First reported at\n£1,011k'),
)


def capital_series(rows, project: str, measures: tuple[str, ...]) -> list[tuple[date, int]]:
    by_date: dict[date, int] = {}
    for row in rows:
        if row['project'] == project and row['measure'] in measures:
            by_date[date.fromisoformat(row['report_date'])] = int(row['value_gbp'])
    return sorted(by_date.items())


def step_with_gaps(ax, series, color: str, label: str, end: date) -> None:
    """Step line; segments spanning more than a year with no reports are dashed."""
    points = series + [(end, series[-1][1])]
    for (d0, v0), (d1, v1) in zip(points, points[1:]):
        gap = (d1 - d0).days > CAPITAL_GAP_DAYS
        ax.plot([d0, d1], [v0 / 1000, v0 / 1000], color=color, linewidth=2.2,
                linestyle='--' if gap else '-', label=label)
        ax.plot([d1, d1], [v0 / 1000, v1 / 1000], color=color, linewidth=2.2, linestyle='--' if gap else '-')
        label = None
    ax.scatter([d for d, _ in series], [v / 1000 for _, v in series], color=color, s=30, zorder=4)


def draw_capital(rows, figsize) -> plt.Figure:
    estimate = capital_series(rows, SWIMMING_PROJECT,
                              ('total_estimated_cost_excl_risk', 'estimated_cost', 'total_estimated_cost'))
    approved = capital_series(rows, SWIMMING_PROJECT, ('approved_budget',))
    spent = capital_series(rows, SWIMMING_PROJECT, ('spent_to_date', 'spent_and_committed'))
    award = capital_series(rows, SWIMMING_PROJECT, ('capital_funding_awarded',))[0]
    pre_tender = capital_series(rows, SWIMMING_PROJECT, ('pre_tender_estimate',))
    end = date(2027, 1, 31)
    fig, (ax, ax_pv) = plt.subplots(2, 1, figsize=figsize, sharex=True, layout='constrained',
                                    gridspec_kw={'height_ratios': [3, 1]})
    gap_start = max(d for d, _ in estimate if d.year <= 2023)
    gap_end = min(d for d, _ in estimate if d.year >= 2025)
    for axis in (ax, ax_pv):
        axis.axvspan(gap_start, gap_end, color='#f2f2f2', zorder=0)
    ax.text(gap_start + (gap_end - gap_start) / 2, 0.97, 'No budget updates in\nthis committee\'s papers',
            transform=ax.get_xaxis_transform(), ha='center', va='top', fontsize=8.5, color='#777777', style='italic')
    ax.axhline(award[1] / 1000, color='#555555', linestyle=':', linewidth=1.4)
    ax.scatter(award[0], award[1] / 1000, marker='*', s=160, color='#555555', zorder=5)
    ax.annotate(f'£{award[1] / 1000:,.0f}k awarded {award[0]:%b %Y}', (award[0], award[1] / 1000), xytext=(8, 4),
                textcoords='offset points', fontsize=8, color='#555555')
    spent_label = 'Spent to date (incl. committed at gateways)'
    for (d0, v0), (d1, v1) in zip(spent, spent[1:]):
        # Spending between reports more than CAPITAL_GAP_DAYS apart is unknown: shade it faintly.
        gap = (d1 - d0).days > CAPITAL_GAP_DAYS
        ax.fill_between([d0, d1], [v0 / 1000, v1 / 1000], color='#55a868', alpha=0.12 if gap else 0.35,
                        linewidth=0, label=None if gap else spent_label)
        if not gap:
            spent_label = None
        ax.plot([d0, d1], [v0 / 1000, v1 / 1000], color='#55a868', linestyle=':' if gap else '-')
    ax.scatter([d for d, _ in spent], [v / 1000 for _, v in spent], color='#55a868', s=18, zorder=4)
    step_with_gaps(ax, estimate, '#c44e52', 'Total estimated cost', end)
    step_with_gaps(ax, approved, '#4c72b0', 'Approved budget', end)
    for d, value in pre_tender:
        ax.scatter(d, value / 1000, marker='x', s=80, color='black', zorder=5, label='Pre-tender estimate')
    for index, (when, text) in enumerate(CAPITAL_MILESTONES):
        when = date.fromisoformat(when)
        ax.axvline(when, color='#999999', linewidth=0.8, linestyle='-', zorder=1)
        ax.text(when, 1210 - 110 * (index % 2), text, fontsize=7.5, ha='left', va='top', color='#333333',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='#cccccc', alpha=0.9))
    final = estimate[-1][1]
    ax.annotate(f'£{final / 1000:,.0f}k\n+{final / award[1] - 1:.0%} vs £{award[1] / 1000:,.0f}k',
                (end, final / 1000), xytext=(6, 0), textcoords='offset points', va='center', fontsize=9,
                fontweight='bold', color='#c44e52')
    ax.set_ylim(0, 1250)
    ax.set_ylabel('£k')
    money_axis(ax)
    ax.set_title('Swimming Facilities – Safety, Access & Security Improvements', fontweight='bold', loc='left')
    ax.legend(loc='upper center', bbox_to_anchor=(0.66, 0.83), fontsize=8.5)
    pv_cost = capital_series(rows, LIDO_PV_PROJECT, ('total_estimated_cost',))
    pv_spent = capital_series(rows, LIDO_PV_PROJECT, ('spent_to_date',))
    ax_pv.plot(*zip(*[(d, v / 1000) for d, v in pv_cost]), color='#c44e52', marker='o', label='Total estimated cost')
    ax_pv.plot(*zip(*[(d, v / 1000) for d, v in pv_spent]), color='#55a868', marker='o', label='Spent to date')
    for d, value in pv_cost:
        ax_pv.annotate(f'£{value / 1000:,.0f}k', (d, value / 1000), xytext=(6, 2), textcoords='offset points',
                       fontsize=8)
    ax_pv.set_ylim(0, 550)
    ax_pv.set_ylabel('£k')
    money_axis(ax_pv)
    ax_pv.set_title('Parliament Hill Lido photovoltaic panels', fontweight='bold', loc='left')
    ax_pv.legend(loc='upper left', fontsize=8)
    ax_pv.set_xlim(date(2021, 3, 1), end)
    ax_pv.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    ax_pv.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax_pv.set_xlabel('Report date. Sources: finance/swimming-capital.csv; 2025–26 figures from OCR of image tables.',
                     fontsize=8.5)
    fig.suptitle('Hampstead Heath swimming capital projects: budget and spend by report date',
                 fontsize=14, fontweight='bold')
    return fig


# --- Planned maintenance (--chart maintenance) ------------------------------------------------

MAINTENANCE_BUILDINGS = (
    ('Parliament Hill Lido', ('Lido',)),
    ("Men's Pond", ('Mens', "Men's", 'Highgate Ponds')),
    ("Ladies' Pond", ('Ladies', 'Kenwood')),
    ('Mixed Pond', ('Mixed',)),
)


def maintenance_building(item: str) -> str:
    for building, keys in MAINTENANCE_BUILDINGS:
        if any(key in item for key in keys):
            return building
    return 'All ponds: infrastructure'


def draw_maintenance(rows, figsize) -> plt.Figure:
    planned = [row for row in rows if row['kind'] == 'planned_cwp']
    years = sorted({row['fiscal_year'] for row in planned})
    buildings = [name for name, _ in MAINTENANCE_BUILDINGS] + ['All ponds: infrastructure']
    totals = {(b, y): 0 for b in buildings for y in years}
    counts = dict.fromkeys(totals, 0)
    for row in planned:
        key = (maintenance_building(row['item']), row['fiscal_year'])
        totals[key] += int(row['value_gbp'])
        counts[key] += 1
    fig, ax = plt.subplots(figsize=figsize, layout='constrained')
    colors = ('#8c8c8c', '#4c72b0')
    height = 0.38
    for index, year in enumerate(years):
        ys = [len(buildings) - 1 - b + (0.5 - index) * height for b in range(len(buildings))]
        values = [totals[(building, year)] / 1000 for building in buildings]
        ax.barh(ys, values, height, color=colors[index % 2],
                label=f'{year} CWP ({"deferred & reserve lists, not funded that year" if index == 0 else "project list"}): '
                      f'£{sum(values):,.0f}k total')
        for y, value, building in zip(ys, values, buildings):
            n = counts[(building, year)]
            ax.annotate(f'£{value:,.1f}k ({n} item{"s" if n != 1 else ""})' if n else 'none',
                        (value, y), xytext=(4, 0), textcoords='offset points', va='center', fontsize=8.5)
    ax.set_yticks(range(len(buildings) - 1, -1, -1), buildings)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f'£{value:,.0f}k'))
    ax.grid(True, axis='x', linestyle=':', alpha=0.6)
    ax.set_xlim(0, max(totals.values()) / 1000 * 1.3)
    ax.legend(loc='lower right', fontsize=9)
    ax.set_xlabel('Planned Cyclical Works Programme spend (£k). Largest 2026/27 item: '
                  'Lido landlord\'s lighting & power rewire £180k (£30k on the 2021/22 reserve list). '
                  'Source: finance/swimming-maintenance.csv.', fontsize=8.5)
    fig.suptitle('Planned repairs and maintenance for swimming buildings', fontsize=14, fontweight='bold')
    return fig


# --- Heath staff costs with swimming share (--chart staff) ------------------------------------

NI_CHANGES = {
    '2025/26': 'Employer NI from 6 Apr 2025: rate 13.8% → 15%,\nsecondary threshold £9,100 → £5,000 per employee',
}
STAFF_COMPONENTS = (('salaries', 'Salaries and wages', '#4c72b0'), ('national_insurance', 'Employer NI', '#55a868'),
                    ('employer_pension', 'Employer pension', '#8172b3'))


def staff_series(heath_rows, cost_rows) -> dict:
    """Heath staff components and headcount per year, swimming staff costs, and estimates for later years."""
    heath: dict[str, dict[str, int]] = defaultdict(dict)
    for row in heath_rows:
        if row['figure'] == 'accounts_actual':
            # Later accounts restate earlier years (e.g. headcount); keep the latest report's figure.
            heath[row['fiscal_year']][row['component']] = int(row['value'])
    swim: dict[str, int] = defaultdict(int)
    overspends: dict[str, int] = defaultdict(int)
    for row in cost_rows:
        if row['category'] == 'employee':
            swim[row['fiscal_year']] += int(row['value_gbp'])
        elif row['category'] == 'seasonal_lifeguards_overspend':
            overspends[row['fiscal_year']] += int(row['value_gbp'])
    shares = {year: swim[year] / heath[year]['total_staff_costs'] for year in swim if year in heath}
    last = max(shares)
    estimates = {}
    for year in sorted(heath):
        if year > last:
            total = heath[year]['total_staff_costs']
            central = swim[last] * total / heath[last]['total_staff_costs']
            # A swimming-specific overspend (e.g. extra lifeguards) can push costs above the scaled
            # estimate, so the band's upper edge allows for it.
            overspend = overspends.get(year, 0)
            estimates[year] = {
                'central': central, 'low': min(shares.values()) * total,
                'high': max(max(shares.values()) * total, central + overspend), 'overspend': overspend,
            }
    return {'heath': dict(heath), 'swim': dict(swim), 'shares': shares, 'estimates': estimates}


def draw_staff(heath_rows, cost_rows, figsize) -> plt.Figure:
    data = staff_series(heath_rows, cost_rows)
    heath, swim, shares, estimates = data['heath'], data['swim'], data['shares'], data['estimates']
    years = sorted(heath)
    xs = [int(year[:4]) for year in years]
    fig, ax = plt.subplots(figsize=figsize, layout='constrained')
    bottoms = [0.0] * len(years)
    for key, label, color in STAFF_COMPONENTS:
        values = [heath[year].get(key, 0) / 1000 for year in years]
        ax.bar(xs, values, 0.62, bottom=bottoms, color=color, alpha=0.55, label=f'Heath: {label}')
        bottoms = [b + v for b, v in zip(bottoms, values)]
    for x, year, top in zip(xs, years, bottoms):
        headcount = heath[year].get('average_headcount')
        ax.annotate(f'£{top:,.0f}k' + (f'\n{headcount} staff' if headcount else ''), (x, top), xytext=(0, 3),
                    textcoords='offset points', ha='center', fontsize=8)
    actual_years = sorted(shares)
    ax_x = [int(year[:4]) for year in actual_years]
    ax.plot(ax_x, [swim[year] / 1000 for year in actual_years], color='#c44e52', marker='D', markersize=8,
            linewidth=2.2, label='Swimming staff costs (annual swimming reviews)', zorder=5)
    for x, year in zip(ax_x, actual_years):
        ax.annotate(f'£{swim[year] / 1000:,.0f}k', (x, swim[year] / 1000), xytext=(0, -15),
                    textcoords='offset points', ha='center', fontsize=8.5, fontweight='bold', color='#c44e52',
                    bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.85))
    est_years = sorted(estimates)
    est_x = [int(ax_x[-1])] + [int(year[:4]) for year in est_years]
    last = actual_years[-1]
    lows = [swim[last] / 1000] + [estimates[year]['low'] / 1000 for year in est_years]
    highs = [swim[last] / 1000] + [estimates[year]['high'] / 1000 for year in est_years]
    centrals = [swim[last] / 1000] + [estimates[year]['central'] / 1000 for year in est_years]
    ax.fill_between(est_x, lows, highs, color='#c44e52', alpha=0.3, zorder=4, edgecolor='#c44e52', linewidth=0.8,
                    label=f'Estimate range: observed share {min(shares.values()):.0%}–{max(shares.values()):.0%} '
                          '(upper edge raised by any reported lifeguard overspend)')
    ax.plot(est_x, centrals, color='#c44e52', linestyle='--', linewidth=1.8, marker='o', markerfacecolor='white',
            label=f'Estimate: {last} swimming staff scaled with Heath staff costs')
    for x, year in zip(est_x[1:], est_years):
        e = estimates[year]
        ax.annotate(f'~£{e["central"] / 1000:,.0f}k\n(£{e["low"] / 1000:,.0f}–{e["high"] / 1000:,.0f}k)',
                    (x, e['low'] / 1000), xytext=(0, -4), textcoords='offset points', ha='center', va='top',
                    fontsize=7.5,
                    color='#c44e52', bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.85))
    for x, year in zip(est_x[1:], est_years):
        e = estimates[year]
        if e['overspend']:
            ax.annotate('', (x, (e['central'] + e['overspend']) / 1000), xytext=(x, e['central'] / 1000),
                        arrowprops=dict(arrowstyle='->', color='#8b0000', linewidth=2), zorder=6)
            ax.annotate(f'+£{e["overspend"] / 1000:,.0f}k seasonal lifeguard\noverspend (outturn) → '
                        f'~£{(e["central"] + e["overspend"]) / 1000:,.0f}k', (x, (e['central'] + e['overspend']) / 1000),
                        xytext=(-14, 38), textcoords='offset points', ha='right', va='bottom', fontsize=7.5,
                        color='#8b0000', zorder=6, arrowprops=dict(arrowstyle='-', color='#8b0000', linewidth=0.8),
                        bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='#8b0000', alpha=0.9))
    for x, year in zip(xs, years):
        if year in NI_CHANGES:
            previous = years[years.index(year) - 1]
            ni, ni_before = heath[year]['national_insurance'], heath[previous]['national_insurance']
            pay_growth = heath[year]['salaries'] / heath[previous]['salaries']
            policy = ni - ni_before * pay_growth
            ni_mid = (heath[year]['salaries'] + ni / 2) / 1000
            ax.annotate(f'{NI_CHANGES[year]}\nHeath employer NI +£{(ni - ni_before) / 1000:,.0f}k '
                        f'(+{ni / ni_before - 1:.0%}) while salaries rose {pay_growth - 1:.1%}:\n'
                        f'≈£{policy / 1000:,.0f}k a year attributable to the NI change',
                        (x + 0.31, ni_mid), xytext=(x - 1.6, max(bottoms) * 1.1), textcoords='data',
                        ha='right', va='center', fontsize=7.5, color='#2d6a3e',
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='#55a868'),
                        arrowprops=dict(arrowstyle='->', color='#55a868', connectionstyle='arc3,rad=-0.2'))
    ax_share = ax.twinx()
    ax_share.plot(ax_x, [shares[year] * 100 for year in actual_years], color='#333333', marker='s', markersize=6,
                  linestyle=':', label='Swimming share of Heath staff costs (right axis)')
    for x, year in zip(ax_x, actual_years):
        ax_share.annotate(f'{shares[year]:.1%}', (x, shares[year] * 100), xytext=(10, 0), textcoords='offset points',
                          va='center', fontsize=8, color='#333333')
    ax_share.set_ylim(0, 60)
    ax_share.set_ylabel('Swimming share of Heath staff costs (%)')
    ax_share.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value:.0f}%'))
    ax.set_ylim(0, max(bottoms) * 1.22)
    ax.set_ylabel('£k per year')
    money_axis(ax)
    ax.set_xticks(xs, [year_label(x) for x in xs])
    ax.set_xlabel('Fiscal year (April–March)')
    handles, labels = ax.get_legend_handles_labels()
    share_handles, share_labels = ax_share.get_legend_handles_labels()
    legend = fig.legend(handles + share_handles, labels + share_labels, loc='outside lower center', ncol=3,
                        fontsize=8.5, frameon=False, title=FINANCE_NOTE + ' Heath staff costs from the charity '
                        'accounts (finance/heath-costs.csv); 2025/26 draft; 2024/25 headcount restated (78 → 88).',
                        title_fontsize=8)
    legend.get_title().set(style='italic', color='#444444')
    fig.suptitle('Hampstead Heath staff costs and the swimming share', fontsize=14, fontweight='bold')
    return fig


# --- Cyclical Works Programme pies (--chart cwp) ----------------------------------------------

# (site, substrings matched against the item text in order); unmatched items go to Misc.
CWP_SITES = (
    ("Men's Pond", ('Mens Bathing', "Men's Bathing", 'Highgate Ponds')),
    ("Ladies' Pond", ('Ladies Bathing',)),
    ('Mixed Pond', ('Mixed Bathing',)),
    ('Lido', ('Lido',)),
    ('Bowling Green', ('Bowling Green',)),
    ('General/Infrastructure', ('General/Infrastructure',)),
    ('Playground', ('Playground',)),
    ('Athletics Track', ("Athletic",)),
    ('Football Changing Rooms', ('Football Changing',)),
    ('Golders Hill Park', ('Golders Hill Park',)),
)
CWP_MISC = 'Misc'
CWP_SWIMMING = ("Men's Pond", "Ladies' Pond", 'Mixed Pond', 'Lido')
CWP_COLORS = {
    "Men's Pond": '#1f77b4', "Ladies' Pond": '#17becf', 'Mixed Pond': '#9edae5', 'Lido': '#08519c',
    'Bowling Green': '#bcbd22', 'General/Infrastructure': '#7f7f7f', 'Playground': '#e377c2',
    'Athletics Track': '#d62728', 'Football Changing Rooms': '#2ca02c', 'Golders Hill Park': '#ff7f0e',
    CWP_MISC: '#c7c7c7',
}
CWP_MIN_SLICE = 0.06
CWP_STATUS = {
    '2026/27': 'Planned programme for April 2026–March 2027 (Year 3 of the City Surveyor\'s five-year CWP); '
               'not actual spend.',
    '2020/21': 'Planned "actual list" bid (Sept 2019); some items recur on later lists, so not all were delivered.',
}


def cwp_site(item: str) -> str:
    for site, keys in CWP_SITES:
        if any(key in item for key in keys):
            return site
    return CWP_MISC


CWP_BUILDING_NOISE = re.compile(
    r"Parliament Hill Fields|Highgate Ponds|Kenwood|Buildings Complex|Complex|Mens Bathing|Men's Bathing|"
    r"Ladies Bathing|Bowling Green|Athletic's Track|Traditional Playground Building|Football Changing Rooms & "
    r'RSPB Project Centre "The Hive"|Lido|Staff Yard')


def cwp_short_name(item: str) -> str:
    """The work described by an item, with only the part of its location not implied by the site."""
    parts = [part.strip() for part in item.split(' - ') if part.strip()]
    work = parts[-1]
    if len(parts) > 2 and not any(word in parts[-2] for word in ('General', 'Infrastructure')):
        building = re.sub(r'\s+', ' ', CWP_BUILDING_NOISE.sub('', parts[-2])).strip(' -&')
        if building:
            work = f'{building}: {work}'
    return work[:1].upper() + work[1:].lower()


def spread_labels(positions: list[float], gap: float) -> list[float]:
    """Push sorted label heights apart so neighbours are at least `gap` apart."""
    order = sorted(range(len(positions)), key=lambda i: positions[i], reverse=True)
    result = list(positions)
    for previous, current in zip(order, order[1:]):
        result[current] = min(result[current], result[previous] - gap)
    return result


def cwp_items(rows, year: str) -> list[dict]:
    items = [{'site': cwp_site(row['item']), 'name': cwp_short_name(row['item']), 'value': int(row['value_gbp'])}
             for row in rows if row['fiscal_year'] == year and row['list'] in ('project_list', 'actual_list')]
    return [item for item in items if item['value'] > 0]


def draw_cwp(rows, year: str, figsize) -> plt.Figure:
    items = cwp_items(rows, year)
    total = sum(item['value'] for item in items)
    sites = [site for site, _ in CWP_SITES] + [CWP_MISC]
    totals = {site: sum(i['value'] for i in items if i['site'] == site) for site in sites}
    present = [site for site in sites if totals[site]]
    fig = plt.figure(figsize=figsize, layout='constrained')
    grid = fig.add_gridspec(4, 5, width_ratios=[1.5, 1.5, 1, 1, 1])
    ax = fig.add_subplot(grid[:, :2])
    # Swimming sites first, largest first, so the exploded wedges sit together on the right.
    present = sorted(present, key=lambda s: (s not in CWP_SWIMMING, -totals[s]))
    wedges, _ = ax.pie([totals[s] for s in present], colors=[CWP_COLORS[s] for s in present], startangle=90,
                       counterclock=False, explode=[0.08 if s in CWP_SWIMMING else 0 for s in present],
                       wedgeprops=dict(edgecolor='white', linewidth=1.2))
    anchors = []
    for wedge in wedges:
        angle = np.deg2rad((wedge.theta1 + wedge.theta2) / 2)
        anchors.append((np.cos(angle), np.sin(angle)))
    label_y = [1.25 * y for _, y in anchors]
    for side in (1, -1):
        indices = [i for i, (x, _) in enumerate(anchors) if (x >= 0) == (side == 1)]
        spread = spread_labels([label_y[i] for i in indices], 0.17)
        for i, y in zip(indices, spread):
            label_y[i] = y
    for (x, y), site, text_y in zip(anchors, present, label_y):
        swimming = site in CWP_SWIMMING
        ax.annotate(f'{site}\n{format_gbp(totals[site])} ({totals[site] / total:.0%})', (0.95 * x, 0.95 * y),
                    xytext=(1.3 * (1 if x >= 0 else -1) * max(abs(x), 0.55), text_y),
                    ha='left' if x >= 0 else 'right', va='center',
                    fontsize=12 if swimming else 10.5, fontweight='bold' if swimming else 'normal',
                    arrowprops=dict(arrowstyle='-', color='#888888', linewidth=0.8))
    swim_total = sum(totals[s] for s in CWP_SWIMMING)
    missing = [s for s in sites if not totals[s]]
    ax.set_title(f'By site — total {format_gbp(total)}\nSwimming (exploded): {format_gbp(swim_total)} '
                 f'({swim_total / total:.0%})' + (f'; no items: {", ".join(missing)}' if missing else ''),
                 fontsize=13, fontweight='bold', pad=40)
    order = [s for s in CWP_SWIMMING if totals[s]] + sorted(
        (s for s in present if s not in CWP_SWIMMING), key=lambda s: -totals[s])
    slots = [(r, c) for r in range(4) for c in range(2, 5)]
    for site, (r, c) in zip(order, slots):
        sub = fig.add_subplot(grid[r, c])
        site_items = sorted((i for i in items if i['site'] == site), key=lambda i: -i['value'])
        # Swimming sites list more of their items.
        minimum, limit = (0.025, 10) if site in CWP_SWIMMING else (CWP_MIN_SLICE, 7)
        shown = [i for i in site_items if i['value'] >= minimum * totals[site]][:limit]
        rest = [i for i in site_items if i not in shown]
        values = [i['value'] for i in shown] + ([sum(i['value'] for i in rest)] if rest else [])
        labels = [f'{i["name"][:46]} {format_gbp(i["value"])}' for i in shown]
        if rest:
            labels.append(f'{len(rest)} other item{"s" if len(rest) > 1 else ""} {format_gbp(values[-1])}')
        base = CWP_COLORS[site]
        shades = [plt.matplotlib.colors.to_rgba(base, alpha=1 - 0.55 * k / max(1, len(values) - 1))
                  for k in range(len(values))]
        sub.pie(values, colors=shades, startangle=90, counterclock=False, radius=0.8,
                wedgeprops=dict(edgecolor='white', linewidth=0.8))
        sub.legend([plt.Rectangle((0, 0), 1, 1, color=color) for color in shades], labels, loc='upper center',
                   bbox_to_anchor=(0.5, 0.08), fontsize=7.6, frameon=False, handlelength=0.8)
        sub.set_title(f'{site}: {format_gbp(totals[site])} ({len(site_items)} item{"s" if len(site_items) > 1 else ""})',
                      fontsize=10.5, fontweight='bold', color=base if site in CWP_SWIMMING else 'black')
    fig.suptitle(f'Hampstead Heath Cyclical Works Programme (CWP) {year} — planned repairs and maintenance',
                 fontsize=16, fontweight='bold')
    source = next(row for row in rows if row['fiscal_year'] == year and row['list'] in ('project_list', 'actual_list'))
    status = CWP_STATUS.get(year, 'Planned list; not actual spend.')
    fig.text(0.5, -0.01, f'Source: col-pdfs/hhhwqp/{source["source"]} (HHHWQP Committee, {source["report_date"]}), '
             f'via finance/cwp.csv. {status} Lido includes the café; £0 items omitted. Sites assigned by keyword '
             '(see finance/cwp.md).', ha='center', fontsize=9, style='italic', color='#444444', wrap=True)
    return fig


def parse_figsize(value: str) -> tuple[float, float]:
    try:
        width, height = (float(part) for part in value.split(','))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f'Invalid --figsize {value!r}; expected "WIDTH,HEIGHT"') from exc
    return width, height


# --- CWP timeline (--chart cwp-timeline) -------------------------------------------------------

CWP_TIMELINE_YEARS = tuple(f'{y}/{(y + 1) % 100:02d}' for y in range(2015, 2027))
# (site, track label, regex on the item text). Items are matched to the first track whose regex matches.
CWP_TRACKS = (
    ('Lido', 'Lido fabric repairs', r'LIDO FABRIC'),
    ('Lido', 'Lido info centre fire alarm', r'FIRE ALARM.*LIDO INFO'),
    ('Lido', "Landlord's lighting & power rewire", r'Lido.*LANDLORDS LIGHTING & POWER REWIRE'),
    ('Lido', 'Roller shutters', r'Lido.*ROLLER SHUTTER'),
    ('Lido', 'Decorations (Lido)', r'Lido.*DECORATIONS \(LIDO\)'),
    ('Lido', 'External/internal decorations', r'Lido.*EXTERNAL/INTERNAL DECORATIONS$'),
    ('Lido', 'Booster set (poolside)', r'Lido.*BOOSTER SET'),
    ('Lido', 'Pool water system', r'Lido.*POOL WATER'),
    ('Lido', 'Hot water boilers & plant', r'Lido.*HOT WATER'),
    ('Lido', 'Changing room refurbishment', r'Lido.*CHANGING ROOM REFURBISHMENT'),
    ('Lido', 'Heating distribution', r'Lido.*HEATING DISTRIBUTION'),
    ('Lido', 'Security alarm', r'Lido.*SECURITY ALARM'),
    ('Lido', 'Café works', r'Lido.*(Café|CAFE)'),
    ("Men's Pond", 'Jetty & decking', r'JETTY'),
    ("Men's Pond", 'Sewage pump (changing enclosure)', r'Mens Bathing.*SEWAGE PUMP'),
    ("Men's Pond", 'Drainage overhaul (Highgate Ponds)', r'Highgate Ponds.*DRAINAGE OVERHAUL'),
    ("Men's Pond", 'Toilets roof', r"(Pond Toilets.*ROOF|Highgate Ponds - ROOF REPLACEMENT|Men's Bathing Pond - ROOF)"),
    ("Men's Pond", 'Toilets decorations', r"(Mens|Men's) Bathing Pond Toilets - (EXTERNAL|INTERNAL) DECORATIONS"),
    ("Men's Pond", 'Changing enclosure decorations', r'Changing Enclosure - (EXTERNAL|INTERNAL)'),
    ("Men's Pond", 'Life Buoys & lifeguard hut', r'(Life Buoys|Lifeguards Hut)'),
    ("Men's Pond", 'Fencing (Highgate Ponds)', r'Highgate Ponds.*FENCING'),
    ('Mixed Pond', 'Decorations', r'Mixed Bathing.*DECORATIONS'),
    ('Mixed Pond', 'Sewage pumps & toilets', r'Mixed Bathing.*(SEWAGE|TOILET)'),
    ('Mixed Pond', 'Fencing', r'Mixed Bathing.*FENCING'),
    ('Mixed Pond', 'Decking & flooring', r'Mixed Bathing.*(DECKING|FLOORING)'),
    ("Ladies' Pond", 'External decoration', r'Ladies Bathing.*DECORATION'),
    ("Ladies' Pond", 'Pool lift', r'Ladies Bathing.*POOL LIFT'),
    ("Ladies' Pond", 'Showers & kitchen (Ladies\')', r'$^'),
    ("Ladies' Pond", 'Pond facility refurbishment (Kenwood)', r'$^'),
    ('Pond infrastructure', 'Desilting (ponds)', r'DESILTING \((SMALL|ALL) PONDS\)'),
    ('Pond infrastructure', 'Test inlet/outlet pipes & valves', r'TEST OF ALL INLET'),
    ('Pond infrastructure', 'Valve replacement (all ponds)', r'VALVE REPLACEMENT'),
)
CWP_LIST_STYLE = {  # list -> (marker, face colour, edge colour, legend label)
    'bid_list': ('o', 'white', '#2171b5', 'Bid / provisional list (2015/16–2017/18)'),
    'actual_list': ('o', '#2171b5', '#2171b5', 'Approved "actual list" (2018/19, 2020/21)'),
    'deferred_list': ('v', '#fd8d3c', '#d94801', '2021/22 deferred (not funded)'),
    'reserve_list': ('s', 'white', '#969696', '2021/22 reserve list (not funded)'),
    'forecast': ('D', '#bcbddc', '#54278f', '2025/26 five-year programme forecast'),
    'project_list': ('o', '#08306b', '#08306b', '2026/27 project list (planned, underway)'),
}
CWP_EVENT_STYLE = {  # event -> (marker, colour, legend label)
    'completed': ('*', '#238b45', 'Completed (reported)'),
    'spent': ('*', '#74c476', 'Spend reported in outturn'),
    'started': ('>', '#238b45', 'Started on site (reported)'),
    'slipped': ('X', '#d62728', 'Slipped / delayed (reported)'),
    'rephased': ('X', '#d62728', None),
}


def cwp_track(item: str):
    for site, label, pattern in CWP_TRACKS:
        if re.search(pattern, item):
            return site, label
    return None


def cwp_timeline_series(rows, events):
    """Return ({(site, track): {year: [(list, value)]}}, {site: {year: (n, total)}} untracked, events, years with lists)."""
    tracked, other, list_years = {}, {}, set()
    swimming = set(CWP_SWIMMING)
    for r in rows:
        year, item, value = r['fiscal_year'], r['item'], int(r['value_gbp'])
        list_years.add(year)
        key = cwp_track(item)
        if key:
            tracked.setdefault(key, {}).setdefault(year, []).append((r['list'], value))
        elif cwp_site(item) in swimming:
            n, total = other.setdefault(cwp_site(item), {}).get(year, (0, 0))
            other[cwp_site(item)][year] = (n + 1, total + value)
    timeline_events = []
    labels = {label: site for site, label, _ in CWP_TRACKS}
    for e in events:
        value = int(e['value_gbp']) if e['value_gbp'] else None
        if e['event'] == 'forecast' and e['track'] in labels:
            tracked.setdefault((labels[e['track']], e['track']), {}).setdefault(e['fiscal_year'], []).append(
                ('forecast', value))
        else:
            timeline_events.append((e['fiscal_year'], e['track'], e['event'], value, e['note']))
    return tracked, other, timeline_events, list_years


def draw_cwp_timeline(rows, events, figsize) -> plt.Figure:
    tracked, other, timeline_events, list_years = cwp_timeline_series(rows, events)
    years = CWP_TIMELINE_YEARS
    x = {y: i for i, y in enumerate(years)}
    sites = ('Lido', "Men's Pond", 'Mixed Pond', "Ladies' Pond", 'Pond infrastructure')
    layout, y = [], 0
    for site in sites:
        layout.append(('header', site, y)); y += 1
        for s_, label, _ in CWP_TRACKS:
            if s_ == site and ((site, label) in tracked or any(t == label for _, t, *_ in timeline_events)):
                layout.append(('track', (site, label), y)); y += 1
        if site in other:
            layout.append(('other', site, y)); y += 1
        y += 0.4
    row_y = {key: yy for kind, key, yy in layout if kind != 'header'}
    fig, ax = plt.subplots(figsize=figsize)
    forecast_year = '2025/26'
    for year in years:
        if year not in list_years and year != forecast_year:
            ax.axvspan(x[year] - 0.5, x[year] + 0.5, facecolor='#e5e5e5', zorder=0, hatch='///',
                       edgecolor='#cccccc', lw=0)
            ax.text(x[year], y - 0.2, 'no item list\nfound', ha='center', va='bottom', fontsize=8.5, color='#525252')
    ax.axvspan(x[forecast_year] - 0.5, x[forecast_year] + 0.5, facecolor='#efedf5', zorder=0)
    ax.text(x[forecast_year], y - 0.2, 'forecast only\n(no buildings\nnamed)', ha='center', va='bottom',
            fontsize=8.5, color='#54278f')
    for kind, key, yy in layout:
        if kind == 'header':
            ax.text(-0.55, yy, key, ha='right', va='center', fontsize=11, fontweight='bold',
                    color=CWP_COLORS.get(key, '#525252'))
            ax.axhline(yy + 0.5, color='#d9d9d9', lw=0.6, zorder=0)
        elif kind == 'other':
            ax.text(-0.55, yy, 'other items (n, £k)', ha='right', va='center', fontsize=9, color='#737373',
                    style='italic')
            for year, (n, total) in other[key].items():
                ax.text(x[year], yy, f'{n} · £{total / 1e3:.0f}k', ha='center', va='center', fontsize=8,
                        color='#737373')
        else:
            ax.text(-0.55, yy, key[1], ha='right', va='center', fontsize=9.5)
            points = []
            for year, entries in sorted(tracked.get(key, {}).items()):
                if year not in x:
                    continue
                for j, (lst, value) in enumerate(entries):
                    marker, face, edge, _ = CWP_LIST_STYLE[lst]
                    dx = (j - (len(entries) - 1) / 2) * 0.22
                    ax.scatter(x[year] + dx, yy, marker=marker, s=90, facecolor=face, edgecolor=edge, lw=1.6, zorder=4)
                    if value:
                        ax.text(x[year] + dx, yy - 0.32, f'{value / 1e3:g}k', ha='center', va='bottom', fontsize=7.5)
                single = entries[0][1] if len(entries) == 1 else None
                points.append((x[year], single, [lst for lst, _ in entries]))
            if len(points) > 1:
                ax.plot([p[0] for p in points], [yy] * len(points), color='#9ecae1', lw=1.5, zorder=2)
                for (x0, v0, _), (x1, v1, _) in zip(points, points[1:]):
                    if v0 and v1 and v0 != v1:
                        change = (v1 - v0) / v0 * 100
                        ax.text((x0 + x1) / 2, yy + 0.08, f'{change:+.0f}%', ha='center', va='bottom', fontsize=7.5,
                                color='#d62728' if change > 0 else '#238b45', fontweight='bold')
    track_rows = {key[1]: yy for key, yy in row_y.items() if isinstance(key, tuple)}
    for year, track, event, value, note in timeline_events:
        marker, color, _ = CWP_EVENT_STYLE[event]
        if track in track_rows:
            yy, xx = track_rows[track], x[year] + (0.2 if event == 'started' else 0.3)
        elif track.startswith('Lido'):
            yy, xx = track_rows.get('Café works', 0), x[year] + 0.3
        elif track.startswith("Men's Pond"):
            yy, xx = layout[[k for _, k, _ in layout].index("Men's Pond")][2], x[year]
        else:
            yy, xx = -0.55, x[year]
        ax.scatter(xx, yy, marker=marker, s=170 if marker == '*' else 90, color=color, zorder=5,
                   edgecolor='white' if marker == '*' else color, lw=0.6)
        short = {'completed': 'done', 'spent': f'£{(value or 0) / 1e3:g}k spent', 'started': 'started',
                 'slipped': 'slipped', 'rephased': 'rephased'}[event]
        if track == 'All sites':
            short = 'Covid: works delayed'
        elif track.startswith('Lido (') or track.startswith("Men's Pond ("):
            short = {'slipped': 'café/Lido works slipped to 2018/19', 'rephased': "Men's Pond works rephased"}[event]
        ax.text(xx, yy + 0.22, short, ha='center', va='top', fontsize=7.5, color=color)
    handles = [plt.Line2D([], [], marker=m, ls='none', markerfacecolor=f, markeredgecolor=e, markeredgewidth=1.6,
                          markersize=9, label=l) for m, f, e, l in CWP_LIST_STYLE.values()]
    handles += [plt.Line2D([], [], marker=m, ls='none', color=c, markersize=12 if m == '*' else 9, label=l)
                for m, c, l in CWP_EVENT_STYLE.values() if l]
    handles += [plt.Line2D([], [], color='#9ecae1', lw=1.5,
                           label='Same item in several lists; % = change in a single item\'s estimate'),
                plt.matplotlib.patches.Patch(facecolor='#d9d9d9', hatch='///', edgecolor='#bdbdbd',
                                             label='No item list found for that year')]
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.45, -0.035), ncol=3, fontsize=9, frameon=False)
    ax.set_xticks(range(len(years)), years)
    ax.xaxis.tick_top()
    ax.set_xlim(-0.6, len(years) - 0.4)
    ax.set_ylim(y + 0.6, -1.0)
    ax.set_yticks([])
    for spine in ('left', 'right', 'bottom'):
        ax.spines[spine].set_visible(False)
    ax.grid(axis='x', color='#f0f0f0', zorder=0)
    ax.set_title('Cyclical Works Programme: swimming buildings and ponds, item by item (£k = list estimate)',
                 fontsize=14, fontweight='bold', pad=34)
    fig.text(0.01, 0.005, FINANCE_NOTE + ' Lists: finance/cwp.csv (bids 2015/16–2017/18, approved lists 2018/19 and '
             '2020/21, 2021/22 deferred/reserve, 2026/27 project list); forecasts and events: finance/cwp-events.csv.\n'
             'Lists are plans for the year shown: the papers rarely say when an item was done. 2014/15 and 2019/20 '
             'lists were not found; 2022/23–2024/25 only have totals. Items are matched across years by name '
             '(CWP_TRACKS in city-chart.py).', fontsize=8, va='bottom')
    fig.tight_layout(rect=(0.12, 0.07, 1, 1))
    return fig


# --- City contribution (--chart contribution) -------------------------------------------------

HH_SCOPE = 'Hampstead Heath charity'
# Spending shown inside each contribution bar: (measure, legend label, hatch). CWP outturns before 2024/25
# are committee-wide (incl. Highgate Wood & Queen's Park), so they are drawn but slightly overstate the Heath.
SPEND_PARTS = (('cwp_expenditure', 'of which Cyclical Works Programme (outturn)', '//'),
               ('capital_additions', 'of which capital additions (fixed assets, accounts)', 'xx'))
UNSPLIT_NOTE: dict[str, str] = {}
FUND_COLORS = {"City's Cash": '#9ecae1', "City's Estate": '#3182bd'}
GRANT_PARTS = (('core_grant_local_risk', '2026/27 Core Grant (Local Risk)', '#006d2c'),
               ('additional_grant_city_surveyor', '2026/27 Additional Grant: City Surveyor works', '#41ab5d'),
               ('additional_grant_recharges', '2026/27 Additional Grant: recharges & support', '#a1d99b'))


def contribution_series(rows):
    """Per-year accounts contribution (with fund), 2026/27 grant parts, and HH-only net expenditure markers."""
    received, grant, markers, spend = {}, {}, {}, {}
    for r in rows:
        if r['measure'] in dict((m, 0) for m, _, _ in SPEND_PARTS):
            spend.setdefault(r['fiscal_year'], {})[r['measure']] = int(r['value_gbp'])
            continue
        if r['scope'] != HH_SCOPE:
            continue
        value = int(r['value_gbp'])
        if r['measure'] == 'contribution_received':
            fund = "City's Estate" if "Estate" in r['fund_source'] else "City's Cash"
            received[r['fiscal_year']] = (value, fund, r['figure'] == 'accounts_draft')
        elif r['measure'] in dict((m, 0) for m, _, _ in GRANT_PARTS) and r['figure'] == 'original_budget':
            grant[r['measure']] = value
        elif r['measure'] == 'total_net_expenditure' and r['figure'] in ('original_budget', 'outturn'):
            markers.setdefault(r['figure'], {})[r['fiscal_year']] = value
    return received, grant, markers, spend


def draw_contribution(rows, figsize) -> plt.Figure:
    received, grant, markers, spend = contribution_series(rows)
    years = sorted(received) + ['2026/27']
    x = {y: i for i, y in enumerate(years)}
    fig, ax = plt.subplots(figsize=figsize)
    for year, (value, fund, draft) in sorted(received.items()):
        total = value / 1e6
        parts = [(spend.get(year, {}).get(m, 0) / 1e6, h) for m, _, h in SPEND_PARTS]
        rest = total - sum(v for v, _ in parts)
        ax.bar(x[year], rest, 0.7, color=FUND_COLORS[fund], edgecolor='#555555', lw=0.6,
               hatch='..' if year in UNSPLIT_NOTE else None)
        bottom = rest
        for v, hatch in parts:
            if v <= 0:
                continue
            ax.bar(x[year], v, 0.7, bottom=bottom, color='white', hatch=hatch, edgecolor=FUND_COLORS[fund], lw=0)
            ax.bar(x[year], v, 0.7, bottom=bottom, fill=False, edgecolor='#555555', lw=0.6)
            if v >= 0.5:
                ax.text(x[year], bottom + v / 2, f'£{v:.2f}m', ha='center', va='center', fontsize=8.5,
                        bbox=dict(fc='white', ec='none', alpha=0.85, pad=1))
            bottom += v
        if rest < total:
            ax.text(x[year], rest / 2, f'£{rest:.2f}m\nother', ha='center', va='center', fontsize=8.5,
                    color='white' if fund == "City's Estate" else 'black')
        label = f'£{total:.2f}m' + (' (draft)' if draft else '')
        ax.text(x[year], total + 0.12, label, ha='center', va='bottom', fontsize=10, fontweight='bold')
        if year in UNSPLIT_NOTE:
            ax.text(x[year], total / 2, UNSPLIT_NOTE[year], ha='center', va='center', fontsize=8.5,
                    bbox=dict(fc='white', ec='none', alpha=0.85))
    bottom = 0.0
    for measure, label, color in GRANT_PARTS:
        value = grant.get(measure, 0) / 1e6
        ax.bar(x['2026/27'], value, 0.7, bottom=bottom, color=color, edgecolor='#555555', lw=0.6, label=label)
        ax.text(x['2026/27'], bottom + value / 2, f'£{value:.2f}m', ha='center', va='center', fontsize=8.5,
                color='white' if color == '#006d2c' else 'black')
        bottom += value
    ax.text(x['2026/27'], bottom + 0.12, f'£{bottom:.2f}m grant\n(budget)', ha='center', va='bottom',
            fontsize=10, fontweight='bold')
    for figure, marker, label in (('original_budget', 'v', 'Original budget, Total Net Expenditure (HH only)'),
                                  ('outturn', 'o', 'Outturn, Total Net Expenditure (HH only)')):
        pts = sorted((x[y] + 0.43, v / 1e6) for y, v in markers.get(figure, {}).items() if y in x)
        if pts:
            ax.plot(*zip(*pts), marker, color='#d62728', ms=8, ls='none', label=label, zorder=5, clip_on=False)
    for fund, color in FUND_COLORS.items():
        ax.bar(0, 0, color=color, edgecolor='#555555', label=f'Received from {fund} (annual accounts)')
    for _, label, hatch in SPEND_PARTS:
        ax.bar(0, 0, color='white', hatch=hatch, edgecolor='#555555', label=label)
    top = max(v for v, _, _ in received.values()) / 1e6
    rename = x['2023/24'] - 0.5
    ax.axvline(rename, color='#555555', ls='--', lw=1)
    ax.annotate("City's Cash renamed\nCity's Estate\n(first used in 2023/24 accounts)", (rename, top * 1.02),
                xytext=(-12, 0), textcoords='offset points', ha='right', va='top', fontsize=9.5)
    gfm = x['2026/27'] - 0.5
    ax.axvline(gfm, color='#d62728', ls='--', lw=1)
    ax.annotate('Deficit funding ends;\nGrant Funding Model\nfrom April 2026', (gfm, top * 1.02),
                xytext=(-12, 0), textcoords='offset points', ha='right', va='top', fontsize=9.5,
                color='#d62728')
    ax.set_xticks(range(len(years)), years)
    ax.set_xlim(-0.6, len(years) - 0.4)
    ax.set_ylim(0, top * 1.42)
    ax.set_ylabel('£ million')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'£{v:g}m'))
    ax.grid(axis='y', alpha=0.3)
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_title(f"City of London funding of the Hampstead Heath charity, {years[0]}–{years[-1]}", fontsize=15,
                 fontweight='bold')
    handles, labels = ax.get_legend_handles_labels()
    order = [labels.index(lab) for lab in labels if lab.startswith('Received') or lab.startswith('of which')]
    order += [i for i in range(len(labels)) if i not in order]
    ax.legend([handles[i] for i in order], [labels[i] for i in order], loc='upper center', fontsize=9.5,
              frameon=False, ncol=3)
    fig.text(0.01, 0.01, FINANCE_NOTE + ' Bars: "received from the City of London Corporation\'s City\'s Cash/'
             'Estate as a contribution towards the running costs of the charity"\n(2017/18–2019/20: "grants from '
             'City of London Corporation"). Until 2025/26 the City met the deficit; 2026/27 is the fixed grant '
             'from City\'s Estate (budget).\nHatched: CWP outturn from the revenue outturn reports (to 2023/24 '
             'committee-wide, incl. Highgate Wood & Queen\'s Park) and capital additions from the accounts\' fixed '
             'asset note (2013/14–2016/17: Ponds Project dam works); "other" is the remainder. Data: '
             'finance/city-contribution.csv.',
             fontsize=8, va='bottom')
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    return fig


# --- Ponds Project / dams (--chart dams) --------------------------------------------------------

def dams_series(rows):
    """Budget/estimate history, spend-to-date points, and per-year capital additions and City contribution."""
    budgets, estimates, spent, additions, contribution, wip_opening = [], [], [], {}, {}, 0
    for r in rows:
        value, m = int(r['value_gbp']), r['measure']
        if m == 'approved_budget':
            budgets.append((r['as_at'], value))
        elif m == 'estimated_cost':
            estimates.append((r['as_at'], value))
        elif m in ('spent_to_date', 'fees_spent_to_date'):
            spent.append((r['as_at'], value, m))
        elif m.startswith('capital_additions'):
            additions[r['fiscal_year']] = additions.get(r['fiscal_year'], 0) + value
        elif m == 'capital_wip_opening':
            wip_opening = value
        elif m == 'city_contribution':
            contribution[r['fiscal_year']] = value
    return sorted(budgets), sorted(estimates), sorted(spent), additions, contribution, wip_opening


def _month(as_at: str) -> float:
    year, month = as_at.split('-')
    return int(year) + (int(month) - 0.5) / 12


def draw_dams(rows, figsize) -> plt.Figure:
    budgets, estimates, spent, additions, contribution, wip_opening = dams_series(rows)
    fig, (top, bottom) = plt.subplots(2, 1, figsize=figsize, gridspec_kw={'height_ratios': (1.1, 1)})

    # Top: budget and estimate history against cumulative capitalised spend (at 31 March each year).
    end = 2018.0
    first = _month(budgets[0][0])
    top.axhspan(0, 0, alpha=0)
    top.fill_between([first, end], 15.2 * 0.8, 15.2 * 1.2, color='#fdd0a2', alpha=0.5,
                     label='2011 envelope £15.2m ±20% (2010 prices)')
    xs = [_month(a) for a, _ in budgets] + [end]
    ys = [v / 1e6 for _, v in budgets]
    top.step(xs, ys + [ys[-1]], where='post', color='#d94801', lw=2.5, label='Approved budget')
    for a, v in budgets:
        offset = (6, -16) if a == '2015-01' else (4, 5)
        top.annotate(f'£{v / 1e6:.2f}m', (_month(a), v / 1e6), xytext=offset, textcoords='offset points',
                     fontsize=9.5, color='#d94801', fontweight='bold')
    for a, v in estimates:
        top.plot(_month(a), v / 1e6, 'D', color='#7f2704', ms=8, zorder=5)
        offset, ha = ((-10, -4), 'right') if v > 20e6 else ((8, -26), 'left')
        top.annotate(f'estimate £{v / 1e6:.2f}m ({a})', (_month(a), v / 1e6), xytext=offset, ha=ha,
                     textcoords='offset points', fontsize=9, color='#7f2704')
    top.plot([], [], 'D', color='#7f2704', label='Estimated total cost (issue report / Gateway 5)')
    cum, pts = wip_opening, [(2013 + 3 / 12, wip_opening / 1e6)]
    for fy in sorted(additions):
        cum += additions[fy]
        pts.append((int(fy[:4]) + 1 + 3 / 12, cum / 1e6))
    top.plot(*zip(*pts), '-o', color='#2171b5', lw=2.5, ms=7, label='Cumulative capitalised spend (accounts, 31 Mar)')
    top.annotate(f'£{cum / 1e6:.2f}m capitalised\nby March 2017', pts[-1], xytext=(10, -8), textcoords='offset points',
                 fontsize=9.5, color='#2171b5', fontweight='bold')
    for a, v, m in spent:
        top.plot(_month(a), v / 1e6, 's', color='#6baed6', ms=8, zorder=5)
        top.annotate(f'£{v / 1e6:.2f}m {"fees " if m.startswith("fees") else ""}spent to date ({a})',
                     (_month(a), v / 1e6), xytext=(-10, 8), ha='right', textcoords='offset points', fontsize=9,
                     color='#2171b5')
    top.plot([], [], 's', color='#6baed6', label='Spent to date (project reports)')
    for x, text in ((2015 + 3.5 / 12, 'Works start on site\n13 Apr 2015'), (2016 + 9.5 / 12, 'Completed\n12 Oct 2016')):
        top.axvline(x, color='#555555', ls=':', lw=1.2)
        top.text(x - 0.02, 6, text, rotation=90, ha='right', va='bottom', fontsize=9, color='#555555')
    top.set_xlim(first - 0.2, end)
    top.set_ylim(0, 25)
    top.set_ylabel('£ million')
    top.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'£{v:g}m'))
    top.grid(alpha=0.3)
    top.spines[['top', 'right']].set_visible(False)
    top.legend(loc='upper left', fontsize=9, frameon=False)
    top.set_title('Budget and cost estimates vs capitalised spend', fontsize=12, loc='left')

    # Bottom: City contribution per year with the capital (dam works) part hatched.
    years = sorted(contribution)
    for i, fy in enumerate(years):
        total = contribution[fy] / 1e6
        cap = additions.get(fy, 0) / 1e6
        bottom.bar(i, total - cap, 0.65, color='#9ecae1', edgecolor='#555555', lw=0.6)
        if cap:
            bottom.bar(i, cap, 0.65, bottom=total - cap, color='white', hatch='xx', edgecolor='#2171b5', lw=0)
            if cap < 1.5:
                bottom.annotate(f'£{cap:.2f}m dams', (i + 0.33, total - cap / 2), xytext=(6, 0),
                                textcoords='offset points', va='center', fontsize=9)
            bottom.bar(i, cap, 0.65, bottom=total - cap, fill=False, edgecolor='#555555', lw=0.6)
            if cap >= 1.5:
                bottom.text(i, total - cap / 2, f'£{cap:.2f}m\ndams', ha='center', va='center', fontsize=9,
                            bbox=dict(fc='white', ec='none', alpha=0.85, pad=1))
            bottom.text(i, (total - cap) / 2, f'£{total - cap:.2f}m\nother', ha='center', va='center', fontsize=9)
        bottom.text(i, total + 0.2, f'£{total:.2f}m', ha='center', va='bottom', fontsize=10, fontweight='bold')
    bottom.bar(0, 0, color='#9ecae1', edgecolor='#555555', label="City's Cash contribution (annual accounts)")
    bottom.bar(0, 0, color='white', hatch='xx', edgecolor='#2171b5',
               label='of which Ponds Project capital additions (fixed assets note)')
    bottom.set_xticks(range(len(years)), years)
    bottom.set_ylim(0, max(contribution.values()) / 1e6 * 1.2)
    bottom.set_ylabel('£ million')
    bottom.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'£{v:g}m'))
    bottom.grid(axis='y', alpha=0.3)
    bottom.spines[['top', 'right']].set_visible(False)
    bottom.legend(loc='upper left', fontsize=9, frameon=False)
    bottom.set_title('City contribution to Hampstead Heath, with the dam works capitalised each year',
                     fontsize=12, loc='left')

    fig.suptitle('Hampstead Heath Ponds Project: dam safety works under the Reservoirs Act 1975 / '
                 'Flood and Water Management Act 2010', fontsize=14, fontweight='bold')
    fig.text(0.01, 0.01, FINANCE_NOTE + ' Data: finance/dams-project.csv. Capitalised spend includes £0.54m '
             'work in progress at 1 Apr 2013 (assumed Ponds Project) and the 2016/17 buildings addition (Ladies\' Pond '
             'changing facility).\nThe final cost was reported in a non-public Gateway 7 report (Sept 2018), so the '
             'published figures stop at March 2017; staff and other revenue costs are not capitalised.',
             fontsize=8, va='bottom')
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    return fig


# --- Endowment history (--chart endowment) ----------------------------------------------------

ENDOWMENT_FUNDS = (('permanent', 'Permanent endowment (1989 £15m Trust Fund)', '#2171b5'),
                   ('expendable', 'Expendable endowment (Barratt bequest)', '#9ecae1'),
                   ('investment_income_fund', 'Unspent investment income (shown in endowment from 2025/26)', '#c6dbef'))
MOVEMENTS = ('opening', 'income', 'expenditure', 'transfers', 'gains_losses', 'closing')
INFLATION_DIR = REPO_ROOT / 'inflation'
# (file, label, ONS series ID, colour) for the inflation lines on the endowment chart.
ENDOWMENT_INFLATION = (('rpi', 'RPI', 'CHAW', '#ff7f0e'), ('cpih', 'CPIH', 'L522', '#2ca02c'))


def load_march_index(name: str) -> dict[int, float]:
    """March values of an ONS MM23 monthly index CSV in inflation/, keyed by year."""
    with open(INFLATION_DIR / f'{name}.csv', newline='') as fh:
        return {int(period[:4]): float(value) for period, value, *_ in csv.reader(fh)
                if re.fullmatch(r'\d{4} MAR', period)}


def endowment_series(rows):
    """Movement tables by (year, fund), stated totals, and per-year flows."""
    table, totals, flows = {}, {}, {}
    for r in rows:
        fy, m, fund, v = r['fiscal_year'], r['measure'], r['fund'], int(r['value_gbp'])
        if r['figure'] == 'comparative_table':
            table.setdefault((fy, fund, 'comparative'), {})[m] = v
        elif r['figure'] == 'movement_table' and m in MOVEMENTS and fund != 'total':
            table.setdefault((fy, fund), {})[m] = v
        elif m == 'closing':
            totals.setdefault(fy, []).append((v, r['figure'], fund, r['note']))
        else:
            flows.setdefault(fy, {})[m] = v
    return table, totals, flows


def endowment_checks(table, totals):
    """Return (year, message) anomalies: tables that don't add up, broken continuity, conflicting totals."""
    issues = []
    for key, t in sorted(table.items()):
        calc = sum(t.get(m, 0) for m in MOVEMENTS[:-1])
        if abs(calc - t['closing']) > 2:
            where = ' (comparative table in the next year\'s accounts)' if len(key) == 3 else ''
            issues.append((key[0], f'{key[1]}{where}: movements sum to {calc:,} not {t["closing"]:,}'))
    table = {k: v for k, v in table.items() if len(k) == 2}
    years = sorted({fy for fy, _ in table})
    for prev, cur in zip(years, years[1:]):
        for fund in ('permanent', 'expendable'):
            a, b = table.get((prev, fund)), table.get((cur, fund))
            if a and b and a['closing'] != b['opening']:
                issues.append((cur, f'{fund} opening {b["opening"]:,} ≠ {prev} closing {a["closing"]:,} '
                                    f'({b["opening"] - a["closing"]:+,})'))
            if a is None and b and fund == 'expendable':
                issues.append((cur, f'expendable endowment first shown separately ({b["opening"]:,}); '
                                    f'{prev} total restated'))
    for fy, vals in sorted(totals.items()):
        table_total = sum(t['closing'] for (y, f), t in table.items() if y == fy and f in ('permanent', 'expendable'))
        for v, figure, fund, _ in vals:
            if fund == 'total' and abs(v - table_total) > 2 and figure != 'movement_table':
                issues.append((fy, f'{figure} total {v:,} vs table {table_total:,} ({v - table_total:+,})'))
    return issues


def draw_endowment(rows, figsize) -> plt.Figure:
    table, totals, flows = endowment_series(rows)
    issues = endowment_checks(table, totals)
    table = {k: v for k, v in table.items() if len(k) == 2}
    years = sorted({fy for fy, _ in table})
    x = {y: i for i, y in enumerate(years)}
    fig, (lvl, gl, fl) = plt.subplots(3, 1, figsize=figsize, sharex=True, gridspec_kw={'height_ratios': (1.4, 0.6, 1)})

    bottom = [0.0] * len(years)
    for fund, label, color in ENDOWMENT_FUNDS:
        vals = [table.get((y, fund), {}).get('closing', 0) / 1e6 for y in years]
        if any(vals):
            lvl.bar(range(len(years)), vals, 0.7, bottom=bottom, color=color, edgecolor='#555555', lw=0.5, label=label)
            bottom = [b + v for b, v in zip(bottom, vals)]
    for i, total in enumerate(bottom):
        lvl.text(i, total + 0.4, f'£{total:.1f}m', ha='center', va='bottom', fontsize=9.5, fontweight='bold')
    for fy, vals in totals.items():
        for v, figure, fund, note in vals:
            if fy in x and figure != 'movement_table' and fund == 'total' and abs(v / 1e6 - bottom[x[fy]]) > 0.01:
                lvl.plot(x[fy] + 0.25, v / 1e6, 'X', color='#d62728', ms=10, zorder=5)
                lvl.annotate(f'{figure.replace("_", " ")}:\n£{v / 1e6:.2f}m', (x[fy] + 0.25, v / 1e6),
                             xytext=(8, -34 if fy != years[-1] else -70), textcoords='offset points',
                             fontsize=8.5, color='#d62728', bbox=dict(fc='white', ec='none', alpha=0.85, pad=1),
                             arrowprops=dict(arrowstyle='-', color='#d62728', lw=0.6))
    lvl.plot([], [], 'X', color='#d62728', ms=9, ls='none', label='Different total stated elsewhere in the same accounts')
    for fy in years:
        for fund in ('permanent',):
            t = table.get((fy, fund))
            prev = years[x[fy] - 1] if x[fy] else None
            p = table.get((prev, fund)) if prev else None
            if t and p and t['opening'] != p['closing']:
                lvl.annotate(f'opening restated\n{t["opening"] - p["closing"]:+,}', (x[fy] - 0.5, t['opening'] / 1e6),
                             xytext=(-30, 34 if x[fy] < len(years) - 1 else 64), textcoords='offset points',
                             ha='center', fontsize=8.5, color='#d62728',
                             arrowprops=dict(arrowstyle='->', color='#d62728', lw=0.8))
    base_year, base_value = years[0], bottom[0]
    base_march = int(base_year[:4]) + 1
    for name, label, cdid, color in ENDOWMENT_INFLATION:
        index = load_march_index(name)
        pts = [(x[y], base_value * index[int(y[:4]) + 1] / index[base_march]) for y in years
               if int(y[:4]) + 1 in index]
        lvl.plot(*zip(*pts), '--', color=color, lw=2, zorder=4, alpha=0.5,
                 label=f'{label}-adjusted: £{base_value:.2f}m at Mar {base_march} × {label} (ONS {cdid}) '
                       f'Mar of each year / Mar {base_march}')
        lvl.annotate(f'{label}\n£{pts[-1][1]:.1f}m', pts[-1], xytext=(44, 0), textcoords='offset points',
                     fontsize=9, color=color, fontweight='bold', ha='left', va='center', alpha=0.5)
    lvl.axhline(15, color='#555555', ls=':', lw=1)
    lvl.text(len(years) - 0.6, 15.3, 'Original 1989 endowment £15m', fontsize=8.5, color='#555555', ha='right',
             bbox=dict(fc='white', ec='none', alpha=0.85, pad=1))
    lvl.set_ylim(0, max(bottom) * 1.25)
    lvl.set_xlim(-0.6, len(years) - 0.1)
    lvl.set_ylabel('£ million at 31 March')
    lvl.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'£{v:g}m'))
    lvl.legend(loc='upper left', fontsize=9, frameon=False)
    lvl.set_title('Endowment value at year end (fund movement tables in each year\'s accounts)', fontsize=12, loc='left')

    gains = [sum(table.get((y, f), {}).get('gains_losses', 0) for f, _, _ in ENDOWMENT_FUNDS) / 1e6 for y in years]
    gl.bar(range(len(years)), gains, 0.7, color=['#41ab5d' if g >= 0 else '#d62728' for g in gains])
    for i, g in enumerate(gains):
        gl.text(i, g + (0.25 if g >= 0 else -0.25), f'{g:+.2f}m', ha='center', va='bottom' if g >= 0 else 'top',
                fontsize=8.5)
    gl.axhline(0, color='#555555', lw=0.8)
    gl.set_ylim(min(gains) * 1.45, max(gains) * 1.45)
    gl.set_ylabel('£ million')
    gl.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'£{v:g}m'))
    gl.set_title('Investment gains and losses (revaluation)', fontsize=12, loc='left')

    parts = (('contribution_paid', 'Paid to Heath running costs', '#08519c', None),
             ('fees', 'Investment management fees', '#fd8d3c', None),
             ('other', 'Other outgoings from capital', '#d62728', '//'))
    stacks = {k: [] for k, *_ in parts}
    for y in years:
        f = flows.get(y, {})
        perm = table.get((y, 'permanent'), {})
        contribution = f.get('contribution_paid', 0)
        if y >= '2022/23':
            fees = -perm.get('expenditure', 0)
        elif contribution and perm.get('expenditure'):
            fees = -perm['expenditure'] - contribution
        else:
            fees = f.get('management_fees', 0)
        other = (-perm.get('transfers', 0)) + (336847 if y == '2014/15' else 0)
        if y == '2025/26':
            fees = -perm.get('expenditure', 0)
        for k, v in (('contribution_paid', contribution), ('fees', fees), ('other', other)):
            stacks[k].append(v / 1e6)
    base = [0.0] * len(years)
    for k, label, color, hatch in parts:
        fl.bar(range(len(years)), stacks[k], 0.7, bottom=base, color=color, hatch=hatch, edgecolor='#555555', lw=0.5,
               label=label)
        base = [b + v for b, v in zip(base, stacks[k])]
    for i, y in enumerate(years):
        if stacks['other'][i]:
            fl.text(i, base[i] + 0.03, '£0.34m drawn\nfrom capital' if y == '2014/15' else '£0.17m surplus\nincome to Heath',
                    ha='center', va='bottom', fontsize=8, color='#d62728')
        if not stacks['contribution_paid'][i]:
            fl.text(i, max(base[i], 0.55) + (0.12 if stacks['other'][i] else 0.03) + (0.12 if base[i] < 0.55 else 0),
                    'payment to Heath\nnot stated', ha='center', va='bottom', fontsize=8, color='#555555')
        elif not stacks['fees'][i]:
            fl.text(i, base[i] - 0.04, 'fees not\nshown', ha='center', va='top', fontsize=8, color='white')
    inc = [(x[y], flows[y]['investment_income'] / 1e6) for y in years if 'investment_income' in flows.get(y, {})]
    fl.plot(*zip(*inc), 'o-', color='#41ab5d', lw=2, ms=7, label='Investment income received', zorder=5)
    caps = [(x[y], flows[y]['contribution_cap'] / 1e6) for y in years if 'contribution_cap' in flows.get(y, {})]
    fl.plot(*zip(*caps), '_', color='black', ms=28, mew=2.5, ls='none', label='Transfer Order maximum contribution')
    fl.set_ylim(0, max(v for _, v in inc) * 1.3)
    fl.set_ylabel('£ million')
    fl.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'£{v:g}m'))
    fl.legend(loc='upper left', fontsize=9, frameon=False, ncol=2)
    fl.set_title('Income in and money out', fontsize=12, loc='left')
    fl.set_xticks(range(len(years)), years)
    for ax in (lvl, gl, fl):
        ax.grid(axis='y', alpha=0.3)
        ax.spines[['top', 'right']].set_visible(False)

    fig.suptitle('Hampstead Heath Trust Fund endowment, 2013/14–2025/26', fontsize=15, fontweight='bold')
    checks = ('Consistency checks (finance/endowment-history.csv): each year\'s own movement table adds up, and fees = '
              'table expenditure − payment to Heath. Anomalies found:\n') + \
        '\n'.join(f'  {fy}: {msg}' for fy, msg in issues)
    fig.text(0.01, 0.01, checks + '\n' + FINANCE_NOTE + ' 2021/22–2023/24 tables read by OCR of rendered pages.',
             fontsize=8, va='bottom', family='DejaVu Sans')
    fig.tight_layout(rect=(0, 0.04 + 0.013 * len(issues), 1, 0.97))
    return fig


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--chart', choices=('sankey', *CHART_OUTPUTS), default='sankey',
                        help='sankey (default), income, costs, per-swim, capital or maintenance; see description')
    parser.add_argument('--depth', type=int, default=3,
                        help='Sankey: levels of breakdown on each side of the centre (default: 3)')
    parser.add_argument('--min-share', type=float, default=0.025,
                        help='Sankey: merge sibling items below this share of the total into "Other" (default: 0.025)')
    parser.add_argument('--no-swimming-estimate', dest='swimming_estimate', action='store_false',
                        help='Sankey: do not split Employees into swimming (HMPA estimate) and other staff')
    parser.add_argument('--cwp-year', default='2026/27',
                        help='CWP: list year in finance/cwp.csv (2026/27 or 2020/21; default 2026/27)')
    parser.add_argument('--data', type=Path, default=DEFAULT_INCOME_DATA,
                        help='Income: CSV of income figures (default: finance/swimming-income.csv)')
    parser.add_argument('--facilities', nargs='+', choices=FACILITIES, default=list(FACILITIES),
                        help='Income: panels to draw (default: lido ponds combined)')
    parser.add_argument('--no-ytd', dest='ytd', action='store_false',
                        help='Income: hide part-year actual-to-date points (still used to flag contradictions)')
    parser.add_argument('--figsize', type=parse_figsize, metavar='WIDTH,HEIGHT',
                        help='Figure size in inches (default depends on --chart)')
    parser.add_argument('--output', type=Path, help='Output PNG (default depends on --chart)')
    parser.add_argument('--show', action='store_true', help='Open an interactive window')
    args = parser.parse_args()
    figsize = args.figsize or DEFAULT_FIGSIZES[args.chart]

    if args.chart != 'sankey':
        output = args.output or REPO_ROOT / 'charts' / CHART_OUTPUTS[args.chart]
    if args.chart == 'income':
        fig = draw_income_forecasts(with_combined(load_income(args.data)), args.facilities, args.ytd, figsize)
    elif args.chart == 'costs':
        fig = draw_costs(read_rows(FINANCE_DIR / 'swimming-costs.csv'), read_rows(args.data), figsize)
    elif args.chart == 'per-swim':
        fig = draw_per_swim(read_rows(FINANCE_DIR / 'swimming-costs.csv'), read_rows(args.data),
                            read_rows(FINANCE_DIR / 'swim-counts.csv'), figsize)
    elif args.chart == 'capital':
        fig = draw_capital(read_rows(FINANCE_DIR / 'swimming-capital.csv'), figsize)
    elif args.chart == 'staff':
        fig = draw_staff(read_rows(FINANCE_DIR / 'heath-costs.csv'), read_rows(FINANCE_DIR / 'swimming-costs.csv'),
                         figsize)
    elif args.chart == 'cwp':
        fig = draw_cwp(read_rows(FINANCE_DIR / 'cwp.csv'), args.cwp_year, figsize)
    elif args.chart == 'endowment':
        fig = draw_endowment(read_rows(FINANCE_DIR / 'endowment-history.csv'), figsize)
    elif args.chart == 'dams':
        fig = draw_dams(read_rows(FINANCE_DIR / 'dams-project.csv'), figsize)
    elif args.chart == 'cwp-timeline':
        fig = draw_cwp_timeline(read_rows(FINANCE_DIR / 'cwp.csv'), read_rows(FINANCE_DIR / 'cwp-events.csv'), figsize)
    elif args.chart == 'contribution':
        fig = draw_contribution(read_rows(FINANCE_DIR / 'city-contribution.csv'), figsize)
    elif args.chart == 'maintenance':
        fig = draw_maintenance(read_rows(FINANCE_DIR / 'swimming-maintenance.csv'), figsize)
    else:
        output = args.output or DEFAULT_OUTPUT
        income, expenditure = income_tree(), expenditure_tree()
        errors = validate(income) + validate(expenditure)
        if errors:
            raise SystemExit('Budget hierarchy does not match published subtotals:\n' + '\n'.join(errors))
        total = income.value
        swimming_staff = swimming_staff_estimate() if args.swimming_estimate else None
        if swimming_staff:
            split_employees(expenditure, round(swimming_staff['high']))
        fig = draw_sankey(
            simplify(income, args.depth, total, args.min_share),
            simplify(expenditure, args.depth, total, args.min_share),
            figsize,
            f'Hampstead Heath budget 2025/26 (projected outturn) — {format_gbp(total)}',
            swimming_staff=swimming_staff,
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150, bbox_inches=None if args.chart == 'sankey' else 'tight')
    print(f'Saved chart to {output}')
    if args.show:
        plt.show()


if __name__ == '__main__':
    main()
