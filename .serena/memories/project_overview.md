# AEON Signal Lab - Project Overview

## Purpose
AEON Signal Lab is a **fuel logistics optimization system** that combines Deep Reinforcement Learning (DRL) with signal-driven optimization for multi-vehicle route planning (VRP). The system handles multi-load/multi-drop/multi-compartment scenarios with real-time reoptimization, specifically designed to integrate with German PLC (Programmable Logic Controller) systems.

## Tech Stack
- **Language**: Python 3.x
- **Core Libraries**: 
  - NumPy, Pandas, SciPy for data processing
  - PyTorch for Deep Reinforcement Learning
  - PyYAML for configuration management
  - FastAPI for REST API server
  - SQLite for data persistence
- **Testing**: pytest
- **Architecture**: Plugin-based adapter pattern with Protocol interfaces

## Core Architecture Pattern
The system follows a **State-First Design** with immutable transformations:

```
Raw Data → Adapters → UniversalLogisticsState → Solver → Plan → Validator → Scorer → Operations
```

Key architectural principles:
- **Single Source of Truth**: UniversalLogisticsState as canonical representation
- **Plugin Pattern**: Adapters implement Protocol interface for extensibility
- **Immutable Transformations**: Data flows through pipeline without mutation
- **Extras Bag**: Forward-compatible extension mechanism for new fields

## Key Components
1. **State Management** (`state/`): UniversalLogisticsState schema with vehicles, drivers, terminals, tasks, tanks
2. **Adapter Layer** (`adapters/`): Plugin pattern for data source integration
3. **Solver Engine** (`solver/`): AnytimePlanner (greedy) + LNSPlanner (Large Neighborhood Search) 
4. **Validation & Scoring** (`validator/`, `scoring/`): Constraint checking and multi-objective evaluation
5. **Operations Layer** (`ops/`): SQLite persistence, approvals workflow, shadow PLC integration
6. **Signal Generation** (`signals/`): Synthetic data generators for simulation and testing

## Current PLC Integration
- **PLCShadowLocal**: Reads from JSON/CSV files for local development
- **PLCShadow**: Connects to external PLC systems (shadow mode)
- **Format Mapping**: Handles German PLC → English schema translation
- **Diff Analysis**: Compares AEON plans against legacy system KPIs