# Aeon Signal Lab

**Status: Work in Progress**

A fuel logistics optimization system that combines Deep Reinforcement Learning (DRL) with signal-driven optimization for multi-vehicle route planning (VRP). The system handles multi-load/multi-drop/multi-compartment scenarios with real-time reoptimization.

## Overview

This project implements an advanced logistics optimization platform designed to:
- Optimize fuel delivery routes across multiple vehicles and terminals
- Handle complex constraints including time windows, vehicle capacities, and driver hours of service
- Provide real-time reoptimization based on changing conditions
- Integrate with existing PLC (Programmable Logic Controller) systems

## Architecture

The system follows a modular architecture with clear separation of concerns:

- **State Management**: Unified logistics state representation
- **Adapter Layer**: Plugin-based data source integration
- **Solver Engine**: Multiple optimization algorithms including Large Neighborhood Search
- **Validation & Scoring**: Multi-objective optimization with configurable weights
- **Operations Layer**: Plan persistence, approval workflows, and audit trails
- **Signal Generation**: Synthetic data generation for testing and simulation

## Key Features

- Multi-vehicle route optimization with compartment allocation
- Time window and capacity constraint handling
- Driver hours of service (HOS) compliance
- Real-time plan adaptation and reoptimization
- Integration with legacy PLC systems
- Configurable multi-objective scoring
- Comprehensive validation and constraint checking

## Installation

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```bash
# Start the API server
export AEO_API_KEY=dev-key
uvicorn ui.app:app --reload

# Run tests
pytest -q

# Generate an optimized plan from PLC data
python scripts/load_plc_local.py --base path/to/data_dir
```

## Project Status

This project is actively under development. Core functionality is being implemented and tested. APIs and interfaces may change as the system evolves.

### Current Focus Areas
- Core optimization algorithms
- PLC system integration
- API development and testing
- Performance optimization
- Documentation and examples

## Contributing

As this project is in active development, please check with maintainers before submitting pull requests.

## License

To be determined.

## Contact

For questions or more information about this project, please open an issue in the repository.