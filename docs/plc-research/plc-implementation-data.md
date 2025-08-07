# PLC Implementation Data

## API Contracts

### Base API Structure
**Route Pattern**: `/api/[controller]`

### Authentication Headers
```csharp
public class TransmittedRequestHeader
{
    [FromHeader, Required]
    public string ApiKey { get; set; }   // Required API Key
    
    [FromHeader]
    public string Token { get; set; }    // Device-dependent token
}
```

### Customer API Endpoint
**URL**: `GET /api/Customer/{owaID}`

**Query Parameters**:
- `databaseName` (string, optional)
- `dbID` (int, optional)
- `latitude` (double, optional)
- `longitude` (double, optional)
- `distance` (double, optional)
- `zipFrom` (string, optional)
- `zipTo` (string, optional)
- `customerNumber` (string, optional)
- `customerName` (string, optional)
- `customerTown` (string, optional)
- `customerStreet` (string, optional)
- `customerCountryCode` (string, optional)
- `customerID` (int, optional)
- `limit` (uint, default: 1000)
- `customerDownloadSettingVMI` (enum, default: All)
- `customerDownloadSettingActive` (enum, default: OnlyActive)

**Response**: HTTP 200 with Customer list or error codes 400/403/500

### Authentication Implementation
**API Key Validation**: Compared against configuration setting `Constants.SettingsManager.APIKey`

**Token Validation**: 
- SQL Query: `select top 1 Token, TokenValidUntil from LCS_Client where AppID = @AppID`
- Token must match and be valid until `TokenValidUntil >= DateTime.UtcNow`

## Data Models

### Customer Entity
```csharp
public class Customer
{
    public long? ID { get; set; }
    public Guid? UID { get; set; }
    public int RecordStatus { get; set; }
    public string ModifiedBy { get; set; }
    public long? CustomerBillingDetailsID { get; set; }
    public long? CustomerBillingAccountID { get; set; }
    public long? BillingManagerID { get; set; }
    public long? BrandingID { get; set; }
    public long DefaultContactID { get; set; }
    public long? LoadingPointID { get; set; }
    public int? PaymentTypeID { get; set; }
    public long ClientID { get; set; }
    
    [StringLength(50)]
    public string MatchCode { get; set; }
    
    [Required]
    [StringLength(150)]
    public string Name { get; set; }
    
    [StringLength(1000)]
    public string Description { get; set; }
    
    [StringLength(50)]
    public string Number { get; set; }
    
    [StringLength(25)]
    public string ERPNumber { get; set; }
    
    [StringLength(20)]
    public string ObjectNumber { get; set; }
    
    [StringLength(20)]
    public string AccountNumber { get; set; }
    
    public int? InnerGeofenceRadius { get; set; }
    public int? OuterGeofenceRadius { get; set; }
    public short? AdminTime { get; set; }
    public short? ExtraTime { get; set; }
    public bool VMI { get; set; }
    public bool UseOrderAgent { get; set; }
    public short? DifficultyLevel { get; set; }
    public bool PumpRequired { get; set; }
    public bool MeteringAllowed { get; set; }
    public short? MinHoseLength { get; set; }
    public short MaxHoses { get; set; }
    public bool UnattendedDelivery { get; set; }
    public bool TCDelivery { get; set; }
    public bool UsePID { get; set; }
    public bool? AutoDispatch { get; set; }
    public bool? AutoDispatchOneDrop { get; set; }
    public short? Certificate { get; set; }
    
    [StringLength(20)]
    public string ATGSiteNumber1 { get; set; }
    
    [StringLength(20)]
    public string ATGSiteNumber2 { get; set; }
    
    public int DomsController { get; set; }
    public long DomsControllerOVC { get; set; }
    
    [StringLength(25)]
    public string InterfaceSiteNumber1 { get; set; }
    
    [StringLength(25)]
    public string InterfaceSiteNumber2 { get; set; }
    
    public bool OVCTransfer { get; set; }
    public int DischargeSide { get; set; }
    public bool? GeofenceNotification { get; set; }
    public bool? Notification { get; set; }
    public byte? NotificationType { get; set; }
    public string DriverInfo { get; set; }
    public string SchedularCommentOne { get; set; }
    public string SchedularCommentTwo { get; set; }
    public string DeliveryRemarks { get; set; }
    public string OVCInformation1 { get; set; }
    public string OVCInformation2 { get; set; }
    public string OVCInformation3 { get; set; }
    public long OVCInformation1ID { get; set; }
    public long OVCInformation2ID { get; set; }
    public long OVCInformation3ID { get; set; }
    public long SchedularCommentOneID { get; set; }
    public long SchedularCommentTwoID { get; set; }
    public long DeliveryRemarksID { get; set; }
    public bool Active { get; set; }
    public long? NonOrSingleTrailerMassLimitClassID { get; set; }
    public long? MultiTrailerMassLimitClassID { get; set; }
    
    [Range(0, 100)]
    public int? NonVMIOrderQuantityIncreasePercentage { get; set; }
    
    [Range(0, 100)]
    public int? NonVMIOrderQuantityDecreasePercentage { get; set; }
    
    public int? DipIntervalTime { get; set; }
    
    [StringLength(20)]
    public string? SalesReference { get; set; }
    
    public bool? isGenerateStockBySales { get; set; }
    public bool IncreaseDecreaseAllowed { get; set; } = true;
    public long? DefaultSupplierID { get; set; }
    
    // Navigation Properties
    public IEnumerable<CustomerStorage> CustomerStorages { get; set; }
    public IEnumerable<ContactOverview> ContactOverviews { get; set; }
    public DefaultContactUI DefaultContact { get; set; }
    public IEnumerable<Contact> Contacts { get; set; }
    public IEnumerable<VehicleGroupLookupDto> VehicleGroups { get; set; }
    public IEnumerable<CustomerOrderBoxDto> OrderBoxes { get; set; }
    public IEnumerable<ProductMapping> ProductMappings { get; set; }
    public IEnumerable<CustomerToNotification> customerToNotifications { get; set; }
}
```

## Database

### Connection Strings
Configuration section: `ConnectionStrings`
- `DefaultConnection`: Primary database connection
- `LoggingConnection`: Logging database connection

### Authentication Tables
**LCS_Client Table**:
- `AppID` (primary key)
- `Token` (char(64))
- `TokenValidUntil` (datetime)

### Multi-Tenant Database Configuration
**Shard Management**:
```json
{
  "ShardManagement": {
    "PrimaryDatabase": {
      "ServerName": "",
      "ShardMapManagerDatabaseName": "",
      "ShardMapName": "",
      "UserName": "",
      "Password": "",
      "IntegratedSecurity": true
    }
  }
}
```

## Stored Procedures

### Data Export Procedures
- `[Interface].D3G_Get_FromDispatchToOVC_OWAExport` - Get client numbers/database IDs
- `[Interface].D3G_Get_FromDispatchToOVCShiftHeader` - Get shift header data
- `[Interface].D3G_Get_FromDispatchToOVCShiftTrips` - Get trip header data
- `[Interface].D3G_Get_FromDispatchToOVCShiftTripLoads` - Get loading header data
- `[Interface].D3G_Get_FromDispatchToOVCShiftTripLoadProducts` - Get loading products
- `[Interface].D3G_Get_FromDispatchToOVCShiftTripLoadCompartmentOrder` - Get compartment orders
- `[Interface].D3G_Get_FromDispatchToOVCShiftTripLoadMessage` - Get loading messages

### Master Data Procedures
- `[Interface].D3G_Get_FromDispatchToOVCArticle` - Get articles by CommID
- `[Interface].D3G_Get_FromDispatchToOVCDepot` - Get depots by CommID
- `[Interface].D3G_Get_FromDispatchToOVCDepotArticle` - Get depot articles by CommID
- `[Interface].D3G_Get_FromDispatchToOVCNoDeliveryReason` - Get non-delivery reasons
- `[Interface].D3G_Get_FromDispatchToOVCDriversDepot` - Get driver depots
- `[Interface].D3G_Get_FromDispatchToOVCCustomer` - Get customers by CommID
- `[Interface].D3G_Get_FromDispatchToOVCCustomerStorage` - Get customer storages
- `[Interface].D3G_Get_FromDispatchToOVCVehicle` - Get vehicles by CommID
- `[Interface].D3G_Get_FromDispatchToOVCVehicleCompartment` - Get vehicle compartments

### Status Update Procedures
- `[Interface].D3G_Get_FromDispatchToOVC_SetToImported` - Mark as exported
- `[Interface].D3G_Get_FromDispatchToOVC_SetToError` - Mark as error

## JWT Configuration

### JWT Config Structure
```csharp
public class JwtConfigResponse
{
    public string Code { get; set; }
    public string Description { get; set; }
    public JwtConfigResult Result { get; set; }
}

public class JwtConfigResult
{
    public string Audience { get; set; }
    public string Authority { get; set; }
    public string Keys { get; set; }
}
```

### Authentication Configuration
```json
{
  "Authentication": {
    "Enabled": true,
    "EnableOldAuth": true,
    "EnableSSO": false,
    "jwtConfigEndpoint": "",
    "Authority": "",
    "ApiName": "d4g-api",
    "ApiSecret": "",
    "ClientId": "D4G-SPA",
    "JwtSettings": {
      "Enabled": "false",
      "Key": "",
      "Audience": ""
    }
  },
  "PlcAuthentication": {
    "Enabled": true,
    "ClientId": "",
    "Providers": [
      {
        "Enabled": false,
        "AuthorityUrl": "",
        "IsCustom": false,
        "IsSSO": false
      }
    ]
  }
}
```

## Environment Variables

### Configuration Keys
- `InterfaceParameter:apiKey` - API key for authentication
- `UseSPs` - Whether to use stored procedures
- `IgnoreTestDatabases` - Ignore test databases flag
- `LTServerPort` - Load transfer server port
- `LTServer` - Load transfer server address
- `ServerAddress` - Primary server address
- `ServerPort` - Primary server port
- `FileLoggingLevel` - File logging level
- `UploadFileToSFTPServer` - SFTP upload flag
- `SFTPURL` - SFTP server URL
- `SFTPUserName` - SFTP username
- `SFTPFilePath` - SFTP file path
- `SFTPPrivateKey` - SFTP private key

### Azure Configuration
- `KeyVaultName` - Azure Key Vault name
- `AzureADApplicationId` - Azure AD application ID
- `AzureADPassword` - Azure AD password

### FTP Configuration
- `FTPServerAddress` - FTP server address
- `FTPUsername` - FTP username
- `FTPPassword` - FTP password
- `FTPPort` - FTP port

## Validation Rules

### Customer Validation
- `MatchCode`: Max 50 characters
- `Name`: Required, max 150 characters
- `Description`: Max 1000 characters
- `Number`: Max 50 characters
- `ERPNumber`: Max 25 characters
- `ObjectNumber`: Max 20 characters
- `AccountNumber`: Max 20 characters
- `ATGSiteNumber1/2`: Max 20 characters
- `InterfaceSiteNumber1/2`: Max 25 characters
- `NonVMIOrderQuantityIncreasePercentage`: Range 0-100
- `NonVMIOrderQuantityDecreasePercentage`: Range 0-100
- `SalesReference`: Max 20 characters

### Entity Framework Context
Uses `Microsoft.EntityFrameworkCore` with `IdentityDbContext` for authentication.

**Note**: Many configuration values in actual files are empty strings, indicating environment-specific deployment configuration.