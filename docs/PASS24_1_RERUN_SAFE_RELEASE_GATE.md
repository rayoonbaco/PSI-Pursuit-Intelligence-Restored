# Pass 24.1 — Rerun-Safe Release Gate

The RC3 product correctly retains legitimate live-hunt stories while showing Tom only five. The inherited release-package gate incorrectly required the retained set to equal five and treated every retained hunter story as contamination. That made a second launch fail after a successful first hunt.

RC3.1 tests the real requirements instead:

- the executive board renders at most five stories;
- retained live stories may exceed five;
- every retained hunter story must have cleared physical semantic truth;
- test and fixture records remain prohibited;
- repeated `.bat` launches are valid.

No evidence, score, ranking, funding, Bill X-Ray, or opportunity logic changed.
