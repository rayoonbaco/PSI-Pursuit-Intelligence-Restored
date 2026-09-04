from __future__ import annotations

import re
from copy import deepcopy


def _norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _theme(record):
    tags = " ".join(record.get("tags", [])).lower()
    title = record.get("title", "").lower()
    text = tags + " " + title
    if "water" in text or "wastewater" in text or "scada" in text: return "water"
    if "public safety" in text or "police" in text or "fire" in text: return "public_safety"
    if "hvac" in text or "controls" in text or "energy" in text or "mechanical" in text: return "mechanical"
    return "facility"


def story_key(record):
    return (_norm(record.get("buyer")), _theme(record))


def merge_stories(records):
    """Consolidate multiple public-record events about the same owner/theme into one evolving story."""
    merged = {}
    for raw in records:
        key = story_key(raw)
        if key not in merged:
            merged[key] = deepcopy(raw)
            merged[key].setdefault("additional_sources", [])
            continue
        base = merged[key]
        # Prefer the stronger score/factor record as the narrative shell.
        if sum(raw.get("factor_inputs", {}).values()) > sum(base.get("factor_inputs", {}).values()):
            keep_sources = base.get("additional_sources", [])
            old = base
            base = deepcopy(raw)
            base.setdefault("additional_sources", [])
            base["additional_sources"].extend(keep_sources)
            base["additional_sources"].append({"label": old.get("source_name"), "url": old.get("source_url"), "date": "related"})
            merged[key] = base
        else:
            base["additional_sources"].append({"label": raw.get("source_name"), "url": raw.get("source_url"), "date": "related"})
        for field in ("signals", "unknowns"):
            vals = list(base.get(field, []))
            for v in raw.get(field, []):
                if v not in vals:
                    vals.append(v)
            base[field] = vals[:8]
        timeline = list(base.get("timeline", [])) + list(raw.get("timeline", []))
        seen = set()
        clean = []
        for event in timeline:
            sig = (event.get("date"), event.get("event"))
            if sig not in seen:
                seen.add(sig); clean.append(event)
        base["timeline"] = clean[-8:]
        base["story_event_count"] = len(clean)
    return list(merged.values())
