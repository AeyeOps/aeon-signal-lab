# Task Completion Checklist for AEON Signal Lab

## Before Committing Code Changes

### 1. Testing Requirements
```bash
# Run full test suite
pytest -q

# Run affected component tests
pytest tests/test_[component]_*.py -v

# For adapter changes, run integration tests
pytest tests/test_e2e_smoke.py -v
pytest tests/test_shadow_diff.py -v

# For solver changes, run algorithm validation
pytest tests/test_lns_acceptance.py -v
pytest -k "lns" -v
```

### 2. Type Checking
- Ensure all new functions have proper type hints
- Use Protocol interfaces for extensible components
- Validate dataclass definitions with proper field defaults

### 3. Configuration Validation
- Update `configs/objectives.yaml` if adding new scoring terms
- Update `configs/constraints.yaml` if adding new validation rules
- Test configuration changes with realistic data

### 4. API Compatibility
- If modifying UniversalLogisticsState schema, ensure backward compatibility
- Test API endpoints with `AEO_API_KEY=dev-key`
- Validate dashboard functionality at http://localhost:8000/dashboard

## For PLC Integration Changes

### 5. Adapter Testing
- Test both JSON and CSV data formats
- Validate German → English field mapping
- Ensure shadow mode compatibility for performance comparison

### 6. Shadow Mode Validation  
- Test diff analysis between AEON and legacy PLC plans
- Validate KPI computation accuracy
- Ensure proper handling of missing legacy data

## Documentation Updates

### 7. Code Documentation
- Update inline comments for complex algorithms
- Ensure Protocol interfaces are properly documented
- Add docstrings for new public APIs

### 8. Architecture Documentation  
- Update CLAUDE.md if changing core data flow
- Document new extension points in appropriate sections
- Update integration patterns for new adapters

## Quality Gates

### 9. Performance Validation
- Ensure anytime planning meets time budget constraints
- Validate memory usage for large state representations
- Test optimization performance with realistic data sizes

### 10. Integration Verification
- Test with actual PLC data formats if available  
- Validate end-to-end pipeline with synthetic signal generators
- Ensure proper error handling and graceful degradation

## Final Checklist
- [ ] All tests pass (`pytest -q`)
- [ ] Type hints are complete and accurate
- [ ] Configuration files are updated as needed
- [ ] API compatibility is maintained
- [ ] Documentation reflects changes
- [ ] Performance requirements are met
- [ ] Integration tests pass for affected components