# Suggested Commands for AEON Signal Lab

## Environment Setup
```bash
# Create and activate virtual environment
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Activate existing environment
source .venv/bin/activate
```

## Testing
```bash
# Run all tests
pytest -q

# Run specific test categories
pytest tests/test_e2e_smoke.py -v                    # End-to-end pipeline tests
pytest tests/test_lns_acceptance.py -v               # LNS algorithm validation
pytest -k "lns" -v                                   # LNS-related tests
pytest -k "multi_vehicle" -v                        # Multi-vehicle scenarios
pytest tests/test_shadow_diff.py -v                 # Shadow PLC comparison tests
```

## API Server
```bash
# Start development server
export AEO_API_KEY=dev-key
uvicorn ui.app:app --reload

# Access dashboard at http://localhost:8000/dashboard
# API endpoints require X-API-Key: dev-key header
```

## Training & Planning
```bash
# Train RL agent
python -m agent.train configs/baseline.yaml

# Load PLC data and generate plan
python scripts/load_plc_local.py --base path/to/data_dir
# Expects data files: orders|tanks|vehicles|drivers|terminals.(json|csv)
```

## Key API Endpoints
- `POST /plan` - Generate optimized routes from current state
- `POST /kpis` - Compute plan performance metrics  
- `POST /approve` - Submit plans for dispatcher approval
- `GET /dashboard` - Web dashboard interface

## Development Workflow
1. Write tests first (inline dictionaries for UniversalLogisticsState)
2. Run `pytest -q` before committing
3. Use `pytest -k "pattern"` to run specific test subsets
4. Test API with `AEO_API_KEY=dev-key` environment variable

## File Structure Navigation
- `adapters/` - Data source integrations (PLC, file-based)
- `solver/` - Optimization algorithms (LNS, anytime planning)
- `validator/` - Constraint validation rules
- `scoring/` - Multi-objective evaluation functions
- `ops/` - Operations layer (persistence, approvals, shadow PLC)
- `signals/` - Synthetic data generators for testing
- `tests/` - Comprehensive test suite with E2E and component tests
- `configs/` - YAML configuration files for objectives and constraints