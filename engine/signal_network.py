from __future__ import annotations

import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(ROOT, "data", "signal_sources", "source_registry.json")

TARGET_FAMILIES = {
    "municipal_board",
    "municipal_capital",
    "county_capital",
    "park_board",
    "park_capital",
    "library_board",
    "k12_facilities",
    "higher_ed_facilities",
    "water_wastewater",
}
TARGET_OWNER_TYPES = {
    "Municipality",
    "County",
    "Park District",
    "Library",
    "K-12",
    "Higher Education",
    "Water / Wastewater",
}


def load_network():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def network_summary(statuses=None):
    payload = load_network()
    sources = payload.get("sources", [])
    families = Counter(x.get("source_family", "unclassified") for x in sources)
    owners = Counter(x.get("entity_type", "Unknown") for x in sources)
    priorities = Counter(x.get("priority", "UNSET") for x in sources)
    live_ids = {x.get("id") for x in (statuses or []) if x.get("state") == "live"}
    attempted_ids = {x.get("id") for x in (statuses or [])}
    family_coverage = len(set(families) & TARGET_FAMILIES)
    owner_coverage = len(set(owners) & TARGET_OWNER_TYPES)
    return {
        "source_count": len(sources),
        "family_count": len(families),
        "target_family_count": len(TARGET_FAMILIES),
        "family_coverage": family_coverage,
        "owner_type_count": len(owners),
        "target_owner_type_count": len(TARGET_OWNER_TYPES),
        "owner_type_coverage": owner_coverage,
        "families": dict(sorted(families.items())),
        "owner_types": dict(sorted(owners.items())),
        "priorities": dict(sorted(priorities.items())),
        "attempted": len(attempted_ids),
        "live": len(live_ids),
        "rules": payload.get("network_rules", {}),
        "as_of": payload.get("as_of"),
    }
