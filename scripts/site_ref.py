"""The "@a.b" reference rule for site.json content.

A value starting with "@" names a path into site.json ("@community.discordInvite"
reads site["community"]["discordInvite"]), so a fact like the Discord invite or
the Etsy shop URL lives in one place. render-hub and render-product-pages both
resolve through here, so they can't drift on what a reference means.
"""
from __future__ import annotations

from typing import Any


def resolve_ref(content: dict | None, value: Any) -> Any:
    """Return the value a reference points at, whatever its type (the Conundrum
    gallery resolves to a list). Anything that isn't an "@" string is returned
    as written. A reference that leads nowhere resolves to ""."""
    if not (isinstance(value, str) and value.startswith("@")):
        return value
    node: Any = content or {}
    for key in value[1:].split("."):
        node = node.get(key) if isinstance(node, dict) else None
    return node if node is not None else ""
