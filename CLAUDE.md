# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Common Development Commands

### Setup & Environment
```bash
# Create virtual environment and install dependencies
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Activate existing environment
source .venv/bin/activate
```

### Testing
```bash
# Run all tests
pytest -q

# Run specific test file
pytest tests/test_e2e_smoke.py -v

# Run tests matching pattern
pytest -k "lns" -v
```

### API Server
```bash
# Start development server
export AEO_API_KEY=dev-key
uvicorn ui.app:app --reload

# Access dashboard
# GET http://localhost:8000/dashboard
# API endpoints require X-API-Key header
```

### Training & Planning
```bash
# Train RL agent
python -m agent.train configs/baseline.yaml

# Load PLC data and generate plan
python scripts/load_plc_local.py --base path/to/data_dir
# Expects: orders|tanks|vehicles|drivers|terminals.(json|csv)
```

## Architecture Overview

This is a **fuel logistics optimization system** that combines Deep Reinforcement Learning (DRL) with signal-driven optimization for multi-vehicle route planning (VRP). The system handles multi-load/multi-drop/multi-compartment scenarios with real-time reoptimization.

### Core Data Flow
```
Raw Data → Adapters → UniversalLogisticsState → Solver → Plan → Validator → Scorer → Operations
```

### Key Components

#### State Management (`state/`)
- **UniversalLogisticsState**: Central schema defining vehicles, drivers, terminals, tasks, tanks
- **State Builder**: Transforms raw data into normalized state with validation
- **Stochastic Models**: Drive time/dwell time distributions with uncertainty

#### Adapter Layer (`adapters/`)
- **Plugin Pattern**: `Adapter.fetch() -> Dict[str, List[Dict]]`
- **PLCShadowLocal/PLCShadow**: External logistics system integration
- **State Builder**: Raw data → UniversalLogisticsState transformation
- **Format Mapping**: Handles German PLC → English schema translation

#### Solver Engine (`solver/`)
- **AnytimePlanner**: Greedy baseline with terminal selection and time windows
- **LNSPlanner**: Large Neighborhood Search with destroy/repair operators
- **Operators**: Relocate, swap, 2-opt route improvements
- **Compartment Allocator**: Vehicle loading optimization

#### Validation & Scoring (`validator/`, `scoring/`)
- **Constraint Validation**: Time windows, HOS compliance, capacity, product compatibility
- **Multi-Objective Scoring**: Service level, empty miles, margin, stockout risk, time slack
- **YAML Configuration**: Configurable objective weights in `configs/objectives.yaml`

#### Operations Layer (`ops/`)
- **Store**: SQLite persistence for plans and metrics
- **Approvals**: Draft → approved/rejected workflow with audit trail
- **Shadow PLC**: Legacy system integration and performance comparison
- **Plan Cache**: Warm starts for anytime optimization

#### Signal Generation (`signals/`)
- **Synthetic Data**: Order, tank, vehicle signal generators for simulation
- **Session Management**: Time-stepped simulation with configurable periods
- **Provider Plugins**: Extensible signal generation system

### Key Patterns

#### Extension Points
- **Scoring Terms**: Add new objectives by implementing scoring functions
- **Constraints**: Plugin validation rules via registry pattern
- **Adapters**: Connect new data sources via Protocol interface
- **Signal Providers**: Generate synthetic data for testing scenarios

#### State-First Design
- **Single Source of Truth**: UniversalLogisticsState as canonical representation
- **Immutable Transformations**: Data flows through pipeline without mutation
- **Extras Bag**: Forward-compatible extension mechanism for new fields

#### Multi-Objective Optimization
- **Weighted Scoring**: Configurable objectives via YAML
- **Domain Isolation**: Separate scoring terms for different business concerns
- **Real-time KPIs**: Continuous metric computation and export

## Testing Strategy

### Test Categories
- **E2E Smoke Tests**: Full pipeline validation (`test_e2e_smoke.py`)
- **Component Tests**: Individual module testing (solver, validator, scoring)
- **Acceptance Tests**: LNS algorithm validation (`test_lns_acceptance.py`)
- **Integration Tests**: Multi-vehicle scenarios, shadow PLC comparison

### Test Data Patterns
Tests use inline dictionaries for `UniversalLogisticsState` with minimal required fields:
- `tasks`: Delivery requests with time windows and locations
- `vehicles`: Fleet with compartment configurations
- `drivers`: Personnel with HOS constraints
- `terminals`: Supply points with operating hours

## Configuration

### YAML Configs (`configs/`)
- **baseline.yaml**: RL training configuration
- **objectives.yaml**: Multi-objective scoring weights
- **constraints.yaml**: Validation rule parameters

### Environment Variables
- `AEO_API_KEY`: Authentication for API endpoints (use "dev-key" for development)

## Data Sources & Integration

### PLC Integration
The system integrates with German PLC (Programmable Logic Controller) systems:
- **Local Mode**: `PLCShadowLocal` reads from JSON/CSV files
- **Shadow Mode**: `PLCShadow` connects to external PLC systems
- **Diff Analysis**: Compares proposed plans against legacy system KPIs

### Expected Data Formats
Data directory should contain:
- `orders.json|csv`: Delivery requests with time windows
- `tanks.json|csv`: Customer storage with burn rates
- `vehicles.json|csv`: Fleet configurations
- `drivers.json|csv`: Personnel with HOS data
- `terminals.json|csv`: Supply points with inventory

## Key Interfaces

### Planning API
- `POST /plan`: Generate optimized routes from current state
- `POST /kpis`: Compute plan performance metrics
- `POST /approve`: Submit plans for dispatcher approval

### Optimization Pipeline
1. **Ingest**: Adapter fetches raw data → State Builder normalizes
2. **Optimize**: LNS solver with anytime improvement (time-bounded)
3. **Validate**: Constraint checking with violation reporting
4. **Score**: Multi-objective evaluation with configurable weights
5. **Store**: Persistence with approval workflow and audit trail