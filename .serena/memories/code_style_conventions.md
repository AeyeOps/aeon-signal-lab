# Code Style & Conventions for AEON Signal Lab

## Python Style
- **Type Hints**: Extensive use of typing annotations throughout codebase
- **Protocols**: Runtime-checkable Protocol classes for interfaces (e.g., `Adapter` protocol)
- **Dataclasses**: Preferred for data structures (e.g., `UniversalLogisticsState` components)
- **Imports**: Standard library imports, then third-party, then local imports

## Architecture Patterns

### Protocol-Based Interfaces
```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Adapter(Protocol):
    def fetch(self) -> Dict[str, List[Dict[str, Any]]]: ...
```

### Dataclass Structures
```python
from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class Vehicle:
    id: str
    compartments: Dict[str, float]  # product -> capacity
    current_load: Dict[str, float] = field(default_factory=dict)
```

### State-First Design
- UniversalLogisticsState is the canonical data representation
- All transformations are immutable
- Use "extras" bag pattern for forward compatibility

## Testing Patterns

### Inline Test Data
Tests use minimal inline dictionaries for UniversalLogisticsState:
```python
def test_example():
    state = {
        'tasks': [{'id':'t1', 'site_id':'S1', 'product':'D', 'quantity':10.0}],
        'vehicles': [{'id':'v1', 'compartments':{'D':20.0}}],
        'drivers': [{'id':'d1', 'hours_remaining':8.0}],
        'terminals': [{'id':'term1', 'product_inventory':{'D':1000.0}}]
    }
```

### Test Organization
- E2E tests: Full pipeline validation
- Component tests: Individual module testing  
- Acceptance tests: Algorithm validation
- Integration tests: Multi-system scenarios

## Configuration Management
- YAML files in `configs/` for objectives, constraints, and training parameters
- Environment variables for runtime configuration (e.g., `AEO_API_KEY`)
- Configurable objective weights for multi-objective optimization

## Error Handling
- Custom exception classes (e.g., `ValidationError` in adapters)
- Graceful degradation in adapter layer
- Comprehensive validation in pipeline stages

## Documentation Style  
- Inline comments for complex algorithms
- Docstrings for public APIs
- Architecture documentation in separate MD files
- Self-documenting code with clear variable names