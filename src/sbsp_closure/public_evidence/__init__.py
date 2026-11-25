"""Public-evidence closure requirements: the final computational contribution.

What this package does, and what it deliberately will not do
--------------------------------------------------------------
It answers, from public sources alone: **given the published claim, what would
each subsystem have to achieve for the claim to close?**

It does not answer what any subsystem *does* achieve, because the public record
does not say.  In particular it produces **no complete spacecraft mass**.  The
previous evaluation did, by supplying from its own assumptions every subsystem
the public record omits, and the resulting figure described a flat unconcentrated
architecture nobody proposed.  That result is withdrawn and is not revived here.

The controlling classification stays ``DATA_LIMITED_AT_SUBSYSTEM_CLOSURE``.

The four rules the package enforces rather than documents
-----------------------------------------------------------
* a blank is never a zero -- :class:`~.provenance.PublicValue` refuses to hold a
  number in an ``UNRESOLVED`` or ``CONFLICTING_PUBLIC_VALUES`` state;
* no design point spans revisions -- :func:`~.targets.assert_single_revision`;
* no ``FUTURE_MODELLED`` concept supports a present-closure claim --
  :func:`~.technology.assert_no_future_modelled_in`;
* the active-cell area is never a mass basis --
  :func:`~.closure_map.assert_no_cell_area_mass_term`.
"""

from __future__ import annotations

__all__: list[str] = []
