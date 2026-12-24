# Piece 8 Deployment Plan: MROLEDGER

- **Name:** MROLEDGER
- **Track / Piece:** Track 4 (FDAIPM), Day 3 (2026-12-22), Piece 8
- **Archetype client:** Kuwait aircraft MRO provider (engine shop-slot planner)
- **Industry:** Aircraft MRO
- **Country:** Kuwait
- **Current stack:** Sensor snapshot spreadsheet, shop-slot planning board, email approvals
- **Dataset used:** NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008. Repo slice: first 30 rows of train_FD001.txt, engine 1 cycles 1-30 (`data/cmapss_slice.csv`). Full train_FD001 read during build: 20,631 rows, 100 engines, 26 columns.
- **AI deployed:** Deterministic sensor-deviation condition index (`t4d3/mroledger.py`) with band and shop-slot decision; JSON store write-back; explicitly not a remaining-useful-life claim.

## Pain
The shop-slot planner sees engine sensor snapshots and a planning board with no simple condition band. Engines without margin reserve shop slots late while healthy engines hold slots they do not need. The planner wants a written condition band and shop decision per snapshot.

## Integration approach
Embedded Python module and CLI. The planner sends one engine snapshot JSON record; the module compares seven sensors to a median/MAD reference from the training slice, returns band, decision, top deviating sensors, and appends the decision to the JSON store with an event id and UTC timestamp.

## Before / after workflow
Before: planner scans sensor columns and emails the shop lead. After: planner submits the snapshot, the module stores band, decision, and top sensors, and the shop lead works CRITICAL requests first with a stored reason trail for handover.

## ROI formula (formula only; assumptions labelled)
`annual_value_kwd = inspection_planning_hours_saved_per_week * weeks_per_year * loaded_hourly_cost_kwd`
Assumptions, all to be supplied by the MRO provider: inspection_planning_hours_saved_per_week, weeks_per_year, loaded_hourly_cost_kwd. No client figure is claimed.

## Pricing (KWD)
Proposed list price: **KWD 3,100** one-time setup and reference calibration; **KWD 680 per month** per engine family; **KWD 2.5 per evaluated snapshot** above 5,000 snapshots per month.

## Next department to expand
Component repair shop (same engine record, workscope and parts planning).

## Deployment plan text
MROLEDGER is deployed as an embedded condition-triage service at the Kuwait aircraft MRO provider's shop-slot desk. Week 1 builds the sensor reference from the provider's own healthy engine history and runs shadow mode against the planning board. Week 2 enables JSON store write-back so every CRITICAL and WATCH band carries reasons. Week 3 adds a CRITICAL-first daily list and an outcome check after each shop visit. Go-live requires the shop lead to confirm that no slot is reserved automatically and that no remaining-useful-life claim is shown to planners.

## Thinking skills (5)
Safety, Constraint, Systems, Decision, Probabilistic.

## Key insight
A shop-slot desk needs a transparent deviation band and a stored reason per snapshot more than an exact life prediction it cannot audit.

## Decision
Deploy a seven-sensor deviation index that writes band, decision, and top sensors to the JSON store and refuses to claim remaining useful life.

## Risk killed
The risk of planners trusting an unauditable life number is killed by a deterministic median/MAD reference and a fixed non-RUL note inside every stored decision.

## Status
PASS. Module and 20 tests run on the real 30-row C-MAPSS train_FD001 slice; JSON store write verified by unit test. Hosted live link BLOCKED-TOOL.
