# PDI-SS Environment Remediation Playbook
**Account:** 950940698427  
**Created:** 2025-08-08  
**Profile:** pdi-ss-awsadmin  
**Severity:** CRITICAL - Immediate action required

---

## 🚨 EMERGENCY RESPONSE - Day 0 (IMMEDIATE)

### Critical Security Fixes (Complete within 24 hours)

#### 1. Lock Down Database Access
```bash
# CRITICAL: Oracle database exposed on port 1535
# Update PROD::Oracle-SG (sg-0e27e30869ecd335f)

# First, identify legitimate source IPs
aws ec2 describe-instances --profile pdi-ss-awsadmin --region us-east-2 \
  --instance-ids i-07ae2ec1fe038164a i-074208fbc3696a16b \
  --query 'Reservations[*].Instances[*].PrivateIpAddress'

# Create new security group rule (replace with actual app subnet)
aws ec2 revoke-security-group-ingress --profile pdi-ss-awsadmin --region us-east-2 \
  --group-id sg-0e27e30869ecd335f \
  --ip-permissions IpProtocol=tcp,FromPort=1535,ToPort=1535,IpRanges='[{CidrIp=0.0.0.0/0}]'

aws ec2 authorize-security-group-ingress --profile pdi-ss-awsadmin --region us-east-2 \
  --group-id sg-0e27e30869ecd335f \
  --ip-permissions IpProtocol=tcp,FromPort=1535,ToPort=1535,IpRanges='[{CidrIp=10.232.132.64/27,Description=PROD-OSS-Subnet}]'
```

#### 2. Rotate Ancient Access Key
```bash
# CRITICAL: 3+ year old access key for jb_api_key

# Step 1: Create new access key
aws iam create-access-key --profile pdi-ss-awsadmin \
  --user-name jb_api_key > new-key-backup.json

# Step 2: Update all applications using this key
# Check CloudTrail for where it's being used:
aws cloudtrail lookup-events --profile pdi-ss-awsadmin \
  --lookup-attributes AttributeKey=AccessKeyId,AttributeValue=AKIA522D3Q45ZLPMACU2 \
  --start-time 2025-08-01T00:00:00Z \
  --query 'Events[*].[EventName,SourceIPAddress,UserAgent]'

# Step 3: After confirming new key works, deactivate old key
aws iam update-access-key --profile pdi-ss-awsadmin \
  --user-name jb_api_key \
  --access-key-id AKIA522D3Q45ZLPMACU2 \
  --status Inactive

# Step 4: After 7 days, delete old key
# aws iam delete-access-key --profile pdi-ss-awsadmin \
#   --user-name jb_api_key \
#   --access-key-id AKIA522D3Q45ZLPMACU2
```

#### 3. Close RDP Access
```bash
# CRITICAL: Windows RDP (3389) open to internet
# Update PROD::OSS-SG (sg-06c9c7c1972900964)

# Revoke public RDP access
aws ec2 revoke-security-group-ingress --profile pdi-ss-awsadmin --region us-east-2 \
  --group-id sg-06c9c7c1972900964 \
  --ip-permissions IpProtocol=tcp,FromPort=3389,ToPort=3389,IpRanges='[{CidrIp=0.0.0.0/0}]'

# Add restricted RDP access (replace with your admin IP/VPN)
aws ec2 authorize-security-group-ingress --profile pdi-ss-awsadmin --region us-east-2 \
  --group-id sg-06c9c7c1972900964 \
  --ip-permissions IpProtocol=tcp,FromPort=3389,ToPort=3389,IpRanges='[{CidrIp=YOUR_ADMIN_IP/32,Description=Admin-RDP-Access}]'
```

---

## 📅 WEEK 1 REMEDIATION

### Day 1-2: Security Hardening

#### Fix All Internet-Exposed Services
```bash
# Script to audit all security groups with 0.0.0.0/0
cat > audit-security-groups.sh << 'EOF'
#!/bin/bash
PROFILE="pdi-ss-awsadmin"
REGION="us-east-2"

echo "Security Groups with Internet Exposure:"
echo "======================================="

aws ec2 describe-security-groups --profile $PROFILE --region $REGION \
  --query 'SecurityGroups[?IpPermissions[?IpRanges[?CidrIp==`0.0.0.0/0`]]]' \
  --output json | jq -r '.[] | 
  "GroupId: \(.GroupId)\nGroupName: \(.GroupName)\nRules:"' 

for sg in $(aws ec2 describe-security-groups --profile $PROFILE --region $REGION \
  --query 'SecurityGroups[?IpPermissions[?IpRanges[?CidrIp==`0.0.0.0/0`]]].GroupId' \
  --output text); do
  
  echo "Fixing Security Group: $sg"
  aws ec2 describe-security-groups --profile $PROFILE --region $REGION \
    --group-ids $sg \
    --query 'SecurityGroups[0].IpPermissions[?IpRanges[?CidrIp==`0.0.0.0/0`]]'
done
EOF

chmod +x audit-security-groups.sh
./audit-security-groups.sh
```

#### Remove Unused IAM Users
```bash
# Delete unused IAM users
aws iam delete-login-profile --profile pdi-ss-awsadmin --user-name ecm_user 2>/dev/null
aws iam delete-user --profile pdi-ss-awsadmin --user-name ecm_user

aws iam delete-login-profile --profile pdi-ss-awsadmin --user-name ecm_to_ecr 2>/dev/null
aws iam delete-user --profile pdi-ss-awsadmin --user-name ecm_to_ecr
```

### Day 3-4: Cost Quick Wins

#### Terminate Stopped Instances
```bash
# Create AMIs before termination (for backup)
STOPPED_INSTANCES="i-030a062760fb005af i-029b697a169e188ca i-0817daf64a08871a6 i-0c357e19465e72cd9 i-02c98c476ac41e4b0"

for instance in $STOPPED_INSTANCES; do
  echo "Creating AMI for $instance"
  aws ec2 create-image --profile pdi-ss-awsadmin --region us-east-2 \
    --instance-id $instance \
    --name "backup-before-termination-$instance-$(date +%Y%m%d)" \
    --description "Backup before termination" \
    --no-reboot
done

# Wait for AMIs to be available, then terminate
echo "After AMIs are available, terminate with:"
for instance in $STOPPED_INSTANCES; do
  echo "aws ec2 terminate-instances --profile pdi-ss-awsadmin --region us-east-2 --instance-ids $instance"
done
```

#### Right-size EC2 Instances
```bash
# Generate right-sizing recommendations based on CloudWatch metrics
cat > analyze-rightsizing.sh << 'EOF'
#!/bin/bash
PROFILE="pdi-ss-awsadmin"
REGION="us-east-2"

# Check CPU utilization for running instances
INSTANCES=$(aws ec2 describe-instances --profile $PROFILE --region $REGION \
  --filters "Name=instance-state-name,Values=running" \
  --query 'Reservations[*].Instances[*].[InstanceId,InstanceType,Tags[?Key==`Name`].Value|[0]]' \
  --output text)

echo "Instance Right-Sizing Analysis"
echo "=============================="
while IFS=$'\t' read -r id type name; do
  echo "Instance: $name ($id) - Type: $type"
  
  # Get average CPU for last 7 days
  avg_cpu=$(aws cloudwatch get-metric-statistics --profile $PROFILE --region $REGION \
    --namespace AWS/EC2 --metric-name CPUUtilization \
    --dimensions Name=InstanceId,Value=$id \
    --start-time $(date -u -d '7 days ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 3600 --statistics Average \
    --query 'Datapoints[].Average' --output json | \
    jq 'add/length')
  
  echo "  Average CPU: ${avg_cpu}%"
  
  # Recommend downsizing if CPU < 10%
  if (( $(echo "$avg_cpu < 10" | bc -l) )); then
    echo "  ⚠️  RECOMMENDATION: Downsize instance (CPU < 10%)"
  fi
  echo ""
done <<< "$INSTANCES"
EOF

chmod +x analyze-rightsizing.sh
./analyze-rightsizing.sh
```

### Day 5: Monitoring Setup

#### Enable CloudWatch Detailed Monitoring
```bash
# Enable detailed monitoring for production instances
aws ec2 monitor-instances --profile pdi-ss-awsadmin --region us-east-2 \
  --instance-ids i-07ae2ec1fe038164a i-074208fbc3696a16b i-08ba3d652706b683b

# Create CPU alarms for production instances
aws cloudwatch put-metric-alarm --profile pdi-ss-awsadmin --region us-east-2 \
  --alarm-name "PROD-OSS-HighCPU" \
  --alarm-description "Alert when PROD::OSS CPU exceeds 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/EC2 \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --dimensions Name=InstanceId,Value=i-07ae2ec1fe038164a \
  --evaluation-periods 2 \
  --alarm-actions arn:aws:sns:us-east-2:950940698427:Default_CloudWatch_Alarms_Topic
```

#### Create Cost Anomaly Detector
```bash
# Set up AWS Cost Anomaly Detection
aws ce create-anomaly-detector --profile pdi-ss-awsadmin \
  --anomaly-detector '{
    "AnomalyDetectorName": "PDI-SS-Cost-Detector",
    "DimensionValues": ["SERVICE"],
    "MonitorDimension": "SERVICE"
  }'

# Create anomaly subscription
aws ce create-anomaly-subscription --profile pdi-ss-awsadmin \
  --anomaly-subscription '{
    "SubscriptionName": "PDI-SS-Cost-Alerts",
    "Threshold": 100.0,
    "Frequency": "DAILY",
    "MonitorArnList": ["arn:aws:ce::950940698427:anomalydetector:*"],
    "Subscribers": [{
      "Address": "your-email@example.com",
      "Type": "EMAIL"
    }]
  }'
```

---

## 📅 WEEK 2-3 REMEDIATION

### Implement Multi-AZ for RDS
```bash
# Enable Multi-AZ for Oracle database (will cause brief downtime)
aws rds modify-db-instance --profile pdi-ss-awsadmin --region us-east-2 \
  --db-instance-identifier prod-oracle-1 \
  --multi-az \
  --apply-immediately

# Monitor the modification
aws rds describe-db-instances --profile pdi-ss-awsadmin --region us-east-2 \
  --db-instance-identifier prod-oracle-1 \
  --query 'DBInstances[0].DBInstanceStatus'
```

### Implement S3 Lifecycle Policies
```bash
# Create lifecycle policy for old backups
cat > s3-lifecycle-policy.json << 'EOF'
{
  "Rules": [
    {
      "Id": "DeleteOldBackups",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "backups/"
      },
      "Transitions": [
        {
          "Days": 30,
          "StorageClass": "STANDARD_IA"
        },
        {
          "Days": 90,
          "StorageClass": "GLACIER"
        }
      ],
      "Expiration": {
        "Days": 365
      }
    },
    {
      "Id": "DeleteOldLogs",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "logs/"
      },
      "Expiration": {
        "Days": 90
      }
    }
  ]
}
EOF

# Apply to relevant buckets
aws s3api put-bucket-lifecycle-configuration --profile pdi-ss-awsadmin \
  --bucket ecmdb \
  --lifecycle-configuration file://s3-lifecycle-policy.json
```

### Purchase Reserved Instances
```bash
# Get RI recommendations
aws ce get-reservation-purchase-recommendation --profile pdi-ss-awsadmin \
  --service "RDS" \
  --lookback-period-in-days SIXTY_DAYS \
  --term-in-years ONE_YEAR \
  --payment-option NO_UPFRONT

# Purchase RI for Oracle RDS (after review)
aws rds purchase-reserved-db-instances-offering --profile pdi-ss-awsadmin \
  --reserved-db-instances-offering-id <offering-id> \
  --reserved-db-instance-id "prod-oracle-1-ri" \
  --db-instance-count 1
```

---

## 📅 MONTH 1 REMEDIATION

### Implement Infrastructure as Code

#### Create CloudFormation Templates
```yaml
# Save as infrastructure-template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Description: 'PDI-SS Production Infrastructure'

Parameters:
  Environment:
    Type: String
    Default: production
    AllowedValues:
      - production
      - development
      - staging

Resources:
  ProductionVPC:
    Type: AWS::EC2::VPC
    Properties:
      CidrBlock: 10.232.132.0/22
      EnableDnsHostnames: true
      EnableDnsSupport: true
      Tags:
        - Key: Name
          Value: !Sub '${Environment}-vpc'
        - Key: Environment
          Value: !Ref Environment

  RestrictedSecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: Restricted access security group
      VpcId: !Ref ProductionVPC
      SecurityGroupIngress:
        - IpProtocol: tcp
          FromPort: 443
          ToPort: 443
          CidrIp: 10.232.132.0/22
          Description: HTTPS from VPC only
        - IpProtocol: tcp
          FromPort: 22
          ToPort: 22
          SourceSecurityGroupId: !Ref BastionSecurityGroup
          Description: SSH from Bastion only
      Tags:
        - Key: Name
          Value: !Sub '${Environment}-restricted-sg'

  BastionSecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: Bastion host security group
      VpcId: !Ref ProductionVPC
      SecurityGroupIngress:
        - IpProtocol: tcp
          FromPort: 22
          ToPort: 22
          CidrIp: YOUR_OFFICE_IP/32
          Description: SSH from office only
      Tags:
        - Key: Name
          Value: !Sub '${Environment}-bastion-sg'

Outputs:
  VPCId:
    Description: VPC ID
    Value: !Ref ProductionVPC
    Export:
      Name: !Sub '${AWS::StackName}-vpc-id'
```

### Implement Backup Strategy
```bash
# Create AWS Backup plan
cat > backup-plan.json << 'EOF'
{
  "BackupPlanName": "PDI-SS-Backup-Plan",
  "Rules": [
    {
      "RuleName": "DailyBackups",
      "TargetBackupVaultName": "Default",
      "ScheduleExpression": "cron(0 4 * * ? *)",
      "StartWindowMinutes": 60,
      "CompletionWindowMinutes": 120,
      "Lifecycle": {
        "DeleteAfterDays": 30,
        "MoveToColdStorageAfterDays": 7
      },
      "RecoveryPointTags": {
        "Environment": "Production",
        "Automated": "true"
      }
    },
    {
      "RuleName": "WeeklyBackups",
      "TargetBackupVaultName": "Default",
      "ScheduleExpression": "cron(0 6 ? * SUN *)",
      "StartWindowMinutes": 60,
      "CompletionWindowMinutes": 180,
      "Lifecycle": {
        "DeleteAfterDays": 90
      }
    }
  ]
}
EOF

aws backup create-backup-plan --profile pdi-ss-awsadmin \
  --backup-plan file://backup-plan.json

# Assign resources to backup plan
aws backup create-backup-selection --profile pdi-ss-awsadmin \
  --backup-plan-id <plan-id> \
  --backup-selection '{
    "SelectionName": "ProductionResources",
    "IamRoleArn": "arn:aws:iam::950940698427:role/service-role/AWSBackupDefaultServiceRole",
    "Resources": [
      "arn:aws:rds:us-east-2:950940698427:db:prod-oracle-1",
      "arn:aws:ec2:us-east-2:950940698427:instance/i-07ae2ec1fe038164a",
      "arn:aws:ec2:us-east-2:950940698427:instance/i-074208fbc3696a16b"
    ],
    "ListOfTags": [
      {
        "ConditionType": "STRINGEQUALS",
        "ConditionKey": "Environment",
        "ConditionValue": "Production"
      }
    ]
  }'
```

---

## 📅 MONTH 2-3 MODERNIZATION

### Phase 1: Containerization Assessment
```bash
# Install containerization assessment tools
pip install container-transform

# Analyze application for containerization
cat > analyze-containerization.sh << 'EOF'
#!/bin/bash
echo "Containerization Readiness Assessment"
echo "====================================="

# Check for stateful components
echo "1. Stateful Components:"
echo "   - Database connections: Oracle, SQL Server"
echo "   - File storage: Check for local file dependencies"
echo "   - Session management: Check for sticky sessions"

# Check for external dependencies
echo "2. External Dependencies:"
echo "   - Network ports: 80, 443, 8080, 8443, 50000-50100"
echo "   - External services: SMTP (25), FTP (21)"

# Generate Dockerfile template
cat > Dockerfile.template << 'DOCKERFILE'
FROM amazonlinux:2
LABEL maintainer="PDI-SS Team"

# Install dependencies
RUN yum update -y && \
    yum install -y java-11-amazon-corretto \
    && yum clean all

# Set working directory
WORKDIR /app

# Copy application files
COPY ./app /app

# Expose ports
EXPOSE 8080 8443

# Health check
HEALTHCHECK --interval=30s --timeout=3s \
  CMD curl -f http://localhost:8080/health || exit 1

# Run application
CMD ["java", "-jar", "application.jar"]
DOCKERFILE

echo "3. Dockerfile template created"
EOF

chmod +x analyze-containerization.sh
./analyze-containerization.sh
```

### Phase 2: Database Migration Planning
```bash
# Assess Oracle to Aurora PostgreSQL migration
aws dms create-replication-instance --profile pdi-ss-awsadmin \
  --replication-instance-identifier pdi-oracle-migration-test \
  --replication-instance-class dms.t3.medium \
  --vpc-security-group-ids sg-xxxxxx \
  --allocated-storage 100

# Create migration assessment
cat > migration-assessment.sql << 'EOF'
-- Oracle to PostgreSQL compatibility check
SELECT 
    object_type,
    COUNT(*) as count
FROM 
    all_objects
WHERE 
    owner = 'CPROD'
GROUP BY 
    object_type
ORDER BY 
    count DESC;

-- Check for Oracle-specific features
SELECT 
    'Sequences' as feature,
    COUNT(*) as count
FROM all_sequences
WHERE sequence_owner = 'CPROD'
UNION ALL
SELECT 
    'Stored Procedures',
    COUNT(*)
FROM all_procedures
WHERE owner = 'CPROD'
UNION ALL
SELECT 
    'Triggers',
    COUNT(*)
FROM all_triggers
WHERE owner = 'CPROD';
EOF
```

### Phase 3: Auto-Scaling Implementation
```bash
# Create launch template for auto-scaling
aws ec2 create-launch-template --profile pdi-ss-awsadmin --region us-east-2 \
  --launch-template-name OSS-AutoScale-Template \
  --launch-template-data '{
    "ImageId": "ami-xxxxxxxxx",
    "InstanceType": "t3.large",
    "SecurityGroupIds": ["sg-xxxxxxxxx"],
    "IamInstanceProfile": {
      "Name": "OSS-Instance-Profile"
    },
    "UserData": "IyEvYmluL2Jhc2gKc3VkbyB5dW0gdXBkYXRlIC15CnN1ZG8geXVtIGluc3RhbGwgLXkgYW1hem9uLWNsb3Vkd2F0Y2gtYWdlbnQ=",
    "TagSpecifications": [{
      "ResourceType": "instance",
      "Tags": [
        {"Key": "Name", "Value": "OSS-AutoScale-Instance"},
        {"Key": "Environment", "Value": "Production"}
      ]
    }]
  }'

# Create Auto Scaling group
aws autoscaling create-auto-scaling-group --profile pdi-ss-awsadmin --region us-east-2 \
  --auto-scaling-group-name OSS-AutoScale-Group \
  --launch-template '{
    "LaunchTemplateName": "OSS-AutoScale-Template",
    "Version": "$Latest"
  }' \
  --min-size 2 \
  --max-size 6 \
  --desired-capacity 2 \
  --vpc-zone-identifier "subnet-059b43c5941620511,subnet-07a83b33b1bf5d39f" \
  --health-check-type ELB \
  --health-check-grace-period 300 \
  --tags "Key=Environment,Value=Production,PropagateAtLaunch=true"
```

---

## 🔧 ONGOING MAINTENANCE

### Weekly Tasks
```bash
# Weekly security audit script
cat > weekly-audit.sh << 'EOF'
#!/bin/bash
PROFILE="pdi-ss-awsadmin"
REGION="us-east-2"
DATE=$(date +%Y-%m-%d)

echo "Weekly Security Audit - $DATE"
echo "================================"

# Check for public S3 buckets
echo "1. Checking S3 bucket policies..."
aws s3api list-buckets --profile $PROFILE --query 'Buckets[].Name' --output text | \
while read bucket; do
  aws s3api get-bucket-acl --profile $PROFILE --bucket $bucket \
    --query 'Grants[?Grantee.URI==`http://acs.amazonaws.com/groups/global/AllUsers`]' \
    --output json | jq -r '. | length' | \
  while read count; do
    if [ "$count" -gt 0 ]; then
      echo "  ⚠️  WARNING: $bucket has public access"
    fi
  done
done

# Check for unused access keys
echo "2. Checking IAM access keys..."
aws iam list-users --profile $PROFILE --query 'Users[].UserName' --output text | \
while read user; do
  aws iam list-access-keys --profile $PROFILE --user-name $user \
    --query 'AccessKeyMetadata[?Status==`Active`].[AccessKeyId,CreateDate]' \
    --output text | \
  while read key date; do
    age=$(( ($(date +%s) - $(date -d "$date" +%s)) / 86400 ))
    if [ $age -gt 90 ]; then
      echo "  ⚠️  WARNING: $user has key $key aged $age days"
    fi
  done
done

# Check security group changes
echo "3. Recent security group changes..."
aws cloudtrail lookup-events --profile $PROFILE \
  --lookup-attributes AttributeKey=EventName,AttributeValue=AuthorizeSecurityGroupIngress \
  --start-time $(date -d '7 days ago' +%Y-%m-%dT%H:%M:%S) \
  --query 'Events[].{Time:EventTime,User:Username,Group:Resources[0].ResourceName}' \
  --output table
EOF

chmod +x weekly-audit.sh
```

### Monthly Cost Review
```bash
# Monthly cost optimization script
cat > monthly-cost-review.sh << 'EOF'
#!/bin/bash
PROFILE="pdi-ss-awsadmin"

echo "Monthly Cost Optimization Review"
echo "================================"

# Get cost by service
aws ce get-cost-and-usage --profile $PROFILE \
  --time-period Start=$(date -d '1 month ago' +%Y-%m-01),End=$(date +%Y-%m-01) \
  --granularity MONTHLY \
  --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE \
  --query 'ResultsByTime[0].Groups[].{Service:Keys[0],Cost:Metrics.UnblendedCost.Amount}' \
  --output table

# Get RI utilization
aws ce get-reservation-utilization --profile $PROFILE \
  --time-period Start=$(date -d '1 month ago' +%Y-%m-01),End=$(date +%Y-%m-01) \
  --query 'UtilizationsByTime[0].Total.{Utilization:UtilizationPercentage,Savings:NetRISavings}' \
  --output json

# Get unused resources
echo "Checking for unused resources..."
aws ec2 describe-volumes --profile $PROFILE --region us-east-2 \
  --filters "Name=status,Values=available" \
  --query 'length(Volumes)' --output text | \
  xargs -I {} echo "  Unattached EBS volumes: {}"

aws ec2 describe-addresses --profile $PROFILE --region us-east-2 \
  --query 'length(Addresses[?InstanceId==`null`])' --output text | \
  xargs -I {} echo "  Unused Elastic IPs: {}"
EOF

chmod +x monthly-cost-review.sh
```

---

## 📊 SUCCESS METRICS

### Security KPIs
- [ ] Zero internet-exposed databases
- [ ] All access keys < 90 days old
- [ ] 100% of resources tagged
- [ ] Zero security group violations

### Cost KPIs
- [ ] 20% reduction in monthly spend
- [ ] 80% Reserved Instance utilization
- [ ] Zero unused resources
- [ ] 90% of instances right-sized

### Operational KPIs
- [ ] 99.95% availability
- [ ] < 5 minute recovery time
- [ ] 100% backup success rate
- [ ] Zero unplanned outages

---

## 🎯 VALIDATION CHECKLIST

### After Each Change
```bash
# Validation script
cat > validate-changes.sh << 'EOF'
#!/bin/bash
echo "Post-Change Validation"
echo "====================="

# Test connectivity
echo "1. Testing application connectivity..."
curl -I https://your-app-endpoint.com

# Check database connectivity
echo "2. Testing database connectivity..."
nc -zv prod-oracle-1.cnnxw3xykjwz.us-east-2.rds.amazonaws.com 1535

# Check logs for errors
echo "3. Checking CloudWatch logs..."
aws logs tail --profile pdi-ss-awsadmin /aws/ec2/prod-oss --since 5m

# Verify backups
echo "4. Verifying backup status..."
aws backup list-recovery-points-by-backup-vault \
  --profile pdi-ss-awsadmin \
  --backup-vault-name Default \
  --by-created-after $(date -d '1 day ago' +%Y-%m-%dT%H:%M:%S)

echo "Validation complete!"
EOF

chmod +x validate-changes.sh
```

---

## 📞 ESCALATION MATRIX

| Issue Type | Severity | Contact | Response Time |
|------------|----------|---------|---------------|
| Security Breach | CRITICAL | Security Team + AWS Support | Immediate |
| Production Down | CRITICAL | On-call Engineer + Management | 15 minutes |
| Performance Issue | HIGH | DevOps Team | 1 hour |
| Cost Overrun | MEDIUM | Finance + DevOps | 24 hours |
| Backup Failure | HIGH | DevOps Team | 2 hours |

---

## 📚 APPENDIX: USEFUL RESOURCES

### AWS Documentation
- [Security Best Practices](https://docs.aws.amazon.com/security/)
- [Cost Optimization](https://aws.amazon.com/aws-cost-management/aws-cost-optimization/)
- [Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)

### Tools
- **AWS Config**: Compliance monitoring
- **AWS Security Hub**: Security posture management
- **AWS Trusted Advisor**: Optimization recommendations
- **CloudWatch**: Monitoring and alerting
- **AWS Cost Explorer**: Cost analysis

### Emergency Contacts
- AWS Support: [Console](https://console.aws.amazon.com/support)
- AWS Security: security@amazon.com
- Account Team: (Configure based on your support level)

---

*This playbook should be reviewed and updated monthly to ensure all procedures remain current and effective.*

*Last Updated: 2025-08-08*  
*Next Review: 2025-09-08*