# DockCast Architecture

## Status

Bootstrap only. This document will be updated as components are implemented.

## v0.1 architecture constraint

DockCast will use one repository and one modular Python backend rather than separate deployable microservices. Responsibilities are separated into ingestion, ML, persistence, services, and API modules.

## Planned core data flow

```text
Historical trip CSVs -> preprocessing/aggregation -> feature table -> model training
                                                            |
                                                  saved model + metrics

Live GBFS -> adapter/poller -> PostgreSQL live snapshots -> forecast service -> FastAPI -> React/TS UI
                                      |                         ^
                                      +------ latest state -----+
```

## Deferred architecture

Redis, Kafka, cloud deployment, and dedicated metrics infrastructure remain optional until the Must Ship path works end to end.
