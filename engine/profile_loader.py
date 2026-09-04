from __future__ import annotations
import json
import os

REQUIRED_PATH_KEYS = {
    "capabilities", "qualifications", "qualification_evidence", "operational_readiness",
    "public_evidence", "client_profile", "regulatory_rules", "signal_registry",
    "procurement_registry", "verified_signals", "verified_procurement", "hunt_cache"
}

def load_deployment_profile(root: str, rel_path: str = "config/deployment_profile.json") -> dict:
    path = rel_path if os.path.isabs(rel_path) else os.path.join(root, rel_path)
    with open(path, encoding="utf-8") as f:
        profile = json.load(f)
    missing = [k for k in ("product","company","jurisdiction","operator","limits","paths","surface","portability") if k not in profile]
    if missing:
        raise ValueError(f"Deployment profile missing sections: {', '.join(missing)}")
    missing_paths = sorted(REQUIRED_PATH_KEYS - set(profile.get("paths", {})))
    if missing_paths:
        raise ValueError(f"Deployment profile missing path keys: {', '.join(missing_paths)}")
    for key, rel in profile["paths"].items():
        full = rel if os.path.isabs(rel) else os.path.join(root, rel)
        parent = os.path.dirname(full)
        if key == "hunt_cache":
            if parent: os.makedirs(parent, exist_ok=True)
            continue
        if not os.path.exists(full):
            raise FileNotFoundError(f"Deployment profile path '{key}' not found: {rel}")
    return profile

def profile_path(root: str, profile: dict, key: str) -> str:
    rel = profile["paths"][key]
    return rel if os.path.isabs(rel) else os.path.join(root, rel)

def public_profile(profile: dict) -> dict:
    return {
        "profile_id": profile.get("profile_id"),
        "product": profile.get("product", {}),
        "company": profile.get("company", {}),
        "jurisdiction": profile.get("jurisdiction", {}),
        "operator": {k:v for k,v in profile.get("operator", {}).items() if k != "judgment_profile"},
        "limits": profile.get("limits", {}),
        "surface": profile.get("surface", {}),
        "portability": profile.get("portability", {}),
    }
