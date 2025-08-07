# Generator Manager Architecture

```mermaid
flowchart TB
    subgraph Manager
        GM[Generator Manager]
        CFG[Config Store]
        RNG[RNG and Samplers]
        DISC[Discovery]
    end

    subgraph Providers
        G1[Orders Generator]
        G2[Tanks Generator]
        G3[Vehicles Generator]
        GX[Future Generators]
    end

    GM --> CFG
    GM --> RNG
    GM --> DISC
    DISC --> G1
    DISC --> G2
    DISC --> G3
    RNG --> G1
    RNG --> G2
    RNG --> G3
    CFG --> G1
    CFG --> G2
    CFG --> G3

    G1 --> GM
    G2 --> GM
    G3 --> GM

    GM --> STATE[State Patch]
```

Overview
- Generator Manager owns config discovery rng and scheduling
- Providers declare name capabilities default_config and implement sample
- Manager calls sample with unified context and merges patches into a state patch
- Endpoints expose list and configure operations

Capabilities offered by Generator Manager
- RNG cores uniform normal lognormal poisson exponential beta reproducible seeds per run and per generator
- Timebase step t in minutes or seconds wallclock or simulated cadence control
- Geo samplers lat lon boxes clusters haversine jitter depot centric rings
- Identity ids names addresses phones emails license plates skus
- Domain products grades compartments tank sizes terminal queues hos windows
- Windows time window builders hard soft with slack distributions
- Correlated draws multivariate normals copulas for demand and weather
- Discrete events outages storms traffic spikes with duration distributions
- Noise models missing fields rounding sensor jitter clock skew
- Mixers merge patches ensure referential integrity constraints precheck

RNG types and usage
- Global seed S0 sets run reproducibility
- Per generator seed Si derived from S0 and name for independent streams
- PRNGs pcg64 default numpy generator for vectorized draws
- Distributions factory methods gm rand uniform a b n gm rand normal mu sigma gm rand poisson lam
- Stochastic time series ar1 and seasonal components for demand and traffic
- Repro scopes with gm scope genname t ensures same draws per t and provider if config unchanged

```mermaid
flowchart TB
    subgraph Manager
        GM[Generator Manager]
        CFG[Config Store]
        RNG[RNG and Samplers]
        TB[Timebase]
        DISC[Discovery]
    end

    subgraph Providers
        G1[Orders Generator]
        G2[Tanks Generator]
        G3[Vehicles Generator]
        GX[Future Generators]
    end

    GM --> CFG
    GM --> RNG
    GM --> TB
    GM --> DISC
    DISC --> G1
    DISC --> G2
    DISC --> G3
    RNG --> G1
    RNG --> G2
    RNG --> G3
    CFG --> G1
    CFG --> G2
    CFG --> G3
    TB --> G1
    TB --> G2
    TB --> G3

    G1 --> GM
    G2 --> GM
    G3 --> GM

    GM --> STATE[State Patch]
```

```mermaid
flowchart TB
    subgraph RNG_Subsystem
        SEED[Seed Manager]
        DIST[Distributions]
        GEO[Geo Samplers]
        IDGEN[Identity Samplers]
    end

    SEED --> DIST
    SEED --> GEO
    SEED --> IDGEN
    DIST --> OUT1[Random Draws]
    GEO --> OUT2[Geo Points]
    IDGEN --> OUT3[Identity Values]
```
