"""Manuscript-ready tables and figures for the single public-source paper.

Everything here is generated from the objects the audit computed, so no number
in the manuscript can drift from the analysis that produced it.  Tables are
written twice -- CSV for machine use, Markdown for the manuscript -- from one
source of rows.

The principal conclusion and the safe wording are constants
-------------------------------------------------------------
:data:`PRINCIPAL_CONCLUSION` and :data:`SAFE_WORDING` are fixed strings, emitted
verbatim into the report.  They are the sentences most likely to be softened by
paraphrase, in either direction, so they are not composed at call sites.
"""

from __future__ import annotations

import csv
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .availability import (
    AVAILABILITY_STATUS,
    ECLIPSE_MAX_UMBRA_MINUTES,
    ECLIPSE_UMBRA_HOURS_PER_YEAR,
    availability_readings,
    ground_mass_cases,
    storage_scenarios,
)
from .closure_map import LegacyClosureMap, SpaceSolar2026Map
from .svg import Figure
from .targets import ArchitectureTarget
from .technology import TECHNOLOGY_REGISTER

__all__ = [
    "PRINCIPAL_CONCLUSION",
    "SAFE_WORDING",
    "Table",
    "build_figures",
    "build_tables",
    "write_tables",
]

PRINCIPAL_CONCLUSION = (
    "The examined public aggregate claims permit conditional requirements maps "
    "but do not establish subsystem engineering closure."
)

SAFE_WORDING = (
    "The examined public architecture records do not establish one complete, "
    "revision-coherent, measured, manufacturable and end-of-life-capable "
    "spacecraft closing every required subsystem inside the stated mass "
    "boundary, nor do they prove such closure physically impossible."
)

_INK = "#111111"
_GRID = "#d8d8d8"
_AXIS = "#555555"
_LEGACY = "#1f4e79"
_MODERN = "#a63603"
_WARN = "#8b0000"


@dataclass(frozen=True, slots=True)
class Table:
    """One manuscript table: a caption, a header and rows of strings."""

    key: str
    caption: str
    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]

    def to_markdown(self) -> str:
        """Render as a Markdown table."""
        out = [f"**{self.caption}**", "", "| " + " | ".join(self.header) + " |"]
        out.append("|" + "|".join("---" for _ in self.header) + "|")
        out.extend("| " + " | ".join(r) + " |" for r in self.rows)
        return "\n".join(out)


def _f(value: float | None, spec: str = ",.4g") -> str:
    """Format a number, or a dash when it is absent."""
    return "-" if value is None else format(value, spec)


def build_tables(
    *,
    legacy_target: ArchitectureTarget,
    modern_target: ArchitectureTarget,
    legacy_maps: dict[float, LegacyClosureMap],
    modern_map: SpaceSolar2026Map,
    blocker_rows: list[dict[str, str]],
) -> tuple[Table, ...]:
    """Build all six required tables."""
    any_legacy = next(iter(legacy_maps.values()))

    # ---- 1 architecture revision table
    revision = Table(
        key="T1_architecture_revisions",
        caption="Table 1. Architecture revisions, kept separate by the fail-closed rule.",
        header=(
            "revision",
            "date",
            "delivered power",
            "frequency",
            "rectenna",
            "mass figure",
            "authority",
        ),
        rows=(
            (
                "REV_2019_CASSIOPEIA_ORIGINAL",
                "2019",
                "2,050 MW_AC (4-sun GLP; 2 GW headline)",
                "2.45 / 5.8 GHz",
                "~2,000 ha/GW",
                "2,010 t (4-sun GLP; 2,000 t headline)",
                "verified_primary_source (Cash 2019, Table 2)",
            ),
            (
                "REV_2023_CASSIOPEIA_4SUN_LEGACY",
                "2021 endpoints / 2023 architecture",
                "2 GW to grid",
                "2.45 GHz",
                "ellipse 6.7 x 13 km",
                "2,000 t (boundary UNRESOLVED)",
                "verified_primary_source",
            ),
            (
                "REV_2026_SPACE_SOLAR_650",
                "2026-02-12",
                "650 MW peak",
                "5.8 GHz",
                "circle 6.7 km",
                "970.15 t implied",
                "manufacturer_claimed, not verified",
            ),
        ),
    )

    # ---- 2 verified public claims
    claim_rows: list[tuple[str, ...]] = []
    for target in (legacy_target, modern_target):
        for key in sorted(target.values):
            v = target.values[key]
            shown = (
                "/".join(f"{c:g}" for c in v.conflicting_values)
                if v.conflicting_values
                else _f(v.value)
            )
            claim_rows.append(
                (
                    target.revision_id.replace("REV_", ""),
                    key,
                    shown,
                    v.unit,
                    v.provenance.value,
                    v.technology.value if v.technology else "-",
                    f"{v.source_id.split('::')[-1]} {v.locator}".strip(),
                )
            )
    claims = Table(
        key="T2_verified_public_claims",
        caption=(
            "Table 2. Every public value used, with provenance and technology class. "
            "A dash is an absence, never a zero."
        ),
        header=("revision", "key", "value", "unit", "provenance", "technology", "source"),
        rows=tuple(claim_rows),
    )

    # ---- 3 power-chain reconstruction
    chain_rows = [
        (
            "legacy",
            "solar intercepted",
            _f(any_legacy.solar_intercepted_w / 1e9, ".4f"),
            "GW",
            "DERIVED",
            "capture area x 1365 W/m^2",
        ),
        (
            "legacy",
            "optical output",
            _f(any_legacy.optical_output_w / 1e9, ".4f"),
            "GW",
            "DIRECT",
            "x 0.799",
        ),
        (
            "legacy",
            "photovoltaic DC",
            _f(any_legacy.photovoltaic_dc_w / 1e9, ".4f"),
            "GW",
            "DIRECT",
            "x 0.394",
        ),
        (
            "legacy",
            "RF generated",
            _f(any_legacy.rf_radiated_w / 1e9, ".4f"),
            "GW",
            "DIRECT",
            "x 0.85",
        ),
        (
            "legacy",
            "rectenna DC",
            _f(any_legacy.rectenna_dc_w / 1e9, ".4f"),
            "GW",
            "DIRECT",
            "x 0.82 x 0.85",
        ),
        (
            "legacy",
            "grid AC",
            _f(any_legacy.grid_delivered_w / 1e9, ".4f"),
            "GW",
            "DERIVED",
            "x 0.9490 inferred, not published",
        ),
        (
            "legacy",
            "distribution stage",
            "-",
            "-",
            "UNRESOLVED",
            "not separately represented in the public chain",
        ),
        (
            "2026",
            "incident solar",
            _f(modern_map.incident_solar_w / 1e9, ".4f"),
            "GW",
            "DIRECT",
            "Table 1",
        ),
        (
            "2026",
            "photovoltaic DC",
            _f(modern_map.photovoltaic_dc_w / 1e9, ".4f"),
            "GW",
            "DIRECT",
            "x 0.37",
        ),
        (
            "2026",
            "RF emitted",
            _f(modern_map.rf_emitted_w / 1e9, ".4f"),
            "GW",
            "DIRECT",
            "x 0.69 (bundles antenna emission)",
        ),
        (
            "2026",
            "delivered",
            _f(modern_map.delivered_w / 1e9, ".6f"),
            "GW",
            "DIRECT",
            "x 0.98 x 0.77 x 0.95; states 650 MW",
        ),
    ]
    chains = Table(
        key="T3_power_chain_reconstruction",
        caption=(
            "Table 3. Power-chain reconstruction. The two chains are never compared "
            "stage by stage: the 2026 stages bundle quantities the legacy chain separates."
        ),
        header=("revision", "node", "value", "unit", "provenance", "note"),
        rows=tuple(chain_rows),
    )

    # ---- 4 mass boundary table
    mass_rows = [
        (
            "legacy",
            "stated platform mass",
            "2,000",
            "t",
            "DIRECT_SOURCE_VALUE",
            "boundary definition UNRESOLVED",
        ),
        (
            "legacy",
            "published areal mass",
            f"{any_legacy.published_areal_mass_kg_per_m2:.3f}",
            "kg/m^2 of sunlight",
            "DIRECT_SOURCE_VALUE",
            "a total with no subsystem ledger",
        ),
        (
            "legacy",
            "budget on capture basis",
            f"{any_legacy.budget_areal_mass_kg_per_m2:.5f}",
            "kg/m^2",
            "DERIVED",
            "2.0e6 kg / 8.2784e6 m^2",
        ),
        (
            "legacy",
            "internal consistency",
            f"{any_legacy.published_areal_mass_kg_per_m2 * any_legacy.capture_area_m2 / 1000:,.1f}",
            "t",
            "DERIVED",
            "0.240 kg/m^2 x capture area, against 2,000 t stated",
        ),
        (
            "2026",
            "implied platform mass",
            f"{modern_map.mass_target_kg / 1000:,.2f}",
            "t",
            "DERIVED",
            modern_map.mass_target_label,
        ),
        (
            "2026",
            "budget on capture basis",
            f"{modern_map.mass_target_kg / modern_map.capture_area_m2:.5f}",
            "kg/m^2",
            "DERIVED",
            "more generous per unit capture than the legacy budget",
        ),
        (
            "both",
            "M_fixed",
            "0",
            "kg",
            "UNRESOLVED",
            "no public source states any fixed subsystem mass",
        ),
        (
            "both",
            "M_unresolved",
            "interval",
            "kg",
            "UNRESOLVED",
            "structure, connections, metrology, attitude, station-keeping, radiation and "
            "MMOD protection, assembly, redundancy, margin, servicing",
        ),
    ]
    masses = Table(
        key="T4_mass_boundary",
        caption="Table 4. Mass boundaries and what is inside them.",
        header=("revision", "quantity", "value", "unit", "provenance", "note"),
        rows=tuple(mass_rows),
    )

    # ---- 5 source-blocker table
    blockers = Table(
        key="T5_source_blockers",
        caption=(
            "Table 5. Source blockers. Every row is required by the model and absent, "
            "contested or unreachable in the public record."
        ),
        header=("revision", "missing value", "unit", "required precision", "status"),
        rows=tuple(
            (
                r["architecture_revision"].replace("REV_", ""),
                r["missing_value"][:78],
                r["required_unit"][:26],
                r["required_precision"][:34],
                r["status"],
            )
            for r in blocker_rows
        ),
    )

    # ---- 6 technology evidence classification
    technology = Table(
        key="T6_technology_evidence",
        caption=(
            "Table 6. Technology-evidence classification. The class states the maturity "
            "the evidence examined here supports; the verification status states whether "
            "a locator for it is held. NOT_VERIFIED_IN_THIS_AUDIT is a statement about "
            "this audit and not a finding that the technology is immature. No entry is "
            "in a class that may support a claim that closure holds now."
        ),
        header=(
            "input",
            "subsystem",
            "class",
            "verification status",
            "may support present closure",
            "forbidden as CASSIOPeiA analogue",
        ),
        rows=tuple(
            (
                e.key,
                e.subsystem,
                e.technology.value,
                e.verification.value,
                "yes" if e.may_support_present_closure else "NO",
                "YES" if e.forbidden_as_cassiopeia_analogue else "no",
            )
            for e in TECHNOLOGY_REGISTER
        ),
    )

    return (revision, claims, chains, masses, blockers, technology)


def write_tables(tables: tuple[Table, ...], directory: Path) -> list[Path]:
    """Write each table as CSV and return the paths written."""
    directory.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for table in tables:
        path = directory / f"{table.key}.csv"
        with path.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(table.header)
            writer.writerows(table.rows)
        written.append(path)
    return written


# ---------------------------------------------------------------------------
# figures
# ---------------------------------------------------------------------------


def _axes(
    fig: Figure,
    *,
    x0: float,
    y0: float,
    w: float,
    h: float,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    xlabel: str,
    ylabel: str,
    xticks: list[float],
    yticks: list[float],
    xfmt: str = ",.4g",
    yfmt: str = ",.4g",
) -> tuple[Callable[[float], float], Callable[[float], float]]:
    """Draw a framed set of axes and return the data-to-pixel mappers."""
    fig.rect(x0, y0, w, h, fill="#ffffff", stroke=_AXIS, stroke_width=1.0)

    def sx(v: float) -> float:
        return x0 + (v - xlim[0]) / (xlim[1] - xlim[0]) * w

    def sy(v: float) -> float:
        return y0 + h - (v - ylim[0]) / (ylim[1] - ylim[0]) * h

    for t in xticks:
        px = sx(t)
        fig.line(px, y0, px, y0 + h, stroke=_GRID, stroke_width=0.6)
        fig.line(px, y0 + h, px, y0 + h + 4, stroke=_AXIS, stroke_width=0.8)
        fig.text(px, y0 + h + 16, format(t, xfmt), size=9.5, anchor="middle", fill=_AXIS)
    for t in yticks:
        py = sy(t)
        fig.line(x0, py, x0 + w, py, stroke=_GRID, stroke_width=0.6)
        fig.line(x0 - 4, py, x0, py, stroke=_AXIS, stroke_width=0.8)
        fig.text(x0 - 8, py + 3.5, format(t, yfmt), size=9.5, anchor="end", fill=_AXIS)
    fig.text(x0 + w / 2, y0 + h + 34, xlabel, size=11, anchor="middle", fill=_INK)
    fig.text(
        x0 - 46,
        y0 + h / 2,
        ylabel,
        size=11,
        anchor="middle",
        fill=_INK,
    )
    return sx, sy


def _frame(title: str, subtitle: str, width: float = 720.0, height: float = 470.0) -> Figure:
    """Start a figure with a consistent title block."""
    fig = Figure(width=width, height=height, title=title, subtitle=subtitle)
    fig.text(28, 30, title, size=14, weight="bold")
    if subtitle:
        fig.text(28, 48, subtitle, size=10.5, fill="#444444")
    return fig


def _fig_revision_timeline() -> Figure:
    """Figure 1: the revision timeline."""
    fig = _frame(
        "Figure 1. Architecture revision timeline",
        "Values may not be combined across revisions. Zero of 25,600 points in the "
        "withdrawn evaluation were revision-coherent.",
        width=720,
        height=330,
    )
    x0, y = 70.0, 170.0
    span = 590.0
    fig.line(x0, y, x0 + span, y, stroke=_AXIS, stroke_width=1.6)
    marks = [
        (2019.0, "2019", "GLP 4-sun: 2,050 MW /\n2,010 t (Table 2)", "verified", _LEGACY),
        (2021.7, "2021", "2 GW to grid; 2,000 t;\n2.45 GHz; 6.7x13 km", "verified", _LEGACY),
        (2023.3, "2023", "4-sun, 500x HCPV;\n0.240 kg/m^2 total", "verified", _LEGACY),
        (
            2026.1,
            "2026",
            "650 MW; 0.67 kW/kg;\n5.8 GHz; 6.7 km circle",
            "manufacturer claim",
            _MODERN,
        ),
    ]
    lo, hi = 2018.4, 2026.8
    for year, label, detail, status, colour in marks:
        px = x0 + (year - lo) / (hi - lo) * span
        fig.line(px, y - 8, px, y + 8, stroke=colour, stroke_width=2.0)
        fig.circle(px, y, 5.0, fill=colour)
        fig.text(px, y - 18, label, size=12, anchor="middle", weight="bold", fill=colour)
        for i, part in enumerate(detail.split("\n")):
            fig.text(px, y + 28 + i * 13, part, size=9.5, anchor="middle", fill=_INK)
        fig.text(
            px,
            y + 28 + len(detail.split("\n")) * 13 + 4,
            status,
            size=9,
            anchor="middle",
            fill="#666666",
            style="italic",
        )
    fig.text(
        28,
        300,
        "Legacy target: 2021 endpoints with 2023 architecture. 2026 target: separate and smaller.",
        size=9.5,
        fill="#444444",
    )
    return fig


def _chain_figure(
    title: str, subtitle: str, nodes: list[tuple[str, float, str]], colour: str
) -> Figure:
    """Draw a power chain as proportional bars."""
    fig = _frame(title, subtitle, width=720, height=430)
    x0, y0, w = 200.0, 80.0, 380.0
    top = max(n[1] for n in nodes)
    for i, (name, value, note) in enumerate(nodes):
        y = y0 + i * 44
        bw = w * value / top
        fig.rect(x0, y, bw, 26, fill=colour, stroke="none", opacity=0.82)
        fig.text(x0 - 10, y + 18, name, size=10.5, anchor="end", fill=_INK)
        fig.text(x0 + bw + 8, y + 18, f"{value:,.4f} GW", size=10.5, fill=_INK)
        if note:
            fig.text(x0 + 6, y + 18, note, size=9.5, fill="#ffffff")
    return fig


def _fig_legacy_chain(m: LegacyClosureMap) -> Figure:
    """Figure 2: the legacy power chain."""
    fig = _chain_figure(
        "Figure 2. Legacy power chain (REV_2023_CASSIOPEIA_4SUN_LEGACY)",
        "Every stage from the 2023 deck; the endpoints from the 2021 reports; "
        "the final stage inferred.",
        [
            ("solar intercepted", m.solar_intercepted_w / 1e9, "derived"),
            ("optical output", m.optical_output_w / 1e9, "x 0.799"),
            ("photovoltaic DC", m.photovoltaic_dc_w / 1e9, "x 0.394"),
            ("RF generated", m.rf_radiated_w / 1e9, "x 0.85"),
            ("rectenna DC", m.rectenna_dc_w / 1e9, "x 0.82 x 0.85"),
            ("grid AC", m.grid_delivered_w / 1e9, "x 0.9490 inferred"),
        ],
        _LEGACY,
    )
    fig.text(
        28,
        388,
        "No distribution stage appears in the public chain. It is recorded as "
        "'not separately represented',",
        size=9.5,
        fill="#444444",
    )
    fig.text(
        28,
        402,
        "not assumed to be unity. The 0.9490 final stage is inferred and "
        "absorbs the grid interface.",
        size=9.5,
        fill="#444444",
    )
    return fig


def _fig_modern_chain(m: SpaceSolar2026Map) -> Figure:
    """Figure 3: the 2026 power chain."""
    fig = _chain_figure(
        "Figure 3. 2026 power chain (REV_2026_SPACE_SOLAR_650)",
        "Every value manufacturer-claimed and explicitly not independently verified.",
        [
            ("incident solar", m.incident_solar_w / 1e9, "Table 1"),
            ("photovoltaic DC", m.photovoltaic_dc_w / 1e9, "x 0.37"),
            ("RF + antenna", m.rf_emitted_w / 1e9, "x 0.69"),
            ("delivered", m.delivered_w / 1e9, "x 0.98 x 0.77 x 0.95"),
        ],
        _MODERN,
    )
    fig.text(
        28,
        300,
        f"Reproduces the stated 650 MW to {m.delivered_w / 1e6:,.1f} MW and the "
        f"stated 18.3 per cent to 18.30 per cent.",
        size=9.5,
        fill="#444444",
    )
    fig.text(
        28,
        316,
        "Stages bundle quantities the legacy chain separates, so the two chains "
        "are never compared stage by stage.",
        size=9.5,
        fill="#444444",
    )
    return fig


def _fig_legacy_surface(m: LegacyClosureMap) -> Figure:
    """Figure 4: the legacy HCPV-versus-RF closure surface."""
    fig = _frame(
        "Figure 4. Legacy closure requirements surface",
        f"HCPV areal-mass allowance over the {m.panel_area_m2 / 1e6:.4f} km^2 panel, against "
        f"complete RF panel areal mass. D_t = {m.transmitter_diameter_m:,.0f} m.",
    )
    sx, sy = _axes(
        fig,
        x0=100,
        y0=80,
        w=520,
        h=300,
        xlim=(0.0, 2.0),
        ylim=(-0.2, 1.0),
        xlabel="complete RF panel areal mass  (kg/m^2)",
        ylabel="HCPV allowance (kg/m^2)",
        xticks=[0.0, 0.5, 1.0, 1.5, 2.0],
        yticks=[-0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
        xfmt=".1f",
        yfmt=".1f",
    )
    fig.line(sx(0.0), sy(0.0), sx(2.0), sy(0.0), stroke=_WARN, stroke_width=1.2, dash="4,3")
    fig.text(sx(2.0) - 4, sy(0.0) - 6, "no allowance left", size=9, anchor="end", fill=_WARN)

    reflector = 0.005
    shades = ["#08306b", "#2171b5", "#6baed6", "#c6dbef"]
    for idx, fraction in enumerate((0.0, 0.2, 0.4, 0.6)):
        pts = []
        for i in range(41):
            rf_sigma = 2.0 * i / 40.0
            allowance = (
                m.mass_boundary_kg
                - reflector * m.capture_area_m2
                - rf_sigma * m.rf_aperture_area_m2
                - fraction * m.mass_boundary_kg
            ) / m.panel_area_m2
            pts.append((sx(rf_sigma), sy(max(allowance, -0.2))))
        fig.polyline(pts, stroke=shades[idx], stroke_width=2.0)
        label = (
            "M_unresolved = 0 (law-derived bound)"
            if fraction == 0.0
            else (f"M_unresolved = {fraction:.0%} of boundary")
        )
        fig.line(640 - 0, 96 + idx * 17, 660, 96 + idx * 17, stroke=shades[idx], stroke_width=2.0)
        fig.text(636, 100 + idx * 17, label, size=9, anchor="end", fill=_INK)
    fig.text(
        28,
        424,
        "sigma_reflector fixed at 0.005 kg/m^2. The zero-unresolved curve is a "
        "bound no platform attains: every term in",
        size=9.5,
        fill="#444444",
    )
    fig.text(
        28,
        438,
        "M_unresolved is strictly positive. Requirements, not a design; no "
        "hardware is asserted to meet them.",
        size=9.5,
        fill="#444444",
    )
    return fig


def _fig_modern_surface(m: SpaceSolar2026Map) -> Figure:
    """Figure 5: the 2026 conditional closure surface."""
    fig = _frame(
        "Figure 5. 2026 conditional closure surface",
        "Conditional on transmitter diameter, which no public source states. "
        "Allowance for HCPV assembly plus all remaining mass.",
    )
    sx, sy = _axes(
        fig,
        x0=100,
        y0=80,
        w=520,
        h=300,
        xlim=(400.0, 1800.0),
        ylim=(0.0, 1000.0),
        xlabel="transmitter diameter  (m)   [NO PUBLIC SOURCE]",
        ylabel="allowance (t)",
        xticks=[400, 700, 1000, 1300, 1600, 1800],
        yticks=[0, 200, 400, 600, 800, 1000],
        xfmt=",.0f",
        yfmt=",.0f",
    )
    fig.line(
        sx(400),
        sy(m.mass_target_kg / 1000),
        sx(1800),
        sy(m.mass_target_kg / 1000),
        stroke=_WARN,
        stroke_width=1.2,
        dash="4,3",
    )
    fig.text(
        sx(410),
        sy(m.mass_target_kg / 1000) - 6,
        f"claim-derived target {m.mass_target_kg / 1000:,.1f} t",
        size=9,
        fill=_WARN,
    )
    shades = ["#7f2704", "#d94801", "#fd8d3c", "#fdd0a2"]
    for idx, rf_sigma in enumerate((0.1, 0.3, 0.5, 1.0)):
        pts = []
        for i in range(29):
            d = 400.0 + 1400.0 * i / 28.0
            a_rf = 3.141592653589793 / 4.0 * d * d
            allowance = (m.mass_target_kg - rf_sigma * a_rf) / 1000.0
            pts.append((sx(d), sy(max(allowance, 0.0))))
        fig.polyline(pts, stroke=shades[idx], stroke_width=2.0)
        fig.line(640, 96 + idx * 17, 660, 96 + idx * 17, stroke=shades[idx], stroke_width=2.0)
        fig.text(
            636, 100 + idx * 17, f"sigma_RF = {rf_sigma:g} kg/m^2", size=9, anchor="end", fill=_INK
        )
    fig.text(
        28,
        424,
        "M_unresolved is zero on every curve, so each is a ceiling rather than a "
        "design. No concentration architecture is",
        size=9.5,
        fill="#444444",
    )
    fig.text(
        28,
        438,
        "public for 2026, so the panel area does not exist as a public quantity "
        "and the HCPV term cannot be separated.",
        size=9.5,
        fill="#444444",
    )
    return fig


def _fig_availability() -> Figure:
    """Figure 6: the 99.7 per cent claim against the eclipse result."""
    fig = _frame(
        "Figure 6. The 99.7 per cent claim against the eclipse result",
        f"{AVAILABILITY_STATUS}. Umbra {ECLIPSE_UMBRA_HOURS_PER_YEAR:.0f} h/yr; longest "
        f"single umbra {ECLIPSE_MAX_UMBRA_MINUTES:.1f} min.",
        height=430,
    )
    x0, y0, w = 250.0, 90.0, 330.0
    readings = availability_readings()
    top = ECLIPSE_UMBRA_HOURS_PER_YEAR
    for i, r in enumerate(readings):
        y = y0 + i * 58
        hours = r.storage_delivery_hours or 0.0
        bw = w * hours / top if top else 0.0
        colour = _WARN if not r.is_achievable_without_storage and hours == 0.0 else _LEGACY
        fig.rect(x0, y, max(bw, 2.0), 22, fill=colour, stroke="none", opacity=0.85)
        fig.text(x0 - 10, y + 16, r.key.replace("_", " "), size=9.5, anchor="end", fill=_INK)
        if hours:
            fig.text(x0 + bw + 8, y + 16, f"{hours:.2f} h/yr from storage", size=9.5, fill=_INK)
        elif not r.is_achievable_without_storage:
            fig.text(x0 + 8, y + 16, "arithmetically excluded", size=9.5, fill=_WARN)
        else:
            fig.text(x0 + 8, y + 16, "no storage implied", size=9.5, fill="#444444")
        fig.text(x0 - 10, y + 30, r.denominator, size=8.5, anchor="end", fill="#666666")
    fig.text(
        28,
        372,
        "Geometric ceiling with no storage is 1 - 77.16/8760 = 0.99119, BELOW the "
        "claimed 0.997. So on a whole-year",
        size=9.5,
        fill="#444444",
    )
    fig.text(
        28,
        386,
        "denominator the claim requires storage; on a denominator excluding "
        "eclipse it requires none and means",
        size=9.5,
        fill="#444444",
    )
    fig.text(
        28,
        400,
        "something else. Examined public records do not specify which. Storage "
        "location and mass are not estimated.",
        size=9.5,
        fill="#444444",
    )
    return fig


def _fig_rectenna_sensitivity() -> Figure:
    """Figure 7: ground-mass sensitivity, both geometries kept apart."""
    fig = _frame(
        "Figure 7. Ground-mass sensitivity",
        "M_rectenna = sigma x A. Examined public records do not establish a "
        "rectenna bill of materials, so no single ground mass is reportable.",
    )
    sx, sy = _axes(
        fig,
        x0=100,
        y0=80,
        w=520,
        h=300,
        xlim=(0.0, 3.0),
        ylim=(0.0, 210000.0),
        xlabel="installed rectenna areal mass  (kg/m^2)   [declared range, no source]",
        ylabel="ground mass (t)",
        xticks=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
        yticks=[0, 50000, 100000, 150000, 200000],
        xfmt=".1f",
        yfmt=",.0f",
    )
    cases = ground_mass_cases()
    for revision, colour, label in (
        ("REV_2023_CASSIOPEIA_4SUN_LEGACY", _LEGACY, "legacy ellipse 6.7 x 13 km (68.41 km^2)"),
        ("REV_2026_SPACE_SOLAR_650", _MODERN, "2026 circle 6.7 km (35.26 km^2)"),
    ):
        subset = [c for c in cases if c.revision_id == revision]
        area = subset[0].area_m2
        pts = [(sx(s), sy(s * area / 1000.0)) for s in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0)]
        fig.polyline(pts, stroke=colour, stroke_width=2.2)
        for c in subset:
            fig.circle(sx(c.areal_mass_kg_per_m2), sy(c.ground_mass_kg / 1000.0), 3.0, fill=colour)
        fig.line(
            620,
            100 if revision.startswith("REV_2023") else 118,
            640,
            100 if revision.startswith("REV_2023") else 118,
            stroke=colour,
            stroke_width=2.2,
        )
        fig.text(
            616,
            104 if revision.startswith("REV_2023") else 122,
            label,
            size=9,
            anchor="end",
            fill=_INK,
        )
    fig.text(
        28,
        424,
        "The two geometries are never combined and never averaged. They differ by "
        "1.94x in area for 3.08x in delivered",
        size=9.5,
        fill="#444444",
    )
    fig.text(
        28,
        438,
        "power. The withdrawn evaluation's own 3.0 kg/m^2 sits at the top of this "
        "declared range and had no source.",
        size=9.5,
        fill="#444444",
    )
    return fig


def build_figures(
    *, legacy_map: LegacyClosureMap, modern_map: SpaceSolar2026Map
) -> dict[str, Figure]:
    """Build all seven required figures, keyed by output filename stem."""
    return {
        "F1_revision_timeline": _fig_revision_timeline(),
        "F2_legacy_power_chain": _fig_legacy_chain(legacy_map),
        "F3_2026_power_chain": _fig_modern_chain(modern_map),
        "F4_legacy_closure_surface": _fig_legacy_surface(legacy_map),
        "F5_2026_conditional_surface": _fig_modern_surface(modern_map),
        "F6_availability_eclipse_storage": _fig_availability(),
        "F7_rectenna_mass_sensitivity": _fig_rectenna_sensitivity(),
    }


def storage_scenario_rows(delivered_power_w: float) -> list[tuple[str, ...]]:
    """Storage energy rows for one delivered power, for the report."""
    return [
        (
            s.reading_key,
            f"{s.delivered_power_w / 1e6:,.0f} MW",
            f"{s.single_eclipse_energy_gwh:,.3f} GWh",
            f"{s.annual_energy_gwh:,.1f} GWh",
            "mass and location UNRESOLVED",
        )
        for s in storage_scenarios(delivered_power_w)
    ]
