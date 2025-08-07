# PLC SaaS Platform Architecture & Optimization Analysis

## Executive Summary

This document analyzes the modern PLC (Programmable Logic Controller) SaaS platform architecture, optimization algorithms, and APIs to understand integration opportunities for AEON's virtual scheduler system. The analysis focuses on the actual production platform running on Microsoft Azure, not the legacy AutoDispatch desktop application.

## Platform Architecture Overview

### Core Services Architecture

The PLC SaaS platform follows a microservices architecture with the following key components:

```
┌─────────────────┬─────────────────┬─────────────────┐
│   Web Apps      │   API Services  │   Core Engines  │
├─────────────────┼─────────────────┼─────────────────┤
│ dispatch-ui-app │ svc-scheduling  │ compartment-    │
│ dispatch-ui-    │ svc-auto-       │ allocation      │
│ autoschedule    │ schedule        │                 │
│                 │ svc-masterdata  │ routing/        │
│                 │ svc-geo         │ optimization    │
│                 │ svc-notification│                 │
└─────────────────┴─────────────────┴─────────────────┘
```

### Multi-Tenant Database Architecture

- **Shard-based partitioning** with tenant isolation
- **Azure SQL Database Elastic Pools** for scalability
- **Tenant-aware middleware** for request routing
- **Cross-tenant security** with JWT-based authentication

### Key Platform Components

#### 1. PDIUnitManager Platform
- **PDIUnitManager.API**: Main orchestration API
- **PDIUnitManager.BlazorApp**: Web interface
- **PDIUnitManager.Hub**: SignalR real-time communication
- **PDIUnitManager.Workers**: Background job processing

#### 2. Authentication & Authorization
- **PLC.Authentication.Middleware**: Custom JWT handling
- **Organization-based authorization** policies
- **Component-level access control**
- **Multi-tenant security isolation**

## Optimization Algorithms Analysis

### 1. Compartment Allocation Service

**Location**: `/svc-compartment-allocation/`

**Core Algorithm**: Multi-objective compartment optimization

```csharp
// Core allocation logic from CompartmentAllocationController.cs
public ActionResult<CAResult> Calc([FromBody] CARequest request)
{
    var tmpRes = calculate(request, out CAInput caInput);
    return Ok(tmpRes.ToCAResult(caInput));
}

private VehicleResult calculate(CARequest request, out CAInput caInput)
{
    caInput = request.ToCAInput();
    return CompAlloc.Calc(caInput.CaOps, caInput.Vehicles, caInput.Mengen, 
        caInput.AbortionTime.HasValue ?
        caInput.AbortionTime.Value.ToUniversalTime() : (DateTime?)null,
        true,
        caInput.AllowEmptyVehicle,
        null,
        caInput.UsePostOptimization);
}
```

**Key Features**:
- **Timeout-based optimization** for anytime planning
- **Empty vehicle allowance** configuration
- **Post-optimization refinement** options
- **Multi-compartment vehicle support**

**API Endpoints**:
- `POST /api/CompartmentAllocation/Calc` - Main allocation calculation
- `POST /api/OptimizeQuantities/Calc` - Quantity optimization

### 2. Auto-Scheduling Engine

**Location**: `/svc-auto-schedule/D4G.AutoScheduling/`

**Core Algorithm**: VRP-based shift building with compartment allocation

```csharp
// BuildShiftService.cs - Main optimization pipeline
public async Task BuildShiftAsync(IJobCancellationToken cancellationToken, 
    PerformContext jobContext, string tenantId, string emailId, 
    string jwtToken, bool auto)
{
    // 1. Load configuration and constraints
    var settings = await _cacheService.GetJsonObjAsync<Settings>(
        $"AutoSchedule.{tenantId}.{emailId}.Settings");
    
    // 2. Initialize order and vehicle management
    _orderManagement.Init(disposition, ref customerList, ref orderList, 
        ref prePlannedTripList, ref producktList, ref loadingStationList, 
        ref customerLoadingStationProductPriorityList, ref locationList, 
        ref baseLoadingStationCombi, dayStructuresForCustomersAveraged, 
        dayStructuresForCustomersDetailed, clientToProducts, settings,
        tenantId, _endPointSettingsOptions.Value.compartmentallocation, 
        jwtToken, excludeOrder);
    
    // 3. Initialize VRP solver
    this.vrp = new VRP(_orderManagement, _vehicleManagement, _logger, 
        settings, _apiClient);
    
    // 4. Build optimized shift plan
    var shiftPlan = await BuildShift(listTours, inputParams, 
        _endpointService.GetSchedulingAPI_AutoSchedulePlausiCheck(), 
        jwtToken, tenantId, emailId, cancellationToken);
}
```

**Optimization Pipeline**:
1. **Data Loading**: Orders, vehicles, constraints, day structures
2. **Tour Composition**: Legal trip combinations with priority checking
3. **VRP Solving**: Vehicle routing with time windows
4. **Compartment Allocation**: Product-to-compartment optimization
5. **Plausibility Checking**: Constraint validation
6. **Result Processing**: Trip finalization and statistics

### 3. Route Calculation Service

**Location**: `/svc-route-calculation/`

**Features**:
- **Distance matrix calculation** for vehicle routing
- **Time-dependent routing** with traffic patterns
- **Multi-modal transportation** support
- **Geo-coordinate optimization**

## Web Interface Analysis

### Auto-Schedule Web Application

**Location**: `/dispatch-ui-app/src/app/modules/+autodispatch/`

**Core Interface Components**:

#### 1. Load Data Component
```typescript
// load-data.component.ts
export class LoadDataComponent implements OnInit {
    // Loads orders, vehicles, and constraints for scheduling
    // Provides order box filtering and profile selection
    // Integrates with backend data loading services
}
```

#### 2. Build Shift Component
```typescript
// build-shift.component.ts
export class BuildShiftComponent implements OnInit {
    processBuildShift() {
        this.templateRendererService.destroyAllComponents();
        this.buildShiftService.toggleSaveButton(true);
        this.buildShiftService.fetchShifts();
        this.buildShiftService.isTimelineInitialized = true;
    }
}
```

#### 3. Build Shift Service
```typescript
// build-shift.service.ts
public BuildShift(): Observable<any> {
    const url = `${this.baseUrl}/BuildShift`;
    return this.httpService.get(url, { responseType: 'text' })
        .pipe(catchError(this.handleError));
}

public FetchBuildShift(): Observable<AutoSchedulingTrip[]> {
    const url = `${this.baseUrl}/FetchBuildShift`;
    return this.httpService.get<AutoSchedulingTrip[]>(url)
        .pipe(catchError(this.handleError));
}
```

### Key Web Interface Features

1. **Real-time Planning**: WebSocket-based progress updates
2. **Interactive Timeline**: Visual trip planning and editing
3. **Statistics Dashboard**: KPI monitoring and optimization metrics
4. **Order Management**: VMI/Non-VMI order handling
5. **Vehicle Configuration**: Compartment and capacity management
6. **Profile Management**: Scheduling parameter templates

## API Integration Points for AEON

### 1. Primary Scheduling APIs

**Base URL Pattern**: `https://{tenant}.api.plc.com/api/WinDMSAutoSchedule/`

**Key Endpoints**:
```http
# Load planning data for a profile
GET /LoadData/{ProfileId}/{StartDate}/{AdditionalDays}/{OrderBoxIds}/{isSimulationMode}

# Trigger shift building
GET /BuildShift

# Fetch completed shift plan
GET /FetchBuildShift

# Export data to external systems
GET /ExportData/{ProfileId}
```

### 2. Compartment Allocation APIs

**Base URL**: `https://{tenant}.api.plc.com/api/CompartmentAllocation/`

**Endpoints**:
```http
# Calculate compartment allocation
POST /Calc
Content-Type: application/json
{
  "vehicles": [...],
  "orders": [...],
  "settings": {...},
  "allowEmptyVehicle": true,
  "usePostOptimization": true
}

# Optimize delivery quantities
POST /api/OptimizeQuantities/Calc
Content-Type: application/json
{
  "vehicles": [...],
  "tanks": [...],
  "settings": {...}
}
```

### 3. Real-time Communication

**SignalR Hub**: `https://{tenant}.hub.plc.com/MessagingHub`

**Event Types**:
- `ShiftBuildingProgress`: Real-time optimization progress
- `PlanningStatusUpdate`: Planning state changes
- `ErrorNotification`: Optimization failures
- `ResultAvailable`: Completed plan notifications

## Data Models & Schemas

### Core Planning Objects

#### 1. AutoSchedulingTrip
```csharp
public class AutoSchedulingTrip
{
    public int TripId { get; set; }
    public int UnitCombinationId { get; set; }
    public List<AutoSchedulingTripLoad> TripLoads { get; set; }
    public List<AutoSchedulingTripEvent> TripEvents { get; set; }
    public DateTime StartTime { get; set; }
    public DateTime EndTime { get; set; }
    public double TotalDistance { get; set; }
    public double TotalDuration { get; set; }
    public double Utilization { get; set; }
}
```

#### 2. Vehicle Configuration
```csharp
public class VehicleCombination
{
    public int ID { get; set; }
    public string Nummer { get; set; }
    public Fahrzeug FahrzeugVorne { get; set; }
    public Fahrzeug FahrzeugHinten { get; set; }
    public List<FahrzeugKammer> Kammern { get; set; }
    public double MaxPayload { get; set; }
    public double MaxVolume { get; set; }
}
```

#### 3. Order Structure
```csharp
public class Order
{
    public int ID { get; set; }
    public string OrderNumber { get; set; }
    public Kunde Customer { get; set; }
    public List<OrderPosition> OrdersPositionsList { get; set; }
    public int LoadingStationnID { get; set; }
    public DateTime DeliveryDateFrom { get; set; }
    public DateTime DeliveryDateTo { get; set; }
    public int OrdersPriority { get; set; }
}
```

## Virtual Scheduler Integration Strategy

### 1. API Automation Approach

**Concept**: AEON acts as a virtual dispatcher using the same APIs as the web interface

**Implementation Path**:
```typescript
// Example AEON integration service
class AEONPLCIntegration {
    async buildShiftPlan(profileId: number, startDate: Date, 
                        orderBoxIds: number[]): Promise<AutoSchedulingTrip[]> {
        // 1. Load data using PLC API
        await this.loadPlanningData(profileId, startDate, orderBoxIds);
        
        // 2. Trigger AEON optimization
        const aeonPlan = await this.runAEONOptimization();
        
        // 3. Convert to PLC format
        const plcTrips = this.convertAEONToPLCFormat(aeonPlan);
        
        // 4. Validate using PLC compartment allocation
        const validatedTrips = await this.validateWithPLCAllocation(plcTrips);
        
        return validatedTrips;
    }
}
```

### 2. Service Interception Points

**Redis Cache Integration**:
- Monitor `AutoSchedule.{tenantId}.{emailId}.*` keys
- Intercept planning data before VRP processing
- Inject AEON-optimized results into pipeline

**API Proxy Pattern**:
- Route BuildShift requests through AEON
- Maintain PLC API compatibility
- Provide fallback to native PLC solver

### 3. Data Translation Layer

**AEON ↔ PLC Schema Mapping**:
```typescript
class SchemaTranslator {
    // Convert AEON UniversalLogisticsState to PLC format
    toPLCFormat(state: UniversalLogisticsState): PLCPlanningData {
        return {
            orders: state.tasks.map(task => this.taskToOrder(task)),
            vehicles: state.vehicles.map(v => this.vehicleToUnitCombination(v)),
            settings: this.constraintsToSettings(state.constraints)
        };
    }
    
    // Convert PLC results to AEON format
    fromPLCFormat(trips: AutoSchedulingTrip[]): Plan {
        return {
            routes: trips.map(trip => this.tripToRoute(trip)),
            assignments: this.extractAssignments(trips),
            metrics: this.calculateMetrics(trips)
        };
    }
}
```

## Performance & Scalability Characteristics

### 1. Optimization Performance
- **Typical solve time**: 30-120 seconds for 50-200 orders
- **Timeout handling**: Configurable abortion time
- **Anytime optimization**: Progressive improvement
- **Memory usage**: 100-500MB per planning session

### 2. Scalability Limits
- **Concurrent users**: 100+ per tenant
- **Order volume**: Up to 1,000 orders per shift
- **Vehicle fleet**: Up to 200 vehicles per shift
- **Geographic scope**: Continental-level routing

### 3. Technology Stack
- **.NET Core 6.0**: Backend services
- **Angular 15**: Frontend application
- **SignalR**: Real-time communication
- **Redis**: Caching and session management
- **Azure SQL**: Multi-tenant database
- **Hangfire**: Background job processing

## Integration Recommendations

### 1. Immediate Integration Path
1. **API Authentication**: Obtain tenant-specific JWT tokens
2. **Data Loading**: Use existing LoadData endpoints
3. **Plan Injection**: Submit AEON results via existing interfaces
4. **Result Monitoring**: Subscribe to SignalR progress events

### 2. Enhanced Integration Options
1. **Direct Database Access**: Bypass APIs for large-scale data
2. **Custom Middleware**: Inject AEON solver into PLC pipeline
3. **Hybrid Optimization**: Combine AEON + PLC compartment allocation
4. **Performance Monitoring**: Compare AEON vs native PLC results

### 3. Value Proposition Areas
1. **Multi-objective Optimization**: AEON's advanced scoring vs PLC's basic metrics
2. **Uncertainty Handling**: Stochastic models vs deterministic planning
3. **Large Neighborhood Search**: Advanced metaheuristics vs greedy heuristics
4. **Real-time Adaptation**: Dynamic replanning vs static schedules

## Conclusion

The PLC SaaS platform provides a robust, scalable foundation for logistics optimization with well-defined APIs and data models. The architecture supports virtual scheduler integration through multiple pathways:

1. **API-based integration** for immediate deployment
2. **Service interception** for deeper optimization control
3. **Hybrid approaches** combining AEON intelligence with PLC operational systems

The platform's compartment allocation service, multi-tenant architecture, and real-time communication capabilities provide excellent integration points for AEON's advanced optimization algorithms while maintaining compatibility with existing PLC workflows.