# 🚀 **Quick Start Guide - Secure Data Marketplace**

This guide will help you get the Secure Data Marketplace platform running in less than 15 minutes.

## ⚡ **Prerequisites**

### **Required Software**
- **Python 3.9+** with pip
- **Node.js 16+** with npm
- **Docker Desktop** (for containerized deployment)
- **Azure CLI** (for cloud deployment)
- **Git** (for cloning repository)

### **Azure Account Setup**
```bash
# 1. Login to Azure
az login

# 2. Set default subscription
az account set --subscription "your-subscription-id"

# 3. Register required providers
az provider register --namespace Microsoft.Storage
az provider register --namespace Microsoft.KeyVault
az provider register --namespace Microsoft.DataFactory
az provider register --namespace Microsoft.Synapse
```

## 🏃‍♂️ **5-Minute Local Setup**

### **Option A: Docker Compose (Recommended)**
```bash
# 1. Clone repository
git clone https://github.com/your-org/secure-data-marketplace.git
cd secure-data-marketplace

# 2. Copy environment template
cp .env.template .env

# 3. Update basic settings in .env
DATABASE_URL=postgresql://postgres:password123@localhost:5432/marketplace
REDIS_URL=redis://localhost:6379
JWT_SECRET=your-super-secret-jwt-key-here
OPENAI_API_KEY=your-openai-api-key

# 4. Start all services
docker-compose up -d

# 5. Initialize database
docker-compose exec api python scripts/init_database.py

# 6. Verify setup
curl http://localhost:5000/api/v1/health
curl http://localhost:8000/health
open http://localhost:3000
```

### **Option B: Manual Setup**
```bash
# 1. Clone and setup Python environment
git clone https://github.com/your-org/secure-data-marketplace.git
cd secure-data-marketplace
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install Python dependencies
pip install -r requirements.txt
pip install -r ai-agent/requirements.txt

# 3. Setup database (PostgreSQL)
createdb marketplace
python scripts/init_database.py

# 4. Start Redis server
redis-server

# 5. Start API server
python services/api_service.py &

# 6. Start AI Agent
cd ai-agent && python agent_service.py &

# 7. Start Frontend
cd frontend && npm install && npm start
```

## 🌥️ **Azure Cloud Deployment**

### **One-Click Deployment**
```bash
# 1. Clone repository
git clone https://github.com/your-org/secure-data-marketplace.git
cd secure-data-marketplace

# 2. Run deployment script
./deploy/deploy-marketplace.ps1 -ResourceGroup "rg-marketplace-demo" -Location "eastus"

# 3. Wait for completion (~10-15 minutes)
# Script will output all service URLs when complete
```

### **Manual Azure Setup**
```bash
# 1. Create resource group
az group create --name "rg-marketplace-demo" --location "eastus"

# 2. Deploy ARM template
az deployment group create \
  --resource-group "rg-marketplace-demo" \
  --template-file "infrastructure/main.json" \
  --parameters @infrastructure/parameters.json

# 3. Configure services
./scripts/configure-azure-services.sh

# 4. Deploy applications
./scripts/deploy-applications.sh
```

## 🧪 **Testing Your Setup**

### **1. Health Checks**
```bash
# API Service
curl http://localhost:5000/api/v1/health

# AI Agent Service  
curl http://localhost:8000/health

# Frontend
open http://localhost:3000
```

### **2. Basic API Tests**
```bash
# Get authentication token
TOKEN=$(curl -X POST http://localhost:5000/api/v1/auth/token \
  -d '{"username": "demo", "password": "demo123"}' \
  -H "Content-Type: application/json" | jq -r .token)

# List datasets
curl -H "Authorization: Bearer $TOKEN" \
     http://localhost:5000/api/v1/catalog

# Test AI recommendations
curl -X POST http://localhost:8000/api/v1/agent/recommend \
  -d '{"query": "fraud detection for banking"}' \
  -H "Content-Type: application/json"
```

### **3. Demo Scenarios**
```bash
# Run banking integration demo
python demos/demo_scenarios.py --scenario banking_integration

# Run insurance onboarding demo
python demos/demo_scenarios.py --scenario insurance_onboarding

# Run startup ML lab demo
python demos/demo_scenarios.py --scenario startup_ml_lab
```

## 📱 **Demo Portal Walkthrough**

### **Access the Portal**
- **Local**: http://localhost:3000
- **Azure**: https://your-marketplace-app.azurewebsites.net

### **Demo User Accounts**
```
Bank User:
  Username: bank_demo
  Password: Bank123!
  Role: Data Provider

FinTech User:
  Username: fintech_demo  
  Password: FinTech123!
  Role: Data Consumer

Admin User:
  Username: admin_demo
  Password: Admin123!
  Role: Platform Administrator
```

### **Key Features to Test**

#### **1. Data Discovery**
1. Login as FinTech user
2. Navigate to "Data Catalog"
3. Search for "fraud detection"
4. Try the AI Query Agent: "I need transaction data for building ML models"

#### **2. Data Subscription**
1. Select a dataset from catalog
2. Click "Subscribe" 
3. Choose subscription tier
4. Complete payment simulation

#### **3. Secure Sandbox**
1. Go to "Sandbox Environments"
2. Create new Jupyter environment
3. Select datasets to include
4. Launch secure environment

#### **4. Query Interface**
1. Navigate to "Query Builder"
2. Select subscribed dataset
3. Write SQL query or use visual builder
4. Execute with privacy controls

## 🔧 **Customization**

### **Adding New Datasets**
```python
# scripts/add_dataset.py
from services.data_catalog import DataCatalogService

catalog = DataCatalogService()
catalog.add_dataset({
    "name": "Custom Banking Dataset",
    "description": "Your custom dataset description",
    "category": "banking",
    "provider": "Your Organization",
    "schema": {...},
    "compliance_tags": ["GDPR", "PCI-DSS"],
    "pricing": {"per_query": 0.10, "monthly": 500.00}
})
```

### **Configuring AI Agent**
```python
# ai-agent/config.py
DATASET_KNOWLEDGE_BASE = {
    "your_custom_dataset": {
        "name": "Your Custom Dataset",
        "description": "Description for AI matching",
        "keywords": ["custom", "industry", "specific"],
        "use_cases": ["your", "specific", "use", "cases"],
        "industry": "your_industry",
        "geography": "your_region"
    }
}
```

### **Custom Security Policies**
```python
# security/custom_policies.py
class CustomDataPolicy:
    def __init__(self):
        self.rules = {
            "pii_masking": True,
            "query_limits": {"daily": 1000, "concurrent": 5},
            "allowed_operations": ["SELECT", "COUNT", "AVG"],
            "restricted_columns": ["ssn", "credit_card", "personal_id"]
        }
```

## 🛟 **Common Issues & Solutions**

### **Port Conflicts**
```bash
# Check what's using ports
netstat -tulpn | grep :5000
netstat -tulpn | grep :8000
netstat -tulpn | grep :3000

# Kill processes if needed
sudo fuser -k 5000/tcp
sudo fuser -k 8000/tcp
sudo fuser -k 3000/tcp
```

### **Database Connection Issues**
```bash
# Reset database
docker-compose down -v
docker-compose up -d postgres
sleep 10
docker-compose exec api python scripts/init_database.py
```

### **AI Agent Model Issues**
```bash
# Download required models
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

### **Memory Issues**
```bash
# Increase Docker memory limits
# Docker Desktop -> Settings -> Resources -> Memory: 8GB+

# For local Python processes
export PYTHONHASHSEED=0
ulimit -v 8000000  # 8GB virtual memory limit
```

## 📞 **Getting Help**

### **Logs & Debugging**
```bash
# View all service logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f api
docker-compose logs -f ai-agent
docker-compose logs -f frontend

# Enable debug mode
export FLASK_DEBUG=1
export LOG_LEVEL=DEBUG
```

### **Support Channels**
- **Documentation**: [docs.securemarketplace.com](https://docs.securemarketplace.com)
- **GitHub Issues**: [Repository Issues](https://github.com/your-org/secure-data-marketplace/issues)
- **Community Discord**: [discord.gg/secure-marketplace](https://discord.gg/secure-marketplace)
- **Email Support**: support@securemarketplace.com

### **Performance Monitoring**
```bash
# System resource usage
docker stats

# Application metrics
curl http://localhost:5000/api/v1/metrics
curl http://localhost:8000/metrics

# Database performance
docker-compose exec postgres psql -U postgres -d marketplace -c "
SELECT query, calls, mean_time, total_time 
FROM pg_stat_statements 
ORDER BY total_time DESC LIMIT 10;"
```

## 🎯 **Next Steps**

### **Development**
1. **Explore APIs**: Use Postman collection in `docs/postman/`
2. **Custom Features**: Check `docs/development-guide.md`
3. **Testing**: Run test suites with `pytest tests/`

### **Production Deployment**
1. **Security Hardening**: Follow `docs/security-checklist.md`
2. **Performance Tuning**: Review `docs/performance-guide.md`
3. **Monitoring Setup**: Configure `docs/monitoring-setup.md`

### **Business Integration**
1. **Partner Onboarding**: Use templates in `docs/partner-integration/`
2. **Compliance Setup**: Review `docs/compliance-framework.md`
3. **Revenue Models**: Configure `docs/pricing-strategies.md`

---

**🎉 Congratulations! Your Secure Data Marketplace is now running.**

**Want to see it in action? Try the AI Query Agent with: "I need transaction data to build a fraud detection model for Southeast Asian banks"**

---

*For detailed documentation, architecture details, and advanced configuration, see the main [README.md](README.md)*