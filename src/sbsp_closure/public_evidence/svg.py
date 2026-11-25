"""A small deterministic SVG writer for the manuscript figures.

Why not a plotting library
----------------------------
This repository ships a review bundle with a lock file, and adding a plotting
dependency would change what an independent reviewer has to install to reproduce
the figures.  It would also make the figures binary artefacts whose diffs say
nothing.

Hand-written SVG is text: it diffs line by line, it is byte-identical between
runs, it needs nothing beyond the standard library, and it is already vector
format for a manuscript.  The cost is that the drawing primitives here are
deliberately few -- axes, lines, rectangles, text and polylines -- and the
figures are composed rather than plotted.

Determinism
------------
Every coordinate is formatted through :func:`_num`, which fixes the decimal
places.  Two runs on the same inputs produce byte-identical files, which the
test suite asserts.
"""

from __future__ import annotations

from dataclasses import dataclass, field

__all__ = ["Figure", "escape"]


def _num(value: float) -> str:
    """Format a coordinate with fixed precision so output is byte-stable."""
    return f"{value:.3f}".rstrip("0").rstrip(".") or "0"


def escape(text: str) -> str:
    """Escape the five XML characters that matter in text nodes and attributes."""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


@dataclass
class Figure:
    """One SVG figure, built by appending primitives in draw order."""

    width: float
    height: float
    title: str
    subtitle: str = ""
    parts: list[str] = field(default_factory=list)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str = "none",
        stroke: str = "#333",
        stroke_width: float = 1.0,
        opacity: float = 1.0,
    ) -> None:
        """Append a rectangle."""
        self.parts.append(
            f'<rect x="{_num(x)}" y="{_num(y)}" width="{_num(w)}" height="{_num(h)}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{_num(stroke_width)}" '
            f'opacity="{_num(opacity)}"/>'
        )

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        stroke: str = "#333",
        stroke_width: float = 1.0,
        dash: str = "",
    ) -> None:
        """Append a straight line."""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<line x1="{_num(x1)}" y1="{_num(y1)}" x2="{_num(x2)}" y2="{_num(y2)}" '
            f'stroke="{stroke}" stroke-width="{_num(stroke_width)}"{d}/>'
        )

    def polyline(
        self,
        points: list[tuple[float, float]],
        *,
        stroke: str = "#333",
        stroke_width: float = 1.5,
        fill: str = "none",
        dash: str = "",
    ) -> None:
        """Append a polyline through the given points."""
        pts = " ".join(f"{_num(x)},{_num(y)}" for x, y in points)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<polyline points="{pts}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{_num(stroke_width)}"{d}/>'
        )

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        size: float = 11.0,
        anchor: str = "start",
        fill: str = "#111",
        weight: str = "normal",
        style: str = "normal",
    ) -> None:
        """Append a text node."""
        self.parts.append(
            f'<text x="{_num(x)}" y="{_num(y)}" font-family="Helvetica,Arial,sans-serif" '
            f'font-size="{_num(size)}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}" font-style="{style}">{escape(content)}</text>'
        )

    def circle(
        self, cx: float, cy: float, r: float, *, fill: str = "#333", stroke: str = "none"
    ) -> None:
        """Append a circle."""
        self.parts.append(
            f'<circle cx="{_num(cx)}" cy="{_num(cy)}" r="{_num(r)}" fill="{fill}" '
            f'stroke="{stroke}"/>'
        )

    def render(self) -> str:
        """Return the complete SVG document."""
        head = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{_num(self.width)}" '
            f'height="{_num(self.height)}" viewBox="0 0 {_num(self.width)} '
            f'{_num(self.height)}">',
            f'<rect width="{_num(self.width)}" height="{_num(self.height)}" fill="#ffffff"/>',
            f"<title>{escape(self.title)}</title>",
        ]
        body = list(self.parts)
        return "\n".join([*head, *body, "</svg>", ""])
