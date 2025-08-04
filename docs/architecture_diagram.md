# System Architecture (Mermaid)

```mermaid
flowchart LR
    subgraph Adapters
        PLC[PLC Shadow Adapter]
    end

    subgraph Core
        STATE[State Builder]
        SOLVER[LNS Planner\nAnytime Planner]
        VALID[Validator]
        SCORE[Scoring Engine]
        CACHE[Plan Cache]
    end

    subgraph Signals
        TSP[TSP/Distance Cache]
        TERM[Terminal Selector\nDwell Models]
        HOS[HOS/Site Hours]
    end

    subgraph UI/API
        API[FastAPI]
        APPROVE[Approvals API]
        METRICS[Metrics Export]
    end

    PLC -->|jobs/orders/tanks/vehicles/drivers| STATE
    STATE --> SOLVER
    TERM --> SOLVER
    TSP --> SOLVER
    SOLVER --> VALID
    SOLVER --> SCORE
    SOLVER --> CACHE
    VALID --> SCORE
    SCORE --> API
    API --> APPROVE
    API --> METRICS
    API -->|diff| PLC
```
