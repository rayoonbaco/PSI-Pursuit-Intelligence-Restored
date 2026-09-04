# Pass 18.1.2 — Connection Resilience + Audit Truthfulness

Purpose: remove false production alarms without hiding real failures.

- Normal client disconnects (`BrokenPipeError`, `ConnectionAbortedError`, `ConnectionResetError`) are handled at the response boundary and logged compactly as `[client-disconnect]`; they do not become fabricated HTTP 500 application errors.
- Deep Dive exceptions inside the application still return a real 500 and remain release failures.
- The browser audit no longer clicks Deep Dive and immediately navigates away. It waits for a completed result or explicit error, with a bounded timeout.
- The headless interaction audit checks a real UI Deep Dive to completion and checks remaining active Deep Dive endpoints through their actual HTTP contract.
- Audit server logs are inspected for uncaught tracebacks and Deep Dive HTTP 500 responses.
- `/favicon.ico` returns 204 so the browser does not create meaningless 404 noise.
- No evidence, qualification, funding, regulatory, scoring, source-learning, or human Go/No-Go rule is weakened by this pass.

Release rule: no uncaught traceback, no false Deep Dive 500, and no Deep Dive reported WORKING merely because its waiting message appeared. Human Go/No-Go remains authoritative.
