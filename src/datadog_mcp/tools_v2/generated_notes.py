"""Vendor settings for the v2 generated tools, merged from the per-domain files in notes/."""
from importlib import import_module

_DOMAINS = ("cases_oncall_teams", "cost_usage", "extra", "iam_org", "integrations", "llm_experiments", "misc_devx",
            "observability", "rum_replay", "security_cloud")
_mods = [import_module(f"{__package__}.notes.{d}") for d in _DOMAINS]

DROP_FIELDS = {k for m in _mods for k in m.DROP_FIELDS}
SECRET_TOOLS = {k for m in _mods for k in m.SECRET_TOOLS}
EFFECTS = {k: v for m in _mods for k, v in m.EFFECTS.items()}
ADDITIVE = {k for m in _mods for k in getattr(m, "ADDITIVE", ())}
OVERWRITES = {k for m in _mods for k in getattr(m, "OVERWRITES", ())}
NOT_IDEMPOTENT = {k for m in _mods for k in getattr(m, "NOT_IDEMPOTENT", ())}
# a record with secure=true keeps its value hidden
MASKED = ("secure", "value") if any(getattr(m, "MASKED", None) for m in _mods) else None
UNTESTED = True
from ..tools.generated_notes import READ_POST_KWARGS  # noqa: E402
from ..tools.generated_notes import PAGING_PARAMS  # noqa: E402  (same pairs for v1 and v2)
