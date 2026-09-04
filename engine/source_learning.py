from __future__ import annotations
import json, os, shutil
from datetime import datetime, timezone

SCHEMA_VERSION = 2
DEFAULT_BUDGET = 10
MIN_BUDGET = 4
MAX_BUDGET = 14
MAX_RUNS = 20


def _load(path):
    if not os.path.exists(path):
        return {'schema_version': SCHEMA_VERSION, 'runs': []}
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {'schema_version': SCHEMA_VERSION, 'runs': []}
    except Exception:
        return {'schema_version': SCHEMA_VERSION, 'runs': []}


def _save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        backup_dir=os.path.join(os.path.dirname(path),'backups'); os.makedirs(backup_dir,exist_ok=True)
        shutil.copy2(path,os.path.join(backup_dir,'source_learning_history.previous.json'))
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)


def source_key(status):
    return status.get('id') or status.get('url') or status.get('name')


def _history_rows(history):
    by = {}
    for run in history.get('runs', []):
        for row in run.get('sources', []):
            by.setdefault(row.get('source_key'), []).append(row)
    return by


def plan_budgets(path, registry_sources):
    """Allocate child-document depth, never source inclusion.

    Every registered source well is still visited. Learning only changes how many
    same-domain child documents a candidate source may read after the landing page
    produces a relevant signal.
    """
    history = _load(path)
    by = _history_rows(history)
    plan = {}
    for source in registry_sources:
        key = source.get('id') or source.get('url')
        rows = by.get(key, [])[-6:]
        if not rows:
            budget, reason = DEFAULT_BUDGET, 'BASELINE — no measured history yet'
        else:
            high = sum(r.get('yield_class') == 'HIGH' for r in rows)
            medium = sum(r.get('yield_class') == 'MEDIUM' for r in rows)
            low = sum(r.get('yield_class') == 'LOW' for r in rows)
            corroborated = sum(r.get('story_status') == 'CORROBORATED' for r in rows)
            retained = sum(int(r.get('documents_retained') or 0) for r in rows)
            if corroborated >= 2 or high >= 2:
                budget, reason = MAX_BUDGET, 'EXPAND — repeated corroborated/high-yield history'
            elif high or medium >= 2 or retained >= 4:
                budget, reason = 12, 'LEAN IN — productive recent history'
            elif low >= 3 and not high and not medium:
                budget, reason = MIN_BUDGET, 'PROBE — repeated low yield; source still visited'
            else:
                budget, reason = 8, 'BALANCED — mixed or limited history'
        plan[key] = {
            'document_budget': max(MIN_BUDGET, min(MAX_BUDGET, budget)),
            'learning_reason': reason,
            'history_runs': len(rows),
            'source_family': source.get('source_family'),
            'never_suppressed': True,
        }
    return plan


def annotate_statuses(statuses, plan):
    out = []
    for raw in statuses:
        row = dict(raw)
        p = plan.get(source_key(row), {})
        row['source_learning'] = {
            'document_budget': p.get('document_budget', DEFAULT_BUDGET),
            'reason': p.get('learning_reason', 'BASELINE'),
            'history_runs': p.get('history_runs', 0),
            'never_suppressed': True,
        }
        out.append(row)
    return out


def record_run(path, statuses, mode='HUNT'):
    history = _load(path)
    sources = []
    for s in statuses:
        y = s.get('document_yield') or {}
        sources.append({
            'source_key': source_key(s),
            'source_family': s.get('source_family'),
            'yield_class': y.get('yield_class', 'INSUFFICIENT HISTORY'),
            'documents_examined': int(y.get('documents_examined') or 0),
            'documents_retained': int(y.get('documents_retained') or 0),
            'story_status': y.get('story_status', 'NOT ASSESSED'),
            'state': s.get('state'),
        })
    runs = history.get('runs', [])
    runs.append({'timestamp_utc': datetime.now(timezone.utc).isoformat(), 'mode': mode, 'sources': sources})
    history = {'schema_version': SCHEMA_VERSION, 'runs': runs[-MAX_RUNS:]}
    _save(path, history)
    return history


def learning_summary(statuses):
    rows = [s.get('source_learning') or {} for s in statuses]
    return {
        'sources_planned': len(rows),
        'expanded': sum((r.get('document_budget') or DEFAULT_BUDGET) > DEFAULT_BUDGET for r in rows),
        'baseline': sum((r.get('document_budget') or DEFAULT_BUDGET) == DEFAULT_BUDGET for r in rows),
        'probed': sum((r.get('document_budget') or DEFAULT_BUDGET) < DEFAULT_BUDGET for r in rows),
        'rule': 'Learning reallocates child-document depth only. Every registered source well remains eligible and is still visited.',
    }
