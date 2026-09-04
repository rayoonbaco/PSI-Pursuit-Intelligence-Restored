from __future__ import annotations
from dataclasses import dataclass
from urllib.parse import urlparse

@dataclass(frozen=True)
class AccessDisposition:
    state: str
    next_step: str
    retryable: bool = False

# Production rule: classify access failure; never defeat access controls.
def classify_access(status=None, content_type='', error=''):
    e=(error or '').lower(); ct=(content_type or '').lower()
    if status in (401,403): return AccessDisposition('BLOCKED','Seek an alternate public/official source; do not bypass access controls.')
    if status==429: return AccessDisposition('RATE LIMITED','Back off and retry later; seek alternate official evidence in parallel.',True)
    if status and 300<=status<400: return AccessDisposition('REDIRECT','Follow normal HTTP redirects only.',True)
    if status and status>=500: return AccessDisposition('SOURCE ERROR','Retry once later; seek corroborating public source.',True)
    if 'timed out' in e or 'timeout' in e: return AccessDisposition('TIMEOUT','Retry with bounded timeout; seek alternate public source.',True)
    if 'certificate' in e or 'ssl' in e: return AccessDisposition('TLS ERROR','Report the TLS failure; do not disable certificate verification.')
    if 'pdf' in ct: return AccessDisposition('PUBLIC PDF','Extract public document text and retain the source URL.')
    if 'html' in ct or 'text' in ct: return AccessDisposition('READABLE','Parse visible public text and retain provenance.')
    return AccessDisposition('UNSUPPORTED','Record the source and seek a readable public representation.')

def fallback_plan(url, disposition):
    host=urlparse(url).netloc or 'source'
    return {'source':host,'state':disposition.state,'actions':[disposition.next_step,'Check the same owner/agency domain for agendas, packets, minutes, budgets, capital plans, attachments or procurement archives.','Use a secondary public source only as a lead; authoritative evidence remains preferred.'],'guardrail':'No login bypass, CAPTCHA circumvention, paywall bypass, anti-bot evasion, or access-control circumvention.'}
