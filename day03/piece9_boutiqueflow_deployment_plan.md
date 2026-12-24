# Piece 9 Deployment Plan: BOUTIQUEFLOW

- **Name:** BOUTIQUEFLOW
- **Track / Piece:** Track 4 (FDAIPM), Day 3 (2026-12-22), Piece 9
- **Archetype client:** Monaco retail group (boutique stock and merchandising desk)
- **Industry:** Retail
- **Country:** Monaco
- **Current stack:** POS stock export, spreadsheet stock-cover report, buyer email approvals
- **Dataset used:** none. Deterministic rule service; test input is a synthetic fixture marked `"synthetic": true` (`tests/fixtures/boutiqueflow_synthetic.json`).
- **AI deployed:** Rule-based stock-exception triage (`t4d3/boutiqueflow.py`) returning exception level (RED, AMBER, GREEN) and one action; JSON store write-back.

## Pain
Boutique stock reviews happen weekly in a spreadsheet. Fast-selling lines run short before supplier lead time ends, slow lines sit above 90 days of cover, and peak tourist season safety stock is set by feel. The merchandising desk wants a written exception with one action per SKU and a stored trail.

## Integration approach
Embedded Python module and CLI. The desk sends one SKU record marked `synthetic: true` for the rule-service pilot; the module returns exception level, action, and appends the decision to the JSON store with an event id and UTC timestamp. Live use requires the group's own POS fields under the same schema.

## Before / after workflow
Before: buyer scans the cover report and emails a reorder or markdown note. After: desk submits SKU snapshots, the module stores an exception level and action per SKU, and the buyer works RED items first with reasons on record.

## ROI formula (formula only; assumptions labelled)
`annual_value_eur = stock_review_hours_saved_per_week * weeks_per_year * loaded_hourly_cost_eur`
Assumptions, all to be supplied by the retail group: stock_review_hours_saved_per_week, weeks_per_year, loaded_hourly_cost_eur. No client figure is claimed.

## Pricing (EUR)
Proposed list price: **EUR 2,300** one-time setup and POS field mapping; **EUR 480 per month** per boutique cluster; **EUR 0.25 per triaged SKU record** above 4,000 records per month.

## Next department to expand
Visual merchandising and window planning (same SKU and season record).

## Deployment plan text
BOUTIQUEFLOW is deployed as an embedded stock-exception service at the Monaco retail group's merchandising desk. Week 1 confirms SKU fields and thresholds in shadow mode beside the spreadsheet. Week 2 enables JSON store write-back so every RED and AMBER record has an action and reason trail. Week 3 adds a RED-first review list and a sample agreement check with buyers. Go-live requires the merchandising lead to confirm that no reorder or markdown is placed automatically and that the rule-service pilot records stay marked synthetic until real POS fields are connected.

## Thinking skills (5)
Constraint, Economic, Sequential, Systems, Decision.

## Key insight
A boutique merchandising desk needs one plain exception level and one action per SKU with a stored record, not a full demand-forecast model.

## Decision
Deploy a rule-based exception triage service that stores every level and action in the JSON store and keeps reorder and markdown decisions with the buyer.

## Risk killed
The risk of synthetic demo data being mistaken for client records is killed by a validator that rejects any record not marked `synthetic: true` and by a stored synthetic flag on every decision.

## Status
PASS. Module and 20 tests run on the synthetic fixture; validator rejects non-synthetic records; JSON store write verified by unit test. Hosted live link BLOCKED-TOOL.
