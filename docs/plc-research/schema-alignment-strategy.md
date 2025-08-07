# PLC Schema Alignment Strategy

## Executive Summary

This document provides architectural recommendations for reshaping AEON's schema to align natively with PLC data models, eliminating translation overhead and maximizing observable space coverage. The analysis examines PLC's actual entity structures and proposes a migration strategy from AEON's current UniversalLogisticsState to PLC-native schemas.

**Key Findings:**
- PLC uses rich, domain-specific entities with extensive attributes beyond AEON's current scope
- Current translation layer introduces mapping complexity and potential data loss
- Native PLC schema adoption would expand observable space significantly
- Migration requires careful orchestration to maintain solver compatibility

## Current State Analysis

### AEON UniversalLogisticsState Schema

AEON currently uses a simplified, normalized schema with these core entities:

```python
@dataclass
class Vehicle:
    id: str
    home_base: Location
    compartments: Dict[str, float]
    current_load: Dict[str, float]

@dataclass
class Driver:
    id: str
    hours_remaining: float
    shift_start: int
    shift_end: int
    home_base: Location

@dataclass
class Task:
    id: str
    site_id: str
    product: str
    quantity: float
    window: TimeWindow
    priority: float
    hard_window: bool

@dataclass
class Tank:
    site_id: str
    product: str
    level_pct: float
    burn_rate_per_hour: float
    critical_pct: float
    target_pct: float

@dataclass
class Terminal:
    id: str
    location: Location
    hours: List[TimeWindow]
    product_inventory: Dict[str, float]
    queue_length_est: float
```

### PLC Native Entity Structures

PLC uses more comprehensive, domain-rich entities:

#### GTOrder (PLC Order Entity)
```csharp
public class GTOrder
{
    public string id { get; set; }
    public int Customer_ID { get; set; }
    public int demand { get; set; }
    public bool must_reload_in_24 { get; set; }
    public bool must_reload_in_48 { get; set; }
    public DateTime ddl_time { get; set; }
    public Dictionary<string, int> demand_details { get; set; }
    public int loading_point { get; set; }
    public double fulfill_ratio_lb { get; set; }
    public GTCustomer? customer { get; set; }
}
```

#### GTCustomer (PLC Customer/Site Entity)
```csharp
public class GTCustomer
{
    public int ID { get; set; }
    public decimal lat { get; set; }
    public decimal lon { get; set; }
    public int admin_min { get; set; }
    public int extra_min { get; set; }
    public List<GTCustomerStorage> CustomerStorages { get; set; }
    public int LoadingStationId { get; set; }
    public int AlternateLoadingStationId { get; set; }
    public bool vmi { get; set; }
    public GTCaAdditionalDetails CaAdditionalDetails { get; set; }
}
```

#### GTCustomerStorage (PLC Tank Entity)
```csharp
public class GTCustomerStorage
{
    public int Id { get; set; }
    public int product_id { get; set; }
    public int article_id { get; set; }
    public bool Vmi { get; set; }
    public decimal last_stock { get; set; }
    public DateTime? new_stock_utcdate { get; set; }
    public DateTime? last_stock_utcdate { get; set; }
    public decimal max_stock { get; set; }
    public decimal min_stock { get; set; }
    public decimal dry_stock { get; set; }
    public decimal avg_sale { get; set; }
    public decimal working_capacity { get; set; }
    public List<int> CSDayStructure { get; set; }
    public List<decimal> CSWeekStructure { get; set; }
}
```

#### GTTruckShift (PLC Vehicle Entity)
```csharp
public class GTTruckShift
{
    public string id { get; set; }
    public string truck_id { get; set; }
    public int capacity { get; set; }
    public int weight_lb { get; set; }
    public DateTime shift_lb { get; set; }
    public DateTime shift_ub { get; set; }
    public int garage_id { get; set; }
    public double discharge_speed { get; set; }
    public double utility_ratio_lb { get; set; }
    public double capacity_ratio_lb { get; set; }
    public double starting_capa { get; set; }
    public int StandardLoadingStationId { get; set; }
    public GTBase LocationStart { get; set; }
    public GTBase LocationEnde { get; set; }
}
```

#### GTLoadingPoint (PLC Terminal Entity)
```csharp
public class GTLoadingPoint
{
    public int id { get; set; }
    public decimal lat { get; set; }
    public decimal lon { get; set; }
    public int admin_min { get; set; }
    public int speed { get; set; }
}
```

### Additional PLC Domain Entities

The analysis reveals extensive additional entities in PLC not currently captured in AEON:

#### Reporting Domain Entities
```csharp
// Rich order reporting entity
public class Order : IValueObject
{
    public long OrderId { get; set; }
    public DateTime? TransactionDate { get; set; }
    public long ShiftNumber { get; set; }
    public long MaxShiftNumber { get; set; }
    public bool Exported { get; set; }
    public string SiteName { get; set; }
    public string AccountNumber { get; set; }
    public string OrderNumber { get; set; }
    public string CustomerStorageNumber { get; set; }
    public double Volume { get; set; }
    public string ProductCode { get; set; }
    public DateTime? EarliestDate { get; set; }
    public DateTime? LatestDate { get; set; }
    public int? MaxVehicleSize { get; set; }
    public string DeliveryInstructions { get; set; }
    public float? Price { get; set; }
    public string UserID { get; set; }
    public string SupplyLocation { get; set; }
    public string TimeWindow { get; set; }
    public int? SpareCapacitySlot { get; set; }
    public string QuoteReference { get; set; }
    public bool? IsQuotation { get; set; }
    public string ReasonForContact { get; set; }
    public string ContactOutcome { get; set; }
    public string ReasonForNoOrder { get; set; }
    public string DispatchDepot { get; set; }
}

// Trip planning entity
public class PlannedTrip : IValueObject
{
    public string TruckNumber { get; set; }
    public string TrailerNumber { get; set; }
    public int? ShiftNumber { get; set; }
    public DateTime? ShiftStartDate { get; set; }
    public string DriverName { get; set; }
    public string DriverNumber { get; set; }
    public TimeSpan? StartTime { get; set; }
    public TimeSpan? EndTime { get; set; }
    public string AssetType { get; set; }
    public string Action { get; set; }
    public string WaypointNumber { get; set; }
    public string WaypointName { get; set; }
    public string WaypointAddress { get; set; }
    public string OrderNumber { get; set; }
    public string Product { get; set; }
    public double Quantity { get; set; }
    public string ShipmentID { get; set; }
    public double? TripKM { get; set; }
    public string ExternalTripReference { get; set; }
    public string OrderReferenceNumber { get; set; }
    public string ExternalOrderReferenceNumber { get; set; }
}

// Driver qualification tracking
public class DriverQualificationExpirations : IValueObject
{
    public string ProfileName { get; set; }
    public string TransportCompany { get; set; }
    public string VehicleBase { get; set; }
    public string FirstName { get; set; }
    public string LastName { get; set; }
    public DateTime? DriverLicenseExpiration { get; set; }
    public DateTime? MedicalCardExpiration { get; set; }
    public DateTime? TWICExpiration { get; set; }
}

// Vehicle inspection tracking  
public class VehicleInspectionExpirations : IValueObject
{
    public string ProfileName { get; set; }
    public string TransportCompany { get; set; }
    public string VehicleBase { get; set; }
    public string VehicleNumber { get; set; }
    public string VehicleType { get; set; }
    public DateTime? OneYearTankerInspectionDate { get; set; }
    public DateTime? OneYearTankerExpirationDate { get; set; }
    public DateTime? FiveYearTankerInspectionDate { get; set; }
    public DateTime? FiveYearTankerExpirationDate { get; set; }
}

// Streaming integration entities
public class OrderPositionData
{
    public string OrderPositionUID { get; set; }
    public string ProductUID { get; set; }
    public double? Quantity { get; set; }
    public string CompartmentNumber { get; set; }
    public string VehicleUID { get; set; }
    public string CustomerStorageUID { get; set; }
}
```

## Current Translation Layer Analysis

AEON currently uses a translation layer (`plc_mapper.py`) that maps German PLC fields to English:

```python
def map_order(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'id': row.get('AuftragID') or row.get('OrderID') or row.get('id'),
        'site_id': row.get('KundeID') or row.get('SiteID') or row.get('site_id'),
        'product': row.get('Produkt') or row.get('Product') or row.get('product'),
        'quantity': float(row.get('Menge') or row.get('Quantity') or row.get('quantity') or 0.0),
        'window': _window(row),
        'location': _loc(row),
    }
```

**Translation Overhead Issues:**
- Field name mapping complexity (German ↔ English)
- Data loss through simplified mapping
- Maintenance burden for mapping logic updates
- Performance overhead in data transformation
- Semantic mismatch between PLC richness and AEON simplicity

## Proposed PLC-Native Schema Migration

### Migration Strategy

**Phase 1: Schema Extension**
- Extend current AEON entities to accommodate PLC native fields
- Maintain backward compatibility with existing solvers
- Add optional PLC-specific attributes with defaults

**Phase 2: Native Entity Adoption**  
- Replace simplified AEON entities with PLC-native structures
- Implement adapter pattern to handle different PLC versions
- Migrate solver algorithms to work with richer data models

**Phase 3: Translation Layer Elimination**
- Remove German-English field mapping
- Use PLC native field names throughout AEON
- Implement direct JSON/object mapping from PLC APIs

### Recommended PLC-Native Schema

#### Order Entity (Native PLC)
```python
@dataclass 
class PLCOrder:
    # Core PLC fields
    id: str
    Customer_ID: int
    demand: int
    must_reload_in_24: bool
    must_reload_in_48: bool  
    ddl_time: datetime
    demand_details: Dict[str, int]
    loading_point: int
    fulfill_ratio_lb: float = 0.9
    
    # Extended PLC fields
    OrderId: Optional[int] = None
    TransactionDate: Optional[datetime] = None
    ShiftNumber: Optional[int] = None
    MaxShiftNumber: Optional[int] = None
    SiteName: Optional[str] = None
    AccountNumber: Optional[str] = None
    OrderNumber: Optional[str] = None
    CustomerStorageNumber: Optional[str] = None
    Volume: Optional[float] = None
    ProductCode: Optional[str] = None
    EarliestDate: Optional[datetime] = None
    LatestDate: Optional[datetime] = None
    MaxVehicleSize: Optional[int] = None
    DeliveryInstructions: Optional[str] = None
    Price: Optional[float] = None
    UserID: Optional[str] = None
    SupplyLocation: Optional[str] = None
    TimeWindow: Optional[str] = None
    SpareCapacitySlot: Optional[int] = None
    QuoteReference: Optional[str] = None
    IsQuotation: Optional[bool] = None
    ReasonForContact: Optional[str] = None
    ContactOutcome: Optional[str] = None
    ReasonForNoOrder: Optional[str] = None
    DispatchDepot: Optional[str] = None
    
    # Relationships
    customer: Optional['PLCCustomer'] = None
```

#### Customer Entity (Native PLC)
```python
@dataclass
class PLCCustomer:
    # Core fields
    ID: int
    lat: Decimal
    lon: Decimal
    admin_min: int
    extra_min: int
    LoadingStationId: int
    AlternateLoadingStationId: int
    vmi: bool
    
    # Storage relationships
    CustomerStorages: List['PLCCustomerStorage'] = field(default_factory=list)
    CaAdditionalDetails: Optional['PLCCaAdditionalDetails'] = None
```

#### Customer Storage Entity (Native PLC)
```python
@dataclass  
class PLCCustomerStorage:
    Id: int
    product_id: int
    article_id: int
    Vmi: bool
    last_stock: Decimal
    new_stock_utcdate: Optional[datetime]
    last_stock_utcdate: Optional[datetime]
    max_stock: Decimal
    min_stock: Decimal
    dry_stock: Decimal
    avg_sale: Decimal
    working_capacity: Decimal
    CSDayStructure: List[int] = field(default_factory=list)
    CSWeekStructure: List[Decimal] = field(default_factory=list)
```

#### Vehicle Entity (Native PLC)
```python
@dataclass
class PLCTruckShift:
    # Core scheduling fields
    id: str
    truck_id: str
    capacity: int
    weight_lb: int
    shift_lb: datetime
    shift_ub: datetime
    garage_id: int
    
    # Operational fields
    discharge_speed: float
    utility_ratio_lb: float = 0.9
    capacity_ratio_lb: float = 0.9
    starting_capa: float = 0.0
    StandardLoadingStationId: int = 0
    
    # Location tracking
    LocationStart: Optional['PLCBase'] = None
    LocationEnde: Optional['PLCBase'] = None
    
    # Extended vehicle attributes
    TruckNumber: Optional[str] = None
    TrailerNumber: Optional[str] = None
    VehicleType: Optional[str] = None
    ProfileName: Optional[str] = None
    TransportCompany: Optional[str] = None
    VehicleBase: Optional[str] = None
    VehicleNumber: Optional[str] = None
    
    # Inspection tracking
    OneYearTankerInspectionDate: Optional[datetime] = None
    OneYearTankerExpirationDate: Optional[datetime] = None
    FiveYearTankerInspectionDate: Optional[datetime] = None
    FiveYearTankerExpirationDate: Optional[datetime] = None
```

#### Terminal Entity (Native PLC)
```python
@dataclass
class PLCLoadingPoint:
    id: int
    lat: Decimal
    lon: Decimal
    admin_min: int
    speed: int
    
    # Product availability
    products: List['PLCProduct'] = field(default_factory=list)
```

#### Driver Entity (Enhanced)
```python
@dataclass
class PLCDriver:
    # Core fields
    id: str
    hours_remaining: float
    shift_start: int
    shift_end: int
    
    # Extended PLC fields
    ProfileName: Optional[str] = None
    TransportCompany: Optional[str] = None
    VehicleBase: Optional[str] = None
    FirstName: Optional[str] = None
    LastName: Optional[str] = None
    DriverName: Optional[str] = None
    DriverNumber: Optional[str] = None
    
    # Qualification tracking
    DriverLicenseExpiration: Optional[datetime] = None
    MedicalCardExpiration: Optional[datetime] = None
    TWICExpiration: Optional[datetime] = None
```

### Expanded Observable Space

The PLC-native schema would significantly expand AEON's observable space:

#### New Optimization Signals
1. **Customer Behavior Patterns**
   - `CSDayStructure`: Daily consumption patterns
   - `CSWeekStructure`: Weekly demand cycles
   - `avg_sale`: Historical consumption averages
   - `vmi`: Vendor-managed inventory flags

2. **Vehicle Operational Constraints**
   - `discharge_speed`: Unloading rate optimization
   - `utility_ratio_lb`: Vehicle utilization thresholds
   - `capacity_ratio_lb`: Load factor constraints
   - `starting_capa`: Initial compartment states

3. **Temporal Scheduling Intelligence**
   - `must_reload_in_24/48`: Urgency classifications
   - `fulfill_ratio_lb`: Service level requirements
   - `ShiftNumber`/`MaxShiftNumber`: Multi-shift coordination

4. **Asset Management Signals**
   - Inspection expiration dates for planning constraints
   - Qualification tracking for driver-route matching
   - Transport company affiliations for regulatory compliance

5. **Financial Optimization Variables**
   - `Price`: Revenue optimization inputs
   - `QuoteReference`: Bid process integration
   - `IsQuotation`: Planning vs. confirmed order distinction

## Migration Implementation Plan

### Phase 1: Compatibility Layer (Weeks 1-2)
1. **Create PLC Entity Wrappers**
   - Implement PLC-native dataclasses alongside existing schema
   - Add conversion utilities between AEON and PLC formats
   - Maintain existing solver compatibility

2. **Extend State Builder**
   - Modify `state_builder.py` to optionally use PLC-native entities
   - Add configuration flag for schema mode (legacy vs. PLC-native)
   - Update validation logic for extended field sets

3. **Enhance Adapters**
   - Extend `PLCShadowLocal` and `PLCShadow` to provide both formats
   - Add PLC-native data fetching methods
   - Implement direct PLC object mapping

### Phase 2: Solver Migration (Weeks 3-4)  
1. **Algorithm Adaptation**
   - Update `AnytimePlanner` to leverage new scheduling signals
   - Enhance `LNSPlanner` with richer constraint handling
   - Modify scoring functions to use expanded data

2. **Constraint Enhancement**
   - Add qualification-based driver constraints
   - Implement inspection-aware vehicle routing
   - Incorporate customer pattern-based optimization

3. **Testing Integration**
   - Update test data to use PLC-native formats
   - Validate solver performance with richer data sets
   - Ensure backward compatibility preservation

### Phase 3: Translation Elimination (Weeks 5-6)
1. **Direct PLC Integration**
   - Remove German-English field mapping
   - Implement native PLC API consumption
   - Update all data pipelines for direct object mapping

2. **UI/API Updates**
   - Modify dashboard to display new attributes
   - Update API endpoints for PLC-native responses
   - Implement progressive disclosure for complex entities

3. **Documentation Migration**
   - Update entity documentation for PLC-native schema
   - Provide migration guides for integrators
   - Document new optimization capabilities

## Benefits Analysis

### Advantages of PLC-Native Schema

1. **Eliminated Translation Overhead**
   - No German-English field mapping
   - Reduced data transformation complexity
   - Direct API integration capabilities

2. **Expanded Optimization Space**
   - Customer consumption pattern optimization
   - Multi-shift resource coordination
   - Asset lifecycle-aware planning
   - Financial constraint integration

3. **Enhanced Semantic Fidelity**
   - Native PLC terminology preservation
   - Reduced information loss
   - Industry-standard nomenclature alignment

4. **Improved Maintainability**
   - Single source of truth for entity definitions
   - Reduced mapping logic maintenance
   - Simplified debugging and troubleshooting

5. **Future-Proofing**
   - Direct compatibility with PLC API evolution
   - Easier integration of new PLC features
   - Scalable entity relationship modeling

### Tradeoffs and Considerations

1. **Increased Complexity**
   - Larger entity surface area
   - More optional fields to handle
   - Potential solver algorithm complexity increase

2. **Migration Risk**
   - Temporary dual-schema maintenance
   - Solver compatibility validation required
   - Integration testing complexity

3. **Performance Considerations**
   - Larger object serialization overhead
   - Increased memory footprint
   - Potential query performance impacts

4. **Integrator Impact**
   - API contract changes
   - Client code adaptation required
   - Documentation migration needs

## Recommendations

Based on this analysis, the following recommendations are provided for consideration:

### Primary Recommendation: Gradual PLC-Native Migration
Adopt a phased approach to migrate AEON to PLC-native schemas while maintaining solver compatibility and minimizing integration disruption.

### Secondary Recommendations:

1. **Expand Observable Space Incrementally**
   - Prioritize high-value PLC attributes (consumption patterns, operational constraints)
   - Implement progressive disclosure for complex entity relationships
   - Add configuration-driven entity field exposure

2. **Maintain Adapter Flexibility**
   - Preserve multi-format adapter capabilities
   - Support both simplified and rich entity modes
   - Implement schema versioning for backward compatibility

3. **Optimize for Long-term Maintainability**
   - Eliminate translation layers where feasible
   - Adopt PLC native terminology throughout AEON
   - Implement direct object mapping patterns

4. **Validate Business Value**
   - Measure optimization improvements with richer data
   - Quantify performance gains from eliminated translation
   - Document ROI for expanded observable space

This strategy positions AEON to leverage PLC's full domain richness while maintaining architectural flexibility and integration compatibility. The phased approach minimizes risk while maximizing the long-term benefits of native PLC schema alignment.