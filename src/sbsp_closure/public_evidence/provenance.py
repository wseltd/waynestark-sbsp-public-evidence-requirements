"""Provenance and technology classes for public-source values.

Why two orthogonal classifications rather than one
---------------------------------------------------
A value can be impeccably sourced and still describe hardware nobody has flown;
it can also be flight-proven and reach this audit only by inference.  Those are
different defects and they disqualify a value from different claims, so they are
tracked separately:

* :class:`Provenance` answers **how do we know this number?**
* :class:`TechnologyClass` answers **what has actually been built?**

Collapsing them would let a `DIRECT_SOURCE_VALUE` for a `FUTURE_MODELLED`
concept read as evidence of present capability, which is the single most
available way to overstate a space-solar architecture.

The rule that must never be violated
--------------------------------------
**A blank is not a zero.**  :data:`UNRESOLVED` is a first-class state, and
:class:`PublicValue` refuses to construct with a numeric value in that state.
Every mass total in this package is therefore a *lower* bound with named absent
terms, never a total that silently omitted them.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

__all__ = [
    "Provenance",
    "PublicValue",
    "TechnologyClass",
    "UnresolvedValueError",
]


class Provenance(Enum):
    """How a value reached this audit."""

    #: Read from a retrieved, hashed primary document, with a page or slide locator.
    DIRECT_SOURCE_VALUE = "DIRECT_SOURCE_VALUE"
    #: Computed from direct values; the derivation is recorded with the value.
    DERIVED_FROM_DIRECT_VALUES = "DERIVED_FROM_DIRECT_VALUES"
    #: Measured on comparable hardware, never on the audited architecture.
    ANALOGUE_ONLY = "ANALOGUE_ONLY"
    #: A projection for hardware that does not exist yet.
    MODELLED_FUTURE = "MODELLED_FUTURE"
    #: Published more than once, with different values, by sources of equal standing.
    CONFLICTING_PUBLIC_VALUES = "CONFLICTING_PUBLIC_VALUES"
    #: Required by the model and absent from every public source.
    UNRESOLVED = "UNRESOLVED"
    #: CHOSEN for this scenario, not supplied by any surveyed source and not
    #: derivable from them. Added 13 September 2026 because the vocabulary had
    #: no way to say it: the legacy capture area was carried as
    #: DERIVED_FROM_DIRECT_VALUES with a locator that derived it from the final
    #: efficiency, while the final efficiency's own locator derived it back
    #: from the area. The power chain fixes only their PRODUCT, so one of the
    #: two must be selected, and a label that calls a selection a derivation is
    #: false however consistent the arithmetic beneath it.
    SELECTED_SCENARIO_ASSUMPTION = "SELECTED_SCENARIO_ASSUMPTION"
    #: Computed from a SELECTED_SCENARIO_ASSUMPTION, so it inherits that
    #: assumption and is not source-derived however exact the arithmetic.
    DERIVED_FROM_ASSUMPTION = "DERIVED_FROM_ASSUMPTION"

    @property
    def may_carry_a_number(self) -> bool:
        """Whether a single numeric value is meaningful in this state.

        ``UNRESOLVED`` cannot: there is no number.  ``CONFLICTING_PUBLIC_VALUES``
        cannot either, because it has *several* and choosing one silently is the
        error the state exists to prevent -- the conflicting values are carried
        as a tuple instead.
        """
        return self not in {Provenance.UNRESOLVED, Provenance.CONFLICTING_PUBLIC_VALUES}

    @property
    def may_support_a_present_capability_claim(self) -> bool:
        """Whether a value in this state can support a claim about today."""
        return self in {
            Provenance.DIRECT_SOURCE_VALUE,
            Provenance.DERIVED_FROM_DIRECT_VALUES,
        }


class VerificationStatus(Enum):
    """Whether THIS audit holds a locator for what the entry asserts.

    Separate from :class:`TechnologyClass` on purpose.  The class says what
    maturity is claimed; this says whether the claim was checked here.  A
    register that carried only the class let an unchecked assertion print in the
    same typeface as a checked one.
    """

    #: A retrieved, hashed source and a locator within it are recorded here.
    SOURCE_BACKED = "SOURCE_BACKED"
    #: No locator was recorded by this audit.  This is a statement about the
    #: audit, NOT about the technology: it does not mean the technology is
    #: unqualified, unbuilt or unmeasured, only that nothing here establishes
    #: what it is.
    NOT_VERIFIED_IN_THIS_AUDIT = "NOT_VERIFIED_IN_THIS_AUDIT"


class TechnologyClass(Enum):
    """What has actually been built, at what maturity."""

    #: Flown, qualified hardware with published in-service performance.
    PRESENT_QUALIFIED = "PRESENT_QUALIFIED"
    #: Demonstrated in research, at a scale or duration short of qualification.
    MEASURED_RESEARCH = "MEASURED_RESEARCH"
    #: Hardware demonstrated experimentally at subscale laboratory scale (e.g.
    #: indoor anechoic beaming arrays). Distinguishes real subscale hardware
    #: experiments from unbuilt concepts without implying operational gigawatt-
    #: scale mass closure or space qualification.
    SUBSCALE_EXPERIMENTALLY_DEMONSTRATED = "SUBSCALE_EXPERIMENTALLY_DEMONSTRATED"
    #: A concept with modelled performance and no measured article.
    FUTURE_MODELLED = "FUTURE_MODELLED"
    #: NAMED in a retrieved source as an assumed component, with its maturity
    #: NOT established by anything this audit holds. Added 14 September 2026:
    #: entries were carrying PRESENT_QUALIFIED on the strength of a component
    #: being named on an architecture slide, or of general commercial
    #: availability. Neither establishes flight qualification, and a warning
    #: printed beneath an unsupported class does not repair the class.
    NAMED_IN_SOURCE = "NAMED_IN_SOURCE"
    #: Described here as background from general engineering knowledge, with NO
    #: supporting record retrieved by this audit. It is not evidence and must
    #: not be read as any level of maturity claim.
    UNVERIFIED_BACKGROUND = "UNVERIFIED_BACKGROUND"

    @property
    def may_support_present_closure(self) -> bool:
        """Whether this class may enter a claim that closure holds *now*.

        ``FUTURE_MODELLED`` may not, under any provenance.  A modelled concept
        with a perfectly sourced projection is still a projection, and a closure
        statement built on one is a statement about a possible future rather
        than about a buildable spacecraft.

        ``NAMED_IN_SOURCE`` and ``UNVERIFIED_BACKGROUND`` may not either, for a
        different reason: neither says anything about maturity at all.  Being
        named in an architecture presentation is a fact about the presentation.
        """
        return self in (
            TechnologyClass.PRESENT_QUALIFIED,
            TechnologyClass.MEASURED_RESEARCH,
        )


class UnresolvedValueError(ValueError):
    """Raised when an absent or contested value is used as though it were a number."""


@dataclass(frozen=True, slots=True)
class PublicValue:
    """One value from the public record, with everything needed to judge it.

    ``value`` is ``None`` whenever the provenance forbids a single number.  That
    is not a missing field to be filled in later with a default; it is the
    finding.  :meth:`require` is the only way to obtain a float, and it raises
    rather than substituting anything.
    """

    key: str
    value: float | None
    unit: str
    provenance: Provenance
    technology: TechnologyClass | None
    source_id: str
    locator: str
    note: str = ""
    conflicting_values: tuple[float, ...] = ()
    #: A readable rendering for a value that is genuinely NOT A SINGLE FLOAT -
    #: an ellipse's two axes, for example. Added 13 September 2026: a
    #: source-stated non-scalar had `value=None` and so rendered in the
    #: supplement as "unresolved" while its provenance said a source stated it,
    #: which is a contradiction on the page. `value` stays None, because it is
    #: not a float; this field says what the source actually gives.
    display_value: str = ""

    def __post_init__(self) -> None:
        """Reject a value whose number and provenance contradict each other."""
        if self.value is not None and not self.provenance.may_carry_a_number:
            raise UnresolvedValueError(
                f"{self.key}: provenance {self.provenance.value} carries the numeric value "
                f"{self.value!r}. An unresolved or conflicting value has no single number, "
                f"and recording one would convert a gap into a datum."
            )
        if self.provenance is Provenance.CONFLICTING_PUBLIC_VALUES and (
            len(self.conflicting_values) < 2
        ):
            raise UnresolvedValueError(
                f"{self.key}: declared CONFLICTING_PUBLIC_VALUES with "
                f"{len(self.conflicting_values)} value(s); a conflict needs at least two"
            )
        if self.provenance.may_carry_a_number and self.value is None and not self.note.strip():
            raise UnresolvedValueError(
                f"{self.key}: no value and no note explaining why one is absent"
            )

    @property
    def is_resolved(self) -> bool:
        """Whether a single usable number exists."""
        return self.value is not None

    def require(self, purpose: str) -> float:
        """Return the number, or raise naming what it was wanted for.

        The ``purpose`` argument is mandatory so that a failure says which
        calculation stopped, rather than only which key was missing.
        """
        if self.value is None:
            detail = (
                f" Published values are {self.conflicting_values!r} and none may be selected."
                if self.conflicting_values
                else ""
            )
            raise UnresolvedValueError(
                f"{self.key} is {self.provenance.value} and has no single value, but "
                f"{purpose} requires one.{detail} {self.note}".rstrip()
            )
        return self.value

    def describe(self) -> str:
        """One line a reader can check against the source."""
        if self.value is None:
            shown = (
                "/".join(f"{v:g}" for v in self.conflicting_values)
                if self.conflicting_values
                else "-"
            )
        else:
            shown = f"{self.value:g}"
        technology = self.technology.value if self.technology else "n/a"
        return (
            f"{self.key} = {shown} {self.unit} "
            f"[{self.provenance.value}; {technology}; {self.source_id} {self.locator}]"
        )
