# System Architecture (Mermaid)

```mermaid
flowchart LR
    subgraph Adapters
        PLC[PLC Shadow Adapter]
        SYN[Synthetic Generators]
    end

    subgraph Core
        STATE[State Builder]
        ENV[RL Env]
        SOLVER[LNS Planner]
        ANY[Anytime Planner]
        VALID[Validator]
        SCORE[Scoring Engine]
        CACHE[Plan Cache]
    end

    subgraph Signals
        TSP[TSP Distance Cache]
        TERM[Terminal Selector]
        DWELL[Dwell Models]
        HOS[HOS Site Hours]
        SCEN[Scenario Factory]
    end

    subgraph UI_API
        API[FastAPI]
        APPROVE[Approvals API]
        METRICS[Metrics Export]
        DASH[Dashboard]
    end

    SYN --> STATE
    PLC --> STATE
    STATE --> ENV
    ENV --> SOLVER
    SOLVER --> ANY
    TERM --> SOLVER
    DWELL --> SOLVER
    TSP --> SOLVER
    SCEN --> ENV
    SOLVER --> VALID
    SOLVER --> SCORE
    SOLVER --> CACHE
    VALID --> SCORE
    SCORE --> API
    API --> APPROVE
    API --> METRICS
    API --> DASH
    API --> PLC
```
