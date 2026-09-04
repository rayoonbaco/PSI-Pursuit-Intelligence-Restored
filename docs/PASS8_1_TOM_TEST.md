# PASS 8.1 — TOM Test + Human Intelligence Layer

## Purpose
Pass 8.1 is a restraint and alignment pass. It does not add a new research feature. It makes the current product harder to drift away from Tom Carey's actual V1 request.

## Human Intelligence Director
Permanent rule:

> Tom gets five stories. The AI can read five million documents.

The Human Intelligence Director owns what appears on the primary decision surface. Research depth is allowed to grow underneath, but visible complexity must earn its place by changing a decision.

## Primary-screen changes
- Removed the four large KPI cards.
- Replaced them with one quiet status strip.
- Increased type size and breathing room in the five early-opportunity rows.
- Limited the primary Emerging Opportunity Board to five stories.
- Limited the secondary Published Procurement Watch to three rows.
- Preserved PSI Brain, public evidence, source health, timelines and scoring as drill-down information rather than required reading.

## Permanent strategic rails
The machine must preserve these constraints unless Tom explicitly changes them:
1. Illinois only.
2. Early need is more valuable than a published RFP.
3. Use the public-owner types Tom named.
4. Target under $100M.
5. Design-Build and performance contracting are strategic advantages.
6. Procurement openness matters.
7. Embedded competitors reduce attractiveness.
8. V1 success means five credible early opportunities per week.
9. Human Go/No-Go remains authoritative.

## Smoke-test gate
`tests/tom_smoke_test.py` runs before the local app launches from `RUN_PASS8_1.bat`.

It checks technical behavior, strategic alignment and 13 TOM tests. A failed check prevents the launcher from proceeding.

Automated tests are deliberately not treated as a substitute for visual judgment. Readability, visual balance and the question "Would Tom call somebody because of this?" remain human review gates.

## The 13 TOM tests
1. 10-second comprehension.
2. 30-second decision.
3. Call test.
4. No-scroll/content-budget proxy.
5. Clutter test.
6. Evidence test.
7. Early-enough test.
8. Competitive-openness test.
9. PSI-specific test.
10. Tom-language test.
11. Five-per-week test.
12. Skeptic test.
13. So-what test.

## Stop rule
Pass 8.1 is successful if the product is simpler to consume while all important intelligence remains inspectable. Do not add another visible module merely because the engine can produce it.
