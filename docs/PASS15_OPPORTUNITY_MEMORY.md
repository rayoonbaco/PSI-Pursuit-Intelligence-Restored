# Pass 15 — Opportunity Memory + Change Detection

## Doctrine
PSI should not rediscover Illinois from scratch every Monday. It should remember the last retained opportunity state and tell Tom only what changed enough to affect a pursuit decision.

## What is remembered
For each active story: owner, title, source, REAL OPPORTUNITY score, recommendation, funding state, evidence depth, and causal-integrity verdict. The history is local and bounded to the most recent 26 Hunt Illinois runs.

## Change rules
A story is NEW when it did not exist in the prior retained set. It is CHANGED when recommendation, funding, evidence depth, causal status, title, or REAL OPPORTUNITY score by at least 0.3 changes. Otherwise it is QUIET. A prior story that no longer survives the active evidence gates is DROPPED and stays off Tom's board.

## Human surface
The primary board gets only a small NEW or CHANGED marker. OPEN BRIEF adds one WHAT CHANGED sentence. Quiet stories receive no extra visual clutter. The status rail reports the number of changed/new stories after a hunt.

## Guardrails
Memory never strengthens evidence, rescues a rejected story, or changes the score by itself. It observes decisions; it does not manufacture them. Cold Start Trial does not write to operational memory.
