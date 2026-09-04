import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app

checks = []

def ok(name, condition):
    checks.append(bool(condition))
    print(f"[{'PASS' if condition else 'FAIL'}] {name}")

js = open(os.path.join(ROOT, 'web', 'app.js'), encoding='utf-8').read()
html = open(os.path.join(ROOT, 'web', 'index.html'), encoding='utf-8').read()
detail = open(os.path.join(ROOT, 'web', 'detail.js'), encoding='utf-8').read()
profile = open(os.path.join(ROOT, 'config', 'tom_judgment_profile.json'), encoding='utf-8').read()
sources = open(os.path.join(ROOT, 'data', 'signal_sources', 'source_registry.json'), encoding='utf-8').read()
payload = app.build_payload()

ok('Tom Carey pass identity is active', payload.get('pass_label') == 'Pass 24.3.2 — Tom Carey Zero-Noise Surface / Tom Release Candidate 4.2.2')
ok('Homepage asks Tom-sized operating questions', 'what is real, where money is moving, and what to do next' in html)
ok('Board status says opportunities, not retained records', 'OPPORTUNITIES' in js and 'shown ·' not in js and 'retained`' not in js)
ok('Network machinery is absent from the executive status rail', 'Network:' not in js)
ok('Visible evidence language is plain', 'LIVE PUBLIC RECORD' in js and 'SOURCE' in js and 'REVIEWED' in js)
ok('Unknown money does not occupy the opening board', "?'PUBLIC RECORD SIGNAL':money.state" in js)
ok('Zero movement does not occupy the header', 'mem.has_baseline&&movementCount>0' in js)
ok('Quick brief starts with facts', 'WHAT WE KNOW' in js)
ok('Quick brief makes money explicit', '<b>MONEY</b>' in js)
ok('Quick brief gives Tom a move', 'YOUR MOVE' in js)
ok('Quick brief gives Tom a question to ask', 'ASK THIS' in js and 'tomQuestion(o)' in js)
ok('Audit vocabulary is removed from the quick brief', 'STORY INTEGRITY</b>' not in js and 'TIME DECISION</b>' not in js and 'DECISION COVERAGE ${' not in js)
ok('Full decision brief remains available', 'OPEN DECISION BRIEF' in js)
ok('Unknowns and guardrails remain collapsed on detail', '<details class="evidence-tools">' in detail)
ok('Execution money remains Tom\'s primary call trigger', 'Credible money dedicated or visibly moving toward execution' in profile)
ok('K-12 source coverage remains explicit', '"entity_type": "K-12"' in sources)
ok('Aviation source coverage remains explicit', '"source_family": "aviation_capital"' in sources)
ok('Pace source coverage remains explicit', 'Pace Suburban Bus' in sources)
ok('Bill X-Ray remains a visible before-call control', 'BEFORE YOU CALL · BILL X-RAY' in detail)
ok('Bill X-Ray remains non-scoring', all(not (o.get('bill_xray_lens') or {}).get('scoring_effect') for o in payload.get('early_signals', [])))

print(f"\nRC4.2 TOM CAREY OPERATING SURFACE: {sum(checks)}/{len(checks)} PASS")
raise SystemExit(0 if all(checks) else 1)
