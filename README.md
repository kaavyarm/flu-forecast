# Flu Hospitalization Forecast

[![CI](https://github.com/kaavyarm/flu-forecast/actions/workflows/ci.yml/badge.svg)](https://github.com/kaavyarm/flu-forecast/actions/workflows/ci.yml)

How many people will each state admit to hospital with flu over the next one to four weeks?

**[Open the dashboard](https://kaavyarm.github.io/flu-forecast/)** · **Status: in progress, no forecast yet**

## Working now

- Downloads weekly admissions for all 50 states and the US from the CDC
- Keeps missing reports as missing, never as zero
- Dashboard comparing this season with last, for any state

## Planned

- [ ] Baseline: the same week last season, and last week's value
- [ ] Forecast model trained across all states, 1 to 4 weeks ahead
- [ ] Backtest that moves forward week by week, using only earlier data
- [ ] Prediction ranges, with a check of how often they hold
- [ ] Seasonal analysis in R
- [ ] Slide summary

**How it will be scored:** total error divided by total admissions, compared with the baseline. Plain percentage error (MAPE) breaks down in weeks when a state has few or no cases.

## Run it

Needs Python 3.12 or later, with no other dependencies.

```bash
python fetch_data.py                  # add --offline to use the saved copy
python -m http.server -d docs         # then open http://localhost:8000
```

Tests: `pip install pytest && python -m pytest`

## Data

[Weekly Hospital Respiratory Data](https://data.cdc.gov/d/ua7e-t2fy), CDC National Healthcare Safety Network, public domain. The project uses data from February 2022, when flu reporting became required. Reporting was voluntary from May through October 2024, so those weeks may be too low.
