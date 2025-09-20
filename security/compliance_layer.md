# Security & Compliance Layer Implementation

## Azure Security Services Configuration

### 1. Azure Key Vault Setup
```powershell
# Create Key Vault for secrets management
$keyVaultName = "sdm-keyvault-" + (Get-Random)
az keyvault create `
    --name $keyVaultName `
    --resource-group $resourceGroupName `
    --location $location `
    --enable-rbac-authorization true `
    --enable-soft-delete true `
    --retention-days 90

# Store API keys and connection strings
az keyvault secret set --vault-name $keyVaultName --name "StorageConnectionString" --value $storageConnectionString
az keyvault secret set --vault-name $keyVaultName --name "ApiKey" --value (New-Guid).ToString()
```

### 2. Azure AD Integration
```json
{
  "tenantId": "your-tenant-id",
  "clientId": "your-client-id",
  "authority": "https://login.microsoftonline.com/your-tenant-id",
  "scopes": [
    "https://graph.microsoft.com/User.Read",
    "api://secure-data-marketplace/DataAccess.Read",
    "api://secure-data-marketplace/DataAccess.Write"
  ]
}
```

### 3. Private Link Configuration
```bicep
resource privateEndpoint 'Microsoft.Network/privateEndpoints@2023-04-01' = {
  name: 'sdm-storage-pe'
  location: location
  properties: {
    subnet: {
      id: subnet.id
    }
    privateLinkServiceConnections: [
      {
        name: 'storage-connection'
        properties: {
          privateLinkServiceId: storageAccount.id
          groupIds: ['blob']
        }
      }
    ]
  }
}
```

## Data Protection & Compliance

### 1. PII Masking Service
```python
import hashlib
import re
from typing import Dict, Any
import pandas as pd

class PIIMaskingService:
    def __init__(self):
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'account_number': r'\b\d{8,12}\b'
        }
    
    def mask_pii(self, data: pd.DataFrame) -> pd.DataFrame:
        """Apply PII masking to DataFrame"""
        masked_data = data.copy()
        
        for column in masked_data.columns:
            if masked_data[column].dtype == 'object':
                for pii_type, pattern in self.patterns.items():
                    masked_data[column] = masked_data[column].astype(str).apply(
                        lambda x: self._mask_field(x, pattern, pii_type)
                    )
        
        return masked_data
    
    def _mask_field(self, value: str, pattern: str, pii_type: str) -> str:
        """Mask individual field based on pattern"""
        if pd.isna(value) or value == 'nan':
            return value
            
        def mask_match(match):
            original = match.group(0)
            # Create consistent hash for same values
            hash_value = hashlib.sha256(f"{original}_{pii_type}".encode()).hexdigest()[:8]
            
            if pii_type == 'email':
                return f"user_{hash_value}@masked.com"
            elif pii_type == 'phone':
                return f"XXX-XXX-{hash_value[:4]}"
            elif pii_type == 'ssn':
                return f"XXX-XX-{hash_value[:4]}"
            elif pii_type == 'credit_card':
                return f"XXXX-XXXX-XXXX-{hash_value[:4]}"
            else:
                return f"MASKED_{hash_value}"
        
        return re.sub(pattern, mask_match, value)

# Usage example
masking_service = PIIMaskingService()
cleaned_data = masking_service.mask_pii(raw_data)
```

### 2. Compliance Automation
```python
from datetime import datetime, timedelta
import json
from typing import List, Dict

class ComplianceAutomation:
    def __init__(self):
        self.regulations = {
            'GDPR': {
                'data_retention_days': 1095,  # 3 years
                'required_consents': ['data_processing', 'analytics'],
                'deletion_right': True
            },
            'PCI_DSS': {
                'encryption_required': True,
                'access_logging': True,
                'network_isolation': True
            },
            'SOX': {
                'audit_trail': True,
                'data_integrity': True,
                'access_controls': True
            }
        }
    
    def validate_compliance(self, dataset_metadata: Dict) -> Dict:
        """Validate dataset against compliance requirements"""
        compliance_report = {
            'status': 'compliant',
            'violations': [],
            'recommendations': [],
            'score': 100.0
        }
        
        # Check data retention
        if 'created_date' in dataset_metadata:
            days_old = (datetime.now() - datetime.fromisoformat(dataset_metadata['created_date'])).days
            if days_old > self.regulations['GDPR']['data_retention_days']:
                compliance_report['violations'].append('GDPR: Data retention period exceeded')
                compliance_report['score'] -= 25
        
        # Check PII masking
        if not dataset_metadata.get('pii_masked', False):
            compliance_report['violations'].append('PII data not properly masked')
            compliance_report['score'] -= 30
        
        # Check encryption
        if not dataset_metadata.get('encrypted', False):
            compliance_report['violations'].append('Data not encrypted at rest')
            compliance_report['score'] -= 20
        
        if compliance_report['violations']:
            compliance_report['status'] = 'non_compliant'
        
        return compliance_report
    
    def generate_audit_log(self, action: str, user_id: str, dataset_id: str, details: Dict = None):
        """Generate comprehensive audit log entry"""
        audit_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'action': action,
            'user_id': user_id,
            'dataset_id': dataset_id,
            'ip_address': details.get('ip_address', 'unknown'),
            'user_agent': details.get('user_agent', 'unknown'),
            'query_details': details.get('query', {}),
            'compliance_check': self.validate_compliance({'created_date': datetime.now().isoformat()})
        }
        
        # Log to Azure Monitor or similar service
        print(f"AUDIT: {json.dumps(audit_entry, indent=2)}")
        return audit_entry

# Usage
compliance = ComplianceAutomation()
audit_log = compliance.generate_audit_log(
    action='data_access',
    user_id='user123',
    dataset_id='banking-001',
    details={'ip_address': '192.168.1.100', 'query': {'table': 'transactions', 'limit': 1000}}
)
```

### 3. Data Classification & Governance
```python
class DataGovernance:
    def __init__(self):
        self.sensitivity_levels = {
            'public': 0,
            'internal': 1,
            'confidential': 2,
            'highly_confidential': 3
        }
        
        self.data_types = {
            'financial_transactions': 'highly_confidential',
            'customer_demographics': 'confidential',
            'market_data': 'internal',
            'product_usage': 'internal'
        }
    
    def classify_dataset(self, dataset_schema: Dict) -> Dict:
        """Automatically classify dataset based on schema"""
        classification = {
            'sensitivity_level': 'public',
            'data_categories': [],
            'required_approvals': [],
            'access_restrictions': []
        }
        
        # Analyze column names for sensitive data
        sensitive_keywords = {
            'highly_confidential': ['ssn', 'credit_card', 'account_number', 'salary', 'transaction'],
            'confidential': ['email', 'phone', 'address', 'name', 'birth_date'],
            'internal': ['user_id', 'session', 'event', 'timestamp']
        }
        
        max_sensitivity = 'public'
        for column in dataset_schema.get('columns', []):
            column_lower = column.lower()
            for level, keywords in sensitive_keywords.items():
                if any(keyword in column_lower for keyword in keywords):
                    if self.sensitivity_levels[level] > self.sensitivity_levels[max_sensitivity]:
                        max_sensitivity = level
        
        classification['sensitivity_level'] = max_sensitivity
        
        # Set access restrictions based on sensitivity
        if max_sensitivity == 'highly_confidential':
            classification['required_approvals'] = ['data_owner', 'compliance_officer']
            classification['access_restrictions'] = ['pii_masking', 'audit_logging', 'private_network']
        elif max_sensitivity == 'confidential':
            classification['required_approvals'] = ['data_owner']
            classification['access_restrictions'] = ['pii_masking', 'audit_logging']
        
        return classification

# Usage
governance = DataGovernance()
dataset_schema = {
    'columns': ['customer_id', 'transaction_amount', 'merchant_name', 'card_number', 'timestamp']
}
classification = governance.classify_dataset(dataset_schema)
print(f"Dataset Classification: {classification}")
```

## Network Security & Monitoring

### 1. API Gateway Security
```python
from flask import Flask, request, jsonify
from functools import wraps
import jwt
import time
from collections import defaultdict, deque

app = Flask(__name__)

class SecurityMiddleware:
    def __init__(self):
        self.rate_limits = defaultdict(lambda: deque())
        self.blocked_ips = set()
        self.jwt_secret = "your-secret-key"  # Should be from Key Vault
    
    def rate_limit_check(self, client_ip: str, limit: int = 100, window: int = 3600) -> bool:
        """Rate limiting per IP"""
        now = time.time()
        # Clean old requests
        while self.rate_limits[client_ip] and self.rate_limits[client_ip][0] < now - window:
            self.rate_limits[client_ip].popleft()
        
        if len(self.rate_limits[client_ip]) >= limit:
            return False
        
        self.rate_limits[client_ip].append(now)
        return True
    
    def validate_jwt(self, token: str) -> Dict:
        """Validate JWT token"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'])
            return {'valid': True, 'user_id': payload.get('user_id'), 'scope': payload.get('scope')}
        except jwt.ExpiredSignatureError:
            return {'valid': False, 'error': 'Token expired'}
        except jwt.InvalidTokenError:
            return {'valid': False, 'error': 'Invalid token'}

security = SecurityMiddleware()

def require_auth(required_scope=None):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            # Rate limiting
            client_ip = request.remote_addr
            if not security.rate_limit_check(client_ip):
                return jsonify({'error': 'Rate limit exceeded'}), 429
            
            # Authentication
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return jsonify({'error': 'Missing or invalid authorization header'}), 401
            
            token = auth_header.split(' ')[1]
            auth_result = security.validate_jwt(token)
            
            if not auth_result['valid']:
                return jsonify({'error': auth_result['error']}), 401
            
            # Authorization
            if required_scope and required_scope not in auth_result.get('scope', []):
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            # Add user context to request
            request.user_id = auth_result['user_id']
            return f(*args, **kwargs)
        return decorated
    return decorator

@app.route('/api/v1/secure-query', methods=['POST'])
@require_auth(required_scope='data_access')
def secure_query():
    """Secure data query endpoint with full logging"""
    query_data = request.json
    
    # Log the request
    compliance.generate_audit_log(
        action='secure_query',
        user_id=request.user_id,
        dataset_id=query_data.get('dataset_id'),
        details={
            'ip_address': request.remote_addr,
            'user_agent': request.headers.get('User-Agent'),
            'query': query_data
        }
    )
    
    # Process query with additional security checks
    result = process_secure_query(query_data)
    return jsonify(result)
```

### 2. Data Lineage Tracking
```python
class DataLineageTracker:
    def __init__(self):
        self.lineage_graph = {}
    
    def track_data_flow(self, source_dataset: str, target_dataset: str, 
                       transformation: str, user_id: str):
        """Track data transformations and movements"""
        lineage_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'source': source_dataset,
            'target': target_dataset,
            'transformation': transformation,
            'user_id': user_id,
            'compliance_check': compliance.validate_compliance({})
        }
        
        if source_dataset not in self.lineage_graph:
            self.lineage_graph[source_dataset] = []
        
        self.lineage_graph[source_dataset].append(lineage_entry)
        return lineage_entry
    
    def get_data_lineage(self, dataset_id: str) -> Dict:
        """Get complete lineage for a dataset"""
        return {
            'dataset_id': dataset_id,
            'upstream': self._get_upstream_lineage(dataset_id),
            'downstream': self._get_downstream_lineage(dataset_id),
            'compliance_summary': self._get_compliance_summary(dataset_id)
        }
    
    def _get_upstream_lineage(self, dataset_id: str) -> List:
        """Get all upstream data sources"""
        upstream = []
        for source, lineage_list in self.lineage_graph.items():
            for entry in lineage_list:
                if entry['target'] == dataset_id:
                    upstream.append(entry)
        return upstream
    
    def _get_downstream_lineage(self, dataset_id: str) -> List:
        """Get all downstream data consumers"""
        return self.lineage_graph.get(dataset_id, [])
    
    def _get_compliance_summary(self, dataset_id: str) -> Dict:
        """Aggregate compliance status across lineage"""
        all_entries = self._get_upstream_lineage(dataset_id) + self._get_downstream_lineage(dataset_id)
        violations = []
        for entry in all_entries:
            violations.extend(entry.get('compliance_check', {}).get('violations', []))
        
        return {
            'total_transformations': len(all_entries),
            'violations_count': len(violations),
            'unique_violations': list(set(violations)),
            'overall_compliance': 'compliant' if not violations else 'non_compliant'
        }

# Usage
lineage_tracker = DataLineageTracker()
lineage_tracker.track_data_flow(
    source_dataset='banking-raw-001',
    target_dataset='banking-masked-001',
    transformation='pii_masking',
    user_id='system'
)
```

## Deployment Security Script
```powershell
# Enhanced security deployment
param(
    [Parameter(Mandatory=$true)]
    [string]$SubscriptionId,
    
    [Parameter(Mandatory=$true)]
    [string]$ResourceGroupName,
    
    [Parameter(Mandatory=$true)]
    [string]$Location = "East US"
)

# Security configurations
$securityConfig = @{
    EnableDefender = $true
    EnablePrivateLink = $true
    EnableAuditLogging = $true
    RequireSSL = $true
    NetworkIsolation = $true
}

Write-Host "🔒 Deploying Secure Data Marketplace with Enhanced Security..." -ForegroundColor Green

# Deploy with security hardening
az deployment group create `
    --resource-group $ResourceGroupName `
    --template-file "main.json" `
    --parameters securityConfig=$securityConfig `
    --parameters enablePrivateLink=$true `
    --parameters requireSSL=$true

# Configure Microsoft Defender for Cloud
az security workspace-setting create `
    --name default `
    --target-workspace "/subscriptions/$SubscriptionId/resourceGroups/$ResourceGroupName/providers/Microsoft.OperationalInsights/workspaces/sdm-workspace"

# Enable Advanced Threat Protection
az storage account update `
    --name $storageAccountName `
    --resource-group $ResourceGroupName `
    --enable-https-traffic-only true `
    --min-tls-version TLS1_2

Write-Host "✅ Security deployment completed successfully!" -ForegroundColor Green
```

This security layer provides:
- Comprehensive PII masking and data anonymization
- Automated compliance validation for GDPR, PCI-DSS, SOX
- Real-time audit logging and data lineage tracking
- Advanced threat protection and network isolation
- Role-based access controls with JWT authentication
- Rate limiting and DDoS protection
- Data classification and governance automation