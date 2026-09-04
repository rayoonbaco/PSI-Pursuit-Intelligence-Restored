from __future__ import annotations

"""PASS 23 — AI Tom decision-truth gates.

These gates do not improve a weak story. They prevent source contamination,
cross-owner text reuse, and generic hunter output from reaching the executive
board as if it were owner-specific public evidence.
"""

import re
from collections import defaultdict
from copy import deepcopy


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip().lower()


DISPLAY_TITLE_TERMS = {
    "water": ("water", "wastewater", "sewer", "scada", "pump station", "treatment facility"),
    "hvac": ("hvac", "boiler", "chiller", "mechanical", "building automation", "geothermal"),
    "public_safety": ("police station", "fire station", "fire headquarters", "public safety"),
    "facility": ("facility", "facilities", "building renovation", "roof", "space needs"),
}


def displayed_story_is_coherent(item: dict) -> bool:
    """The executive-facing evidence must visibly support its generated title."""
    if not item.get("hunter_origin"):
        return True
    title = _norm(item.get("title"))
    visible = _norm(item.get("why_now") or item.get("source_excerpt") or item.get("need_statement"))[:240]
    semantic = item.get("semantic_truth") or {}
    assets = [_norm(asset) for asset in semantic.get("physical_assets") or []]
    if not visible or not assets or not any(asset in visible for asset in assets):
        return False
    named_themes = [theme for theme, terms in DISPLAY_TITLE_TERMS.items() if any(term in title for term in terms)]
    if not named_themes:
        return True
    return any(any(term in visible for term in DISPLAY_TITLE_TERMS[theme]) for theme in named_themes)


def apply_decision_truth_gate(records: list[dict]) -> list[dict]:
    items = [deepcopy(record) for record in records]
    clusters: dict[str, list[int]] = defaultdict(list)

    for index, item in enumerate(items):
        if not item.get("hunter_origin"):
            continue
        excerpt = _norm(item.get("source_excerpt") or item.get("need_statement"))
        if len(excerpt) >= 80:
            clusters[excerpt].append(index)

    contaminated = {
        excerpt: indexes
        for excerpt, indexes in clusters.items()
        if len({items[i].get("source_url") for i in indexes}) > 1
        and len({items[i].get("buyer") for i in indexes}) > 1
    }

    for excerpt, indexes in contaminated.items():
        owner_count = len({items[i].get("buyer") for i in indexes})
        source_count = len({items[i].get("source_url") for i in indexes})
        reason = (
            f"Identical purported source evidence appeared across {owner_count} different owners "
            f"and {source_count} different URLs. Source-specific provenance failed."
        )
        for index in indexes:
            item = items[index]
            item["decision_truth"] = {
                "status": "SOURCE CONTAMINATION — REJECT",
                "board_eligible": False,
                "reason": reason,
                "rule": "Evidence text must be traceable to the named owner and exact public source. Cross-owner duplicate evidence cannot become an opportunity.",
                "duplicate_owner_count": owner_count,
                "duplicate_source_count": source_count,
            }
            item["causal_integrity"] = {
                "status": "HYPOTHESIS FAILED",
                "board_eligible": False,
                "score_cap": 0.0,
                "recommendation_cap": "REMOVE",
                "reason": reason,
                "connected_count": 0,
                "context_count": 0,
                "unrelated_count": 0,
                "primary_connected": False,
                "dimensions_supported": [],
                "rule": "Source-specific provenance is required before a hunter hypothesis may reach the board.",
            }

    # The source-semantic verdict is upstream and authoritative. Evidence expansion
    # may add useful owner context, but it cannot retroactively invent the physical
    # need that the hunter's own displayed evidence failed to establish.
    for item in items:
        semantic = item.get("semantic_truth") or {}
        if not item.get("hunter_origin") or semantic.get("board_eligible", True):
            continue
        reason = semantic.get("reason") or "The source did not establish a physical public asset/need tied to a developing action."
        item["decision_truth"] = {
            "status": semantic.get("status", "NON-PHYSICAL NEED — REJECT"),
            "board_eligible": False,
            "reason": reason,
            "rule": semantic.get("rule"),
        }
        previous = item.get("causal_integrity") or {}
        item["causal_integrity"] = {
            "status": "HYPOTHESIS FAILED",
            "board_eligible": False,
            "score_cap": 0.0,
            "recommendation_cap": "REMOVE",
            "reason": reason,
            "connected_count": int(previous.get("connected_count", 0) or 0),
            "context_count": int(previous.get("context_count", 0) or 0),
            "unrelated_count": int(previous.get("unrelated_count", 0) or 0),
            "primary_connected": False,
            "dimensions_supported": [],
            "rule": "Related records cannot substitute for missing physical-need evidence in the hunter's source hypothesis.",
        }

    for item in items:
        if not item.get("hunter_origin") or not item.get("semantic_truth"):
            continue
        if (item.get("causal_integrity") or {}).get("board_eligible") is False:
            continue
        if displayed_story_is_coherent(item):
            continue
        reason = "The generated title and the first executive-visible source evidence did not clearly describe the same physical need."
        item["decision_truth"] = {
            "status": "DISPLAYED STORY MISMATCH — REJECT",
            "board_eligible": False,
            "reason": reason,
            "rule": "Title, Why now, physical asset and source excerpt must visibly support the same opportunity before the story reaches the executive board.",
        }
        previous = item.get("causal_integrity") or {}
        item["causal_integrity"] = {
            "status": "HYPOTHESIS FAILED",
            "board_eligible": False,
            "score_cap": 0.0,
            "recommendation_cap": "REMOVE",
            "reason": reason,
            "connected_count": int(previous.get("connected_count", 0) or 0),
            "context_count": int(previous.get("context_count", 0) or 0),
            "unrelated_count": int(previous.get("unrelated_count", 0) or 0),
            "primary_connected": False,
            "dimensions_supported": [],
            "rule": "Executive display coherence is required in addition to physical semantic truth.",
        }
    return items


def mark_verified_primary_records(records: list[dict]) -> list[dict]:
    """Give curated records an explicit, bounded integrity state.

    Verified means the cited primary record was manually established. It does
    not mean the story is corroborated or that every decision question is known.
    """
    items = [deepcopy(record) for record in records]
    for item in items:
        item.setdefault(
            "causal_integrity",
            {
                "status": "VERIFIED PRIMARY RECORD",
                "board_eligible": True,
                "reason": "The cited primary public record was manually verified. Corroboration and unresolved decision questions remain separate.",
                "connected_count": 1,
                "context_count": 0,
                "unrelated_count": 0,
                "primary_connected": True,
                "dimensions_supported": [],
                "rule": "A verified primary record proves only the facts it contains; it is not automatically a corroborated story.",
            },
        )
    return items
