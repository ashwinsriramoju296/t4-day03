# Piece 7 Deployment Plan: DEPOSITDESK

- **Name:** DEPOSITDESK
- **Track / Piece:** Track 4 (FDAIPM), Day 3 (2026-12-22), Piece 7
- **Archetype client:** EU hotel operator (reservations and revenue desk)
- **Industry:** Hotel
- **Country:** EU
- **Current stack:** PMS reservation export, channel manager, spreadsheet deposit report
- **Dataset used:** Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. Repo slice: first 30 real rows (`data/hotel_slice.csv`). Full file read during build: 119,390 rows, 37.0% cancel rate.
- **AI deployed:** Smoothed naive-Bayes cancellation scorecard (`t4d3/depositdesk.py`) returning band, advisory decision, and top drivers; JSON store write-back.

## Pain
Deposit policy is set per rate plan and not per booking. The reservations desk confirms every booking the same way and sees risky long-lead agency bookings only after they cancel. The revenue desk wants a ranked, written advisory before the deposit waiver deadline.

## Integration approach
Embedded Python module and CLI (`t4d3/cli.py`). The bookings export sends one JSON record; the module returns band, advisory decision, and top drivers, then appends the decision to the JSON store (`t4d3/store.py`) with an event id and UTC timestamp. Decisions are advisory only; the desk keeps the final call.

## Before / after workflow
Before: agent opens the booking, applies the rate-plan rule, confirms or waives deposit without a reason record. After: the desk sends the booking record, the module stores band and reasons, and the agent works HIGH value bookings first with a written advisory to reconfirm or require deposit.

## ROI formula (formula only; assumptions labelled)
`annual_protected_nights = flagged_bookings_per_month * share_converted_to_deposit * months_per_year`
`annual_value_eur = annual_protected_nights * average_room_night_value_eur`
Assumptions, all to be supplied by the operator: flagged_bookings_per_month, share_converted_to_deposit (between 0 and 1), months_per_year, average_room_night_value_eur. No client figure is claimed.

## Pricing (EUR)
Proposed list price: **EUR 3,400** one-time setup and PMS export mapping; **EUR 620 per month** per property portfolio; **EUR 0.08 per scored booking** above 10,000 bookings per month.

## Next department to expand
Groups and events reservations (same booking record, group deposit policy).

## Deployment plan text
DEPOSITDESK is deployed as an embedded advisory service at the EU hotel operator's reservations desk. Week 1 maps the PMS fields and runs shadow mode beside the rate-plan rule. Week 2 enables JSON store write-back so every HIGH band carries reasons and a timestamp. Week 3 adds a HIGH-first desk list sorted by value and a sample agreement check with agents. Go-live requires the revenue manager to confirm that no booking is refused or repriced automatically and that every advisory is stored.

## Thinking skills (5)
Economic, Probabilistic, Systems, Decision, Sequential.

## Key insight
A hotel revenue desk adopts an advisory deposit tool when each high-risk booking carries stored reasons and value at stake, so the JSON decision record is the product.

## Decision
Deploy as an advisory-only scorecard that writes every band, reason, and action to the JSON store and leaves deposit policy with the revenue manager.

## Risk killed
The risk of an unauditable deposit override is killed by persisting the decision, its drivers, and a UTC timestamp for every booking before the agent acts.

## Status
PASS. Module and 20 tests run on the real 30-row Hotel Booking Demand slice; JSON store write verified by unit test. Hosted live link BLOCKED-TOOL.
