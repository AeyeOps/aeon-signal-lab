# AWS Resource Inventory - Account 950940698427

**Account ID:** 950940698427  
**Profile:** pdi-ss-awsadmin  
**Scan Date:** 2025-08-08  
**Primary Regions:** us-east-1, us-east-2  
**Secondary Regions Scanned:** us-west-2

## Executive Summary

This inventory reveals a mature AWS infrastructure with resources primarily concentrated in **us-east-2** region. The account shows evidence of legacy systems, active production environments, and development workloads. Key findings include:

- **5 EC2 instances** running across us-east-2 (production Oracle systems, test instances)
- **1 production RDS Oracle database** (db.m5.2xlarge, 1.5TB storage)
- **6 S3 buckets** including Elastic Beanstalk and application data
- **4 VPCs** with well-organized subnet architecture
- **AWS Control Tower** governance framework implemented
- **AWS Transfer Family** server for file transfers

---

## 1. Compute Resources

### EC2 Instances (us-east-2)

#### Production Systems
| Instance ID | Name | Type | State | AZ | Subnet | Launch Date |
|-------------|------|------|-------|----|---------|----- |
| `i-07ae2ec1fe038164a` | PROD::OSS | t3a.2xlarge | running | us-east-2a | subnet-059b43c5941620511 | 2021-12-06 |
| `i-074208fbc3696a16b` | PROD::OSS-BD | t3.small | running | us-east-2a | subnet-059b43c5941620511 | 2021-12-07 |
| `i-08ba3d652706b683b` | PROD::Windows | t2.small | running | us-east-2a | subnet-059b43c5941620511 | 2022-03-23 |

**Key Configuration:**
- **PROD::OSS** (i-07ae2ec1fe038164a): Main production server, 8 vCPU, 32GB RAM, 100GB storage
- **PROD::OSS-BD** (i-074208fbc3696a16b): Backend database server, 2 vCPU, 2GB RAM, 16GB storage
- All production instances use security group `sg-06c9c7c1972900964` (PROD::OSS-SG)

#### Test/Development Systems  
| Instance ID | Name | Type | State | AZ | Subnet |
|-------------|------|------|-------|----|---------| 
| `i-0d0a9ad64b6f9c5e0` | JR-Prod-Test | t2.micro | running | us-east-2b | subnet-07a83b33b1bf5d39f |
| `i-02829b9c1ef2929fc` | What is this? .233 | t3.small | running | us-east-2b | subnet-07a83b33b1bf5d39f |

### Lambda Functions

#### us-east-1 & us-east-2
- **aws-controltower-NotificationForwarder**
  - Runtime: Python 3.9
  - Purpose: SNS message forwarding for AWS Control Tower
  - Memory: 128MB, Timeout: 60s

#### us-west-2
- **StackSet-nOps-Integration-r-NopsGetProjectMetadata**
  - Runtime: Python 3.12  
  - Purpose: nOps integration for project metadata
- **StackSet-nOps-Integration-r-tixs-8955-NopsCallBack**
  - Runtime: Python 3.12
  - Purpose: nOps infrastructure callback updates

### Container Services
- **ECS Clusters**: No active clusters found
- **EKS Clusters**: None detected
- **Fargate**: No standalone Fargate services detected

---

## 2. Storage Resources

### S3 Buckets (Global)
| Bucket Name | Creation Date | Purpose |
|-------------|---------------|---------|
| `810f4987f6ae4eaf9c993fb32d54c4c9-logs` | 2023-01-19 | Log storage |
| `ecmdb` | 2023-06-02 | ECM database related |
| `elasticbeanstalk-us-east-1-950940698427` | 2021-08-31 | Elastic Beanstalk artifacts |
| `elasticbeanstalk-us-east-2-950940698427` | 2022-04-26 | Elastic Beanstalk artifacts |
| `rackspace-df11d000358f6ab1651255087eeedd66f37015d2` | 2023-01-19 | Rackspace integration |
| `virtualnoc` | 2021-08-23 | Virtual NOC application |

### EBS Volumes (us-east-2)
**Production Volumes:**
- **vol-0cfe4ae14b2b526bb**: 100GB gp2, attached to PROD::OSS (i-07ae2ec1fe038164a)
- **vol-07baadfd3b7478615**: 16GB gp2, attached to PROD::OSS-BD (i-074208fbc3696a16b)
- **vol-0ac18fa2d4d8125b7**: 1024GB gp2, attached to ECM system (i-0c357e19465e72cd9)

**Development/Test Volumes:**
- **vol-0993f055d4793a43d**: 8GB gp2, JR-Prod-Test instance
- **vol-0e5910fe09b4ae1fd**: 8GB gp2, What is this? .233 instance

### Backup Infrastructure
- **AWS Backup Vault**: `aws/efs/automatic-backup-vault`
  - 35 recovery points
  - EFS automatic backups
  - KMS encryption: key/49193062-e79c-468b-b170-d4d14d1cda9e

---

## 3. Database Resources

### RDS Instances (us-east-2)

#### Production Oracle Database
**Instance:** `prod-oracle-1`
- **Class:** db.m5.2xlarge (8 vCPU, 32GB RAM)
- **Engine:** Oracle SE2 19.0.0.0.ru-2022-04.rur-2022-04.r1  
- **Storage:** 1500GB io1 (6500 IOPS)
- **Endpoint:** prod-oracle-1.cnnxw3xykjwz.us-east-2.rds.amazonaws.com:1535
- **Status:** Available
- **Multi-AZ:** Disabled
- **Backup:** 35-day retention, 6:39-7:09 UTC window
- **VPC:** vpc-01b1c385fdf39bfa0 (PROD:BACKOFFICE)
- **Security Group:** sg-0e27e30869ecd335f (PROD::Oracle-SG)
- **Performance Insights:** Enabled (7-day retention)
- **Enhanced Monitoring:** 30-second intervals

**Historical Database (us-east-2):**
- **free-dev-vue-db1-0**: Development PostgreSQL instance (logs indicate historical usage)

### DynamoDB Tables
- **us-east-2**: No active tables found
- **us-east-1**: No active tables found

---

## 4. Networking Infrastructure

### VPCs (us-east-2)

#### Production VPC
**vpc-01b1c385fdf39bfa0** - PROD:BACKOFFICE
- **CIDR:** 10.232.132.0/22
- **Subnets:**
  - `subnet-031bb05a19e60295c`: PROD::Oracle-e-2a (10.232.132.0/28) - us-east-2a
  - `subnet-0e2f531308a5a385d`: PROD::Oracle-e-2b (10.232.132.16/28) - us-east-2b  
  - `subnet-059b43c5941620511`: PROD::OSS (10.232.132.64/27) - us-east-2a
  - `subnet-0c99f5270c5c97200`: PROD::Management-Misc (10.232.132.32/28) - us-east-2b
  - `subnet-07a83b33b1bf5d39f`: Public-LB-Prod-AZ2 (10.232.135.224/27) - us-east-2b

#### Development VPC  
**vpc-04d5aa6415aef3e97** - DEV:BACKOFFICE
- **CIDR:** 10.232.0.0/22
- **Subnets:**
  - `subnet-0ace69ae6dac54cac`: DV::Oracle-e-2a (10.232.0.16/28) - us-east-2a
  - `subnet-0c81885a01c4974b9`: DV::Oracle-e-2b (10.232.0.0/28) - us-east-2b
  - `subnet-0b6ba676b533576d0`: DV::ManagementMisc (10.232.3.0/27) - us-east-2a
  - `subnet-0b1eea2663f1cf8b8`: Public-LB-Dev2 (10.232.3.224/27) - us-east-2b

#### Special Purpose VPCs
**vpc-059659555b1c42dcd** - vpc-ecmdb-ftp
- **CIDR:** 10.244.0.0/24  
- **Purpose:** ECM database FTP operations
- **Subnet:** subnet-09bec7b784f0c997a (10.244.0.0/24)

**vpc-5f16e534** - Default VPC (!!!DO NOT USE!!!)  
- **CIDR:** 172.31.0.0/16
- **Status:** Marked for non-use, contains default subnets

### Security Groups (Key Groups)

#### Production Security Groups
**sg-06c9c7c1972900964** - PROD::OSS-SG
- **Inbound Rules:**
  - SSH (22), HTTP (80), HTTPS (443)
  - SQL Server (1433), FTP (21), SMTP (25)
  - Custom ports: 8080, 8443, 3389 (RDP), 50000-50100
  - ICMP from anywhere
- **Applied to:** Production OSS instances

**sg-0e27e30869ecd335f** - PROD::Oracle-SG  
- **Inbound Rules:**
  - Oracle port 1535 from anywhere
  - HTTP 8080 from anywhere
- **Applied to:** Production Oracle RDS instance

#### Development/Test Security Groups  
**sg-0c740a85971e9dff9** - jruzicka-test-prod
- **Inbound Rules:**
  - SSH (22) from internal networks
  - Oracle ports 1535-1600 from 10.162.24.128/25
  - ICMP from anywhere

### Load Balancers
- **Application Load Balancers (ALB)**: None found
- **Network Load Balancers (NLB)**: None found  
- **Classic Load Balancers**: None found

---

## 5. Application Services

### API Gateway
- **REST APIs**: None found in primary regions
- **HTTP APIs**: None detected
- **WebSocket APIs**: None detected

### Message Queuing
**SQS Queues (us-east-2):** None found  
**SNS Topics (us-east-2):**
- `Default_CloudWatch_Alarms_Topic`
- `aws-controltower-SecurityNotifications`  
- `rackspace-support` (multiple priority levels: emergency, standard, urgent)

### Event Processing
**EventBridge:** Default event bus present (assumed)
**Step Functions:** No state machines detected

---

## 6. Security & Identity

### IAM Roles (Key Roles)
**AWS Control Tower Roles:**
- `aws-controltower-AdministratorExecutionRole`
- `aws-controltower-ReadOnlyExecutionRole`  
- `aws-controltower-ConfigRecorderRole`
- `aws-controltower-CloudWatchLogsRole`

**SSO Roles:**
- `AWSReservedSSO_AWSAdministratorAccess_9a7cbe5c232ee083`
- `AWSReservedSSO_AWSPowerUserAccess_b355475f4918184b`
- `AWSReservedSSO_AWSReadOnlyAccess_26052b830d5fb569`
- `AWSReservedSSO_SecurityAudit_2043667054d245f6`

**Service Roles:**
- `aws-elasticbeanstalk-ec2-role` & `aws-elasticbeanstalk-service-role`
- `AWSCloud9SSMAccessRole` (Cloud9 development environment)
- Various AWS service-linked roles for ECS, GuardDuty, CloudTrail, etc.

### KMS Keys (us-east-2)
- **10 KMS keys** total
- Key `43616c6f-6264-4d46-ac95-74914a7502a9`: Used for RDS Performance Insights
- Key `49193062-e79c-468b-b170-d4d14d1cda9e`: Used for EFS Backup vault

### Secrets Manager
- **us-east-2**: No secrets found
- **us-east-1**: No secrets found

---

## 7. Analytics & ML Services

### Data Analytics
**AWS Glue:** No crawlers or jobs detected  
**Amazon Athena:** Standard service available  
**Amazon Kinesis:** No streams detected  

### Machine Learning  
**SageMaker:** No notebooks or endpoints found

---

## 8. Developer Tools

### Code Services
**AWS CodeCommit:** No repositories detected  
**AWS CodeBuild:** No build projects found  
**AWS CodePipeline:** No pipelines detected

### CloudFormation Stacks (us-east-2)
- `StackSet-AWSControlTowerBP-BASELINE-CONFIG-*`: AWS Control Tower baseline configuration
- `StackSet-AWSControlTowerBP-BASELINE-CLOUDWATCH-*`: Control Tower CloudWatch setup  
- `aws-cloud9-JB-C9-*`: Cloud9 development environment stack

---

## 9. Monitoring & Observability

### CloudWatch Logs (us-east-2)
**ECS Container Insights:**
- `/aws/ecs/containerinsights/*/performance` (multiple clusters: VueManager, api-dev-0, frontend-dev-0, etc.)

**Lambda Logs:**
- `/aws/lambda/aws-controltower-NotificationForwarder`

**RDS Logs:**
- `/aws/rds/instance/prod-oracle-1/*` (alert, audit, listener logs - **Expected but not visible in current scan**)
- `/aws/rds/instance/dv-oraclerdsdatabase/*` (development Oracle logs)
- `/aws/rds/instance/free-dev-vue-db1-0/postgresql` (54MB stored)

**AWS Transfer Family:**
- Multiple Transfer server log groups with activity logs

### CloudTrail
- **Service-linked role present:** `AWSServiceRoleForCloudTrail`
- **Logs role:** `aws-controltower-CloudWatchLogsRole`

### Config
- **AWS Config enabled** via Control Tower baseline
- **Service role:** `aws-controltower-ConfigRecorderRole`

---

## 10. Other Services

### File Transfer
**AWS Transfer Family (us-east-2):**
- **Server ID:** `s-eb88e1e44aa04d999`
- **Domain:** S3  
- **Identity Provider:** Service Managed
- **Endpoint:** VPC endpoint
- **Status:** Online
- **Users:** 1 user configured

### Cloud9 Development
- **Environment:** `JB-C9-8d3ab42607b34994b78210e7e3f928ab`
- **CloudFormation Stack:** Active
- **Security Group:** `sg-0543b614bb2600d33`

### Route53
**Hosted Zones:**
- `cybera.net.` (Private hosted zone, 6 records)
- `local.` (AWS Cloud Map namespace integration)

### Elastic Beanstalk
- **Applications**: Evidence of historical usage (S3 buckets for artifacts)
- **Service role**: `aws-elasticbeanstalk-service-role` present

### GuardDuty  
- **Status:** Enabled (service-linked role present)
- **Service role:** `AWSServiceRoleForAmazonGuardDuty`

---

## Resource Relationships & Dependencies

### Critical Production Flow
```
Internet → VPC (vpc-01b1c385fdf39bfa0) → Security Groups → EC2 Instances
                                     ↓
                                Oracle RDS (prod-oracle-1) 
                                     ↓
                                S3 Buckets (backup/artifacts)
                                     ↓
                                CloudWatch Logs → SNS Notifications
```

### Key Dependencies
1. **PROD::OSS** instances depend on Oracle RDS database
2. **RDS Oracle** uses KMS key for Performance Insights encryption
3. **CloudWatch Logs** flow to Control Tower SNS topics
4. **Transfer Family** server connects to S3 buckets via VPC endpoint
5. **EC2 instances** use EBS volumes for persistent storage

### Security Model
- **AWS SSO** provides federated access
- **Control Tower** enforces baseline governance
- **Security Groups** implement network-level controls  
- **KMS** provides encryption at rest
- **GuardDuty** monitors for security threats

---

## Regional Distribution Summary

| Region | EC2 | RDS | Lambda | S3 | Key Services |
|--------|-----|-----|--------|----|----|
| **us-east-1** | 0 | 0 | 1 | Global | Control Tower Lambda |
| **us-east-2** | 5 | 1 | 1 | Global | **Primary production region** |
| **us-west-2** | 0 | 0 | 3 | Global | nOps integration, Control Tower |
| **Other regions** | 0 | 0 | 0 | Global | Standard AWS services |

---

## Recommendations

### Cost Optimization
1. **Review unused resources**: Several test instances may be candidates for right-sizing or termination
2. **RDS optimization**: Consider Reserved Instances for the production Oracle database  
3. **Storage optimization**: Review EBS volume utilization and implement lifecycle policies

### Security Enhancements  
1. **Security Group hardening**: Restrict PROD::OSS-SG rules from 0.0.0.0/0 to specific IP ranges
2. **Secrets management**: Migrate hardcoded credentials to AWS Secrets Manager
3. **Encryption**: Enable encryption for non-encrypted EBS volumes

### Operational Excellence
1. **Tagging strategy**: Implement consistent resource tagging for cost allocation
2. **Monitoring**: Expand CloudWatch metrics and alarms for production systems
3. **Backup strategy**: Extend AWS Backup beyond EFS to cover EC2 and RDS

### High Availability
1. **Multi-AZ deployment**: Enable Multi-AZ for the production Oracle RDS instance
2. **Load balancers**: Consider implementing ALB for production web applications
3. **Auto Scaling**: Evaluate Auto Scaling Groups for production EC2 workloads

---

*This inventory was generated on 2025-08-08 using automated AWS CLI scanning across primary regions. Resource details are current as of the scan date and may have changed.*