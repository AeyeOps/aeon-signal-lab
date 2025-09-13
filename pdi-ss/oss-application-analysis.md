# OSS Application Deep Dive Analysis
**Account:** 950940698427  
**Date:** 2025-08-08  
**Profile:** pdi-ss-awsadmin  

## Executive Summary

The OSS (Operations Support System) is a critical legacy enterprise platform supporting PDI Software's petroleum and convenience retail operations. Originally an on-premises system, it was migrated to AWS in late 2021 and continues to serve as the backbone for fuel management, store operations, and data integration across multiple customer sites.

---

## System Architecture Overview

### Core Components

```
┌─────────────────────────────────────────────────────────────┐
│                    External Systems                          │
│              (10.142.52.0/24, 10.210.x.x)                   │
└──────────────────────┬──────────────────────────────────────┘
                       │ Port 5001 (UDP/TCP)
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                  PROD::OSS (Primary)                         │
│                 i-07ae2ec1fe038164a                          │
│                  t3a.2xlarge (8 vCPU, 32GB)                  │
│                    10.232.132.70                             │
├─────────────────────────────────────────────────────────────┤
│ Services:                                                    │
│ • Web (80/443)           • Custom Apps (50000-50100)        │
│ • Java Apps (8080/8443)  • SMTP (25)                        │
│ • SQL Server (1433)      • FTP (21)                         │
│ • RDP (3389)            • SSH (22)                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                PROD::OSS-BD (Backend)                        │
│                 i-074208fbc3696a16b                          │
│                   t3.small (2 vCPU, 2GB)                     │
│                    10.232.132.71                             │
│            Database Connection Broker/Middleware             │
└────────┬─────────────────────────────────┬──────────────────┘
         │                                 │
         ↓                                 ↓
┌──────────────────────┐         ┌──────────────────────┐
│   Oracle Database    │         │   SQL Server ECM     │
│   prod-oracle-1      │         │   (Enterprise Content│
│   CPROD Database     │         │    Management)       │
│   1.5TB / 6500 IOPS  │         │   130GB+ Database    │
└──────────────────────┘         └──────────────────────┘
```

---

## Application Components Analysis

### 1. PROD::OSS - Main Application Server

**Infrastructure Profile:**
- **Instance Type:** t3a.2xlarge (AMD-based, cost-optimized)
- **Resources:** 8 vCPU, 32GB RAM, 100GB storage
- **Launch Date:** December 6, 2021
- **Uptime:** 3+ years continuous operation

**Technology Stack Indicators:**
```
Port Analysis:
├── Web Tier
│   ├── 80/443 (HTTP/HTTPS) - Customer-facing web interfaces
│   └── 8080/8443 - Java application servers (Tomcat/JBoss likely)
├── Database Connectivity  
│   ├── 1433 (SQL Server) - Direct database connections
│   └── 1535 (Oracle) - Via security group rules
├── Integration Services
│   ├── 5001 (UDP/TCP) - Proprietary protocol from 10.142.52.0/24
│   ├── 21 (FTP) - File transfers (likely for batch processing)
│   └── 25 (SMTP) - Email notifications/alerts
├── Management Access
│   ├── 3389 (RDP) - Windows remote desktop
│   └── 22 (SSH) - Linux administration
└── Custom Services
    └── 50000-50100 - Application-specific services
```

**Application Characteristics:**
- **Hybrid OS Environment:** Both Windows (RDP) and Linux components
- **Multi-Protocol Support:** Web, database, file transfer, messaging
- **Legacy Integration:** Maintains connectivity to on-premises networks
- **High Port Range Services:** Custom applications on 50000-50100

### 2. PROD::OSS-BD - Backend Database Layer

**Infrastructure Profile:**
- **Instance Type:** t3.small (minimal resources)
- **Resources:** 2 vCPU, 2GB RAM, 16GB storage
- **Launch Date:** July 30, 2022 (7 months after main OSS)
- **Purpose:** Database abstraction/connection pooling

**Architectural Role:**
- Acts as a database broker between application and data layers
- Likely handles connection pooling and query routing
- Separates application logic from direct database access
- Added post-migration to improve database performance

### 3. Oracle Database (CPROD)

**Configuration:**
- **Instance:** prod-oracle-1
- **Class:** db.m5.2xlarge (8 vCPU, 32GB RAM)
- **Storage:** 1.5TB with 6500 provisioned IOPS
- **Version:** Oracle SE2 19.0.0.0
- **Database Name:** CPROD (likely "Customer Production")

**DNS Aliases:**
```
osql1.cs1.cybera.net → prod-oracle-1.cnnxw3xykjwz.us-east-2.rds.amazonaws.com
osql1.cs1.sbb.cybera.net → prod-oracle-1.cnnxw3xykjwz.us-east-2.rds.amazonaws.com
```

**Usage Patterns:**
- Primary transactional database
- Customer site data segregation (cs1 = Customer Site 1)
- High IOPS configuration suggests heavy transaction load
- 35-day backup retention for compliance

### 4. ECM System (Enterprise Content Management)

**Evidence:**
```
S3 Bucket: ecmdb
├── ecm_backup_2025_05_09_040002_3077070.bak (132GB)
├── ecm_backup_2025_05_10_040001_9436731.bak (132GB)
├── ecm_backup_2025_06_03_040002_4833654.bak (136GB)
└── importer_backup_2025_05_06_040002_1879221.bak (1.9GB)
```

**Characteristics:**
- SQL Server 2016-based system
- Massive data volume (130GB+ per backup)
- Separate "importer" database for ETL operations
- Regular backup schedule (4 AM UTC)
- DMS migration evidence in CloudWatch logs

---

## Business Domain Analysis

### Primary Use Case: Petroleum/Retail Operations

**Fuel Management System:**
```
Core Functions:
├── Tank Monitoring
│   ├── Inventory levels
│   ├── Delivery scheduling
│   └── Compliance tracking
├── Price Management
│   ├── Multi-site pricing
│   ├── Competitor analysis
│   └── Margin optimization
├── Logistics Coordination
│   ├── Delivery routing
│   ├── Driver management
│   └── Terminal operations
└── Regulatory Compliance
    ├── Environmental reporting
    ├── Tax documentation
    └── Audit trails
```

**Store Operations Support:**
```
Retail Functions:
├── POS Backend
│   ├── Transaction processing
│   ├── Payment reconciliation
│   └── Loyalty programs
├── Inventory Management
│   ├── Stock levels
│   ├── Reorder points
│   └── Vendor management
├── Multi-Site Operations
│   ├── Store performance
│   ├── Regional aggregation
│   └── Corporate reporting
└── Integration Hub
    ├── Store systems (via port 5001)
    ├── Corporate systems
    └── Third-party services
```

### Customer Architecture: "Cybera"

**Domain Structure:**
- **cybera.net:** Private hosted zone
- **cs1:** Customer Site 1 designation
- **sbb:** Additional site/brand identifier
- **Multi-tenancy:** Designed for multiple customer sites

**Network Segmentation:**
- Production VPC: 10.232.132.0/22
- External integrations: 10.142.52.0/24 (likely VPN to customer sites)
- Legacy connectivity: 10.210.x.x networks

---

## System Evolution & Migration History

### Timeline

**Phase 1: Initial AWS Migration (Nov-Dec 2021)**
- November 15: JR-Prod-Test instance launched (testing)
- November 30: Test instance .233 launched
- December 6: PROD::OSS main server deployed

**Phase 2: Stabilization (2022)**
- March 23: Windows services added
- July 30: OSS-BD backend layer introduced
- August: Additional Windows/SQL Server components

**Phase 3: Modernization Attempts (2023-2025)**
- VueManager development (Vue.js frontend)
- ECM migration projects
- Continued legacy support

### Architecture Patterns

**Lift-and-Shift Indicators:**
- Wide-open security groups (0.0.0.0/0)
- Direct port mappings from on-premises
- No cloud-native services adoption
- Manual instance management

**Technical Debt:**
- No load balancing
- Single points of failure
- No auto-scaling
- Limited monitoring/observability
- Security group over-permissiveness

---

## Critical Observations & Risks

### Security Concerns

**High Priority:**
1. **SQL Server port (1433) open to internet**
   - Risk: Direct database access exposure
   - Recommendation: Restrict to specific IPs

2. **Wide-open production security groups**
   - Risk: Unnecessary attack surface
   - Recommendation: Implement least-privilege access

3. **No Web Application Firewall**
   - Risk: Application-layer attacks
   - Recommendation: Deploy AWS WAF

### Operational Risks

**Single Points of Failure:**
- No Multi-AZ for Oracle RDS
- Single instance for each application component
- No load balancing for web services

**Disaster Recovery Gaps:**
- No documented DR strategy
- Manual backup processes
- No cross-region replication

### Performance Considerations

**Current State:**
- t3a.2xlarge may be undersized for peak loads
- Database connection pooling through OSS-BD
- 6500 IOPS may limit during batch processing

**Optimization Opportunities:**
- Implement ElastiCache for session/query caching
- Consider Aurora PostgreSQL for better performance
- Add CloudFront for static content delivery

---

## Recommendations

### Immediate Actions (Week 1)
1. **Security Hardening**
   - Restrict security group rules to known IPs
   - Enable GuardDuty threat detection
   - Implement AWS WAF for web applications

2. **Backup Verification**
   - Test restore procedures
   - Document recovery processes
   - Implement automated backup testing

### Short-term Improvements (Month 1)
1. **High Availability**
   - Enable Multi-AZ for Oracle RDS
   - Implement Application Load Balancer
   - Create Auto Scaling groups

2. **Monitoring Enhancement**
   - Deploy CloudWatch dashboards
   - Set up critical alerts
   - Implement application-level monitoring

### Long-term Modernization (Quarter 1-2)
1. **Application Refactoring**
   - Containerize application components
   - Implement microservices architecture
   - Adopt cloud-native services

2. **Database Optimization**
   - Evaluate Aurora migration
   - Implement read replicas
   - Consider database sharding

---

## Conclusion

The OSS platform represents a critical business system that has been successfully migrated to AWS but retains significant technical debt from its on-premises origins. While functional and stable, it requires immediate security hardening and gradual modernization to fully leverage cloud capabilities and ensure long-term sustainability.

The system's complexity and business criticality suggest a phased approach to improvements, prioritizing security and availability enhancements while planning for eventual re-architecture.

---

*Analysis completed: 2025-08-08*  
*Analyst: AWS Infrastructure Assessment Team*