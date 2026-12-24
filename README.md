# t4-day03: Track 4, Day 3 (2026-12-22) (FDAIPM)

Day 3 catch-up. Three simulated client deployments for three industries and three countries: Hotel (EU), Aircraft MRO (Kuwait), Retail (Monaco). No archetype+industry+country combination repeats an earlier deployment.

| Piece | Deployment | Archetype client (simulated) | Industry | Country | Dataset | Prototype |
|---|---|---|---|---|---|---|
| 7 | DEPOSITDESK | EU hotel operator | Hotel | EU | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns | `t4d3/depositdesk.py` |
| 8 | MROLEDGER | Kuwait aircraft MRO provider | Aircraft MRO | Kuwait | NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008 | `t4d3/mroledger.py` |
| 9 | BOUTIQUEFLOW | Monaco retail group | Retail | Monaco | none (rules; synthetic fixture) | `t4d3/boutiqueflow.py` |

Deployment plans: `day03/piece7_depositdesk_deployment_plan.md`, `day03/piece8_mroledger_deployment_plan.md`, `day03/piece9_boutiqueflow_deployment_plan.md`.

## What is real and what is not
- No real client is named. Every deployment is labelled simulated and every archetype is sector-only.
- DEPOSITDESK uses the real Kaggle Hotel Booking Demand dataset; `data/hotel_slice.csv` is the first 30 real rows from it, all Resort Hotel.
- MROLEDGER uses the real NASA C-MAPSS train_FD001 data; `data/cmapss_slice.csv` is the first 30 real rows from it (engine 1, cycles 1-30). It reports a condition index, not a remaining-useful-life claim.
- BOUTIQUEFLOW uses no dataset. It is a deterministic rule service; its test input is a synthetic fixture marked `"synthetic": true`.
- ROI is a formula only. Assumptions are named inputs, not claimed client numbers. No client figure appears here.
- Prices are proposed list prices for these deployment plans, not observed market prices.

## Layout
```
t4d3/__init__.py
t4d3/store.py          JSON decision store (atomic append, event ids, UTC time)
t4d3/depositdesk.py    DEPOSITDESK (EU hotel operator, real Hotel slice)
t4d3/mroledger.py      MROLEDGER (Kuwait aircraft MRO provider, real C-MAPSS slice)
t4d3/boutiqueflow.py   BOUTIQUEFLOW (Monaco retail group, rules)
t4d3/cli.py            CLI: depositdesk, mroledger, boutiqueflow, roi
tests/                 unittest suite (20 tests) + synthetic fixture
data/                  real dataset slices + MANIFEST.md
scripts/fetch_datasets.py  rebuild slices from public sources
day03/                 one deployment plan per deployment
```

## Run
```
cd t4-day03
python3 -m unittest discover -s tests -t . -v
python3 -m t4d3.cli depositdesk --data data/hotel_slice.csv --record '{"booking_ref":"SYN-1","market_segment":"Online TA","deposit_type":"No Deposit","customer_type":"Transient","lead_time":200,"total_of_special_requests":0,"previous_cancellations":0}' --store data/decisions.json
python3 -m t4d3.cli mroledger --data data/cmapss_slice.csv --record '{"unit":1,"cycle":1,"s2":641.82,"s3":1589.70,"s4":1400.60,"s7":554.36,"s11":47.47,"s12":521.66,"s14":8138.62}' --store data/decisions.json
python3 -m t4d3.cli boutiqueflow --record @tests/fixtures/boutiqueflow_synthetic.json --store data/decisions.json
python3 -m t4d3.cli roi depositdesk --assumptions '{"flagged_bookings_per_month":40,"share_converted_to_deposit":0.25,"months_per_year":12,"average_room_night_value_eur":180}'
```
Python 3.12, standard library only. No install step.

## Test result (real output, run 2026-12-24)
```
$ python3 -m unittest discover -s tests -t . 
Ran 20 tests in 0.024s

OK
```

## Hosted live link
BLOCKED-TOOL: no hosting provider or deploy credential is available in this run, so no live hosted link exists. The repo is the working artifact: `https://github.com/ashwinsriramoju296/t4-day03`. Each deployment runs as a service module and CLI that takes one client record and writes the decision back to a JSON store.

## Full-data checks run during build (not committed)
- Hotel Booking Demand: 119,390 rows, 44,224 cancelled, 37.0% cancel. Resort Hotel 40,060 rows, 27.8% cancel. Non Refund rows 14,494 of 14,587 cancelled (99.4%, source-file quirk).
- NASA C-MAPSS train_FD001: 20,631 rows, 100 engines, 26 columns, cycle length 128 to 362. Repo slice: 30 rows, engine 1 cycles 1-30.

## BLOCKED-TOOL
- Hosted live link: no hosting provider or deploy credential in this run.
