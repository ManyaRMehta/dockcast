# DockCast Model Card

## Status

No trained model yet.

## Planned task

Predict station-level net flow (`arrivals - departures`) over one fixed forecast horizon, then combine that predicted flow with live current station state to project bike/dock availability.

## Evaluation plan

- Chronological train/validation/test split
- Primary metric: MAE
- Secondary metric: RMSE
- Baseline A: zero net flow
- Baseline B: historical seasonal mean by station, time bucket, and weekday/weekend class

Real metrics will be added only after the evaluation pipeline runs.
