"""
Data Marketplace API Service
============================

This module provides the core API services for the Secure Data Marketplace,
including data catalog, subscription management, and secure access controls.
"""

from flask import Flask, request, jsonify, g
from flask_cors import CORS
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
from azure.keyvault.secrets import SecretClient
import azure.functions as func
import logging
import json
import os
from datetime import datetime, timedelta
import hashlib
import jwt
from functools import wraps

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Azure credentials and clients
credential = DefaultAzureCredential()

# Configuration
class Config:
    STORAGE_ACCOUNT_URL = os.getenv('STORAGE_ACCOUNT_URL')
    KEY_VAULT_URL = os.getenv('KEY_VAULT_URL')
    API_VERSION = "v1"
    JWT_SECRET = os.getenv('JWT_SECRET', 'demo-secret-key')
    
config = Config()

# Initialize Azure clients
try:
    blob_service_client = BlobServiceClient(account_url=config.STORAGE_ACCOUNT_URL, credential=credential)
    key_vault_client = SecretClient(vault_url=config.KEY_VAULT_URL, credential=credential)
except Exception as e:
    logging.error(f"Failed to initialize Azure clients: {e}")

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, config.JWT_SECRET, algorithms=['HS256'])
            g.current_user = data
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Token is invalid'}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function

# ============================================================================
# DATA CATALOG ENDPOINTS
# ============================================================================

@app.route(f'/api/{config.API_VERSION}/catalog', methods=['GET'])
@token_required
def get_data_catalog():
    """Retrieve available datasets in the marketplace"""
    try:
        # Mock data catalog - in production, this would query Azure Purview
        catalog = {
            "datasets": [
                {
                    "id": "banking-transactions-001",
                    "name": "Banking Transaction Patterns",
                    "description": "Anonymized transaction data for fraud detection and risk analysis",
                    "provider": "MegaBank Corp",
                    "category": "Banking",
                    "format": "Parquet",
                    "size_gb": 125.5,
                    "update_frequency": "Daily",
                    "price_per_query": 0.50,
                    "subscription_price": 1500.00,
                    "compliance_labels": ["PII-Masked", "GDPR-Compliant", "PCI-DSS"],
                    "sample_schema": {
                        "transaction_id": "string",
                        "amount": "decimal",
                        "merchant_category": "string",
                        "risk_score": "float",
                        "timestamp": "datetime"
                    },
                    "available_since": "2024-01-15",
                    "last_updated": "2025-09-18"
                },
                {
                    "id": "insurance-claims-002",
                    "name": "Insurance Claims Analytics",
                    "description": "Historical claims data for predictive modeling and fraud detection",
                    "provider": "SafeGuard Insurance",
                    "category": "Insurance",
                    "format": "Delta",
                    "size_gb": 89.2,
                    "update_frequency": "Weekly",
                    "price_per_query": 0.75,
                    "subscription_price": 2000.00,
                    "compliance_labels": ["PII-Masked", "HIPAA-Compliant"],
                    "sample_schema": {
                        "claim_id": "string",
                        "claim_amount": "decimal",
                        "claim_type": "string",
                        "risk_factors": "array",
                        "processing_time": "integer"
                    },
                    "available_since": "2024-03-20",
                    "last_updated": "2025-09-15"
                },
                {
                    "id": "fintech-metrics-003",
                    "name": "FinTech Performance Metrics",
                    "description": "Market performance and user behavior analytics from leading FinTech platforms",
                    "provider": "InnovateFinTech",
                    "category": "FinTech",
                    "format": "JSON",
                    "size_gb": 45.8,
                    "update_frequency": "Real-time",
                    "price_per_query": 1.25,
                    "subscription_price": 3500.00,
                    "compliance_labels": ["Anonymized", "GDPR-Compliant"],
                    "sample_schema": {
                        "user_segment": "string",
                        "transaction_volume": "integer",
                        "platform_metrics": "object",
                        "timestamp": "datetime"
                    },
                    "available_since": "2024-06-10",
                    "last_updated": "2025-09-18"
                }
            ],
            "total_datasets": 3,
            "categories": ["Banking", "Insurance", "FinTech", "Regulatory"],
            "total_providers": 15,
            "metadata": {
                "last_refresh": datetime.now().isoformat(),
                "api_version": config.API_VERSION
            }
        }
        
        return jsonify(catalog), 200
        
    except Exception as e:
        logger.error(f"Error retrieving catalog: {e}")
        return jsonify({'error': 'Failed to retrieve data catalog'}), 500

@app.route(f'/api/{config.API_VERSION}/catalog/<dataset_id>', methods=['GET'])
@token_required
def get_dataset_details(dataset_id):
    """Get detailed information about a specific dataset"""
    try:
        # Mock dataset details
        if dataset_id == "banking-transactions-001":
            details = {
                "id": dataset_id,
                "name": "Banking Transaction Patterns",
                "detailed_description": "Comprehensive anonymized transaction dataset from 50+ financial institutions",
                "provider": {
                    "name": "MegaBank Corp",
                    "contact": "data-partnerships@megabank.com",
                    "certification": "ISO 27001, PCI-DSS Level 1"
                },
                "data_lineage": {
                    "source_systems": ["Core Banking", "Payment Processing", "Mobile Banking"],
                    "processing_pipeline": "Real-time anonymization -> PII masking -> Aggregation",
                    "last_processed": "2025-09-18T08:30:00Z"
                },
                "access_methods": ["REST API", "SFTP", "Azure Data Share"],
                "sample_data_url": f"/api/{config.API_VERSION}/datasets/{dataset_id}/sample",
                "documentation_url": f"/api/{config.API_VERSION}/datasets/{dataset_id}/docs",
                "usage_examples": [
                    "Fraud detection model training",
                    "Customer spending pattern analysis",
                    "Risk assessment algorithm development"
                ],
                "pricing": {
                    "pay_per_query": {
                        "price": 0.50,
                        "currency": "USD",
                        "unit": "per 1000 records"
                    },
                    "subscription": {
                        "monthly": 1500.00,
                        "annual": 15000.00,
                        "includes": "Unlimited queries, API access, dedicated support"
                    }
                },
                "sla": {
                    "availability": "99.9%",
                    "response_time": "<200ms",
                    "support": "24/7 business days"
                }
            }
        else:
            return jsonify({'error': 'Dataset not found'}), 404
            
        return jsonify(details), 200
        
    except Exception as e:
        logger.error(f"Error retrieving dataset details: {e}")
        return jsonify({'error': 'Failed to retrieve dataset details'}), 500

# ============================================================================
# SUBSCRIPTION MANAGEMENT
# ============================================================================

@app.route(f'/api/{config.API_VERSION}/subscriptions', methods=['GET'])
@token_required
def get_user_subscriptions():
    """Get user's active subscriptions"""
    try:
        user_id = g.current_user.get('user_id')
        
        # Mock subscription data
        subscriptions = {
            "active_subscriptions": [
                {
                    "subscription_id": "sub-001",
                    "dataset_id": "banking-transactions-001",
                    "dataset_name": "Banking Transaction Patterns",
                    "plan": "monthly",
                    "status": "active",
                    "start_date": "2025-08-18",
                    "next_billing": "2025-10-18",
                    "usage_this_month": {
                        "queries": 1250,
                        "data_downloaded_gb": 15.8,
                        "cost_usd": 1500.00
                    },
                    "quota": {
                        "queries_remaining": "unlimited",
                        "bandwidth_remaining_gb": "unlimited"
                    }
                }
            ],
            "trial_subscriptions": [
                {
                    "dataset_id": "fintech-metrics-003",
                    "dataset_name": "FinTech Performance Metrics",
                    "trial_expires": "2025-09-25",
                    "queries_remaining": 48,
                    "queries_used": 2
                }
            ],
            "billing_summary": {
                "current_month_total": 1500.00,
                "currency": "USD",
                "next_payment_date": "2025-10-18"
            }
        }
        
        return jsonify(subscriptions), 200
        
    except Exception as e:
        logger.error(f"Error retrieving subscriptions: {e}")
        return jsonify({'error': 'Failed to retrieve subscriptions'}), 500

@app.route(f'/api/{config.API_VERSION}/subscriptions', methods=['POST'])
@token_required
def create_subscription():
    """Create a new data subscription"""
    try:
        data = request.get_json()
        dataset_id = data.get('dataset_id')
        plan = data.get('plan')  # 'trial', 'monthly', 'annual'
        
        if not dataset_id or not plan:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Mock subscription creation
        subscription = {
            "subscription_id": f"sub-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "dataset_id": dataset_id,
            "plan": plan,
            "status": "pending_approval" if plan != "trial" else "active",
            "created_date": datetime.now().isoformat(),
            "activation_date": datetime.now().isoformat() if plan == "trial" else None,
            "message": "Trial activated immediately" if plan == "trial" else "Subscription pending approval"
        }
        
        return jsonify(subscription), 201
        
    except Exception as e:
        logger.error(f"Error creating subscription: {e}")
        return jsonify({'error': 'Failed to create subscription'}), 500

# ============================================================================
# SECURE DATA ACCESS
# ============================================================================

@app.route(f'/api/{config.API_VERSION}/data/<dataset_id>/query', methods=['POST'])
@token_required
def query_dataset(dataset_id):
    """Execute a secure query against a dataset"""
    try:
        user_id = g.current_user.get('user_id')
        query_data = request.get_json()
        
        # Validate subscription access
        # In production, this would check actual subscription status
        
        query = query_data.get('query')
        parameters = query_data.get('parameters', {})
        output_format = query_data.get('format', 'json')
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Mock query execution
        query_result = {
            "query_id": f"q-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "dataset_id": dataset_id,
            "status": "completed",
            "execution_time_ms": 245,
            "rows_returned": 1500,
            "data_size_mb": 12.8,
            "cost_usd": 0.75,
            "result_url": f"/api/{config.API_VERSION}/results/q-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "expires_at": (datetime.now() + timedelta(hours=24)).isoformat(),
            "sample_data": [
                {
                    "transaction_id": "tx_001",
                    "amount": 125.50,
                    "merchant_category": "grocery",
                    "risk_score": 0.15,
                    "timestamp": "2025-09-18T10:30:00Z"
                },
                {
                    "transaction_id": "tx_002", 
                    "amount": 89.99,
                    "merchant_category": "online",
                    "risk_score": 0.23,
                    "timestamp": "2025-09-18T11:15:00Z"
                }
            ]
        }
        
        return jsonify(query_result), 200
        
    except Exception as e:
        logger.error(f"Error executing query: {e}")
        return jsonify({'error': 'Failed to execute query'}), 500

# ============================================================================
# SANDBOX ENVIRONMENT
# ============================================================================

@app.route(f'/api/{config.API_VERSION}/sandbox/create', methods=['POST'])
@token_required
def create_sandbox():
    """Create a secure sandbox environment for ML experimentation"""
    try:
        user_id = g.current_user.get('user_id')
        sandbox_data = request.get_json()
        
        sandbox_name = sandbox_data.get('name')
        datasets = sandbox_data.get('datasets', [])
        compute_tier = sandbox_data.get('compute_tier', 'standard')
        
        # Mock sandbox creation
        sandbox = {
            "sandbox_id": f"sb-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "name": sandbox_name,
            "status": "creating",
            "owner": user_id,
            "created_at": datetime.now().isoformat(),
            "environment": {
                "compute_tier": compute_tier,
                "jupyter_url": f"https://sandbox-{user_id}.notebooks.azure.com",
                "storage_quota_gb": 100,
                "compute_hours_included": 50
            },
            "datasets_mounted": datasets,
            "security": {
                "network_isolation": True,
                "data_exfiltration_protection": True,
                "session_timeout_hours": 8
            },
            "estimated_ready_time": "5-10 minutes"
        }
        
        return jsonify(sandbox), 201
        
    except Exception as e:
        logger.error(f"Error creating sandbox: {e}")
        return jsonify({'error': 'Failed to create sandbox'}), 500

# ============================================================================
# COMPLIANCE AND MONITORING
# ============================================================================

@app.route(f'/api/{config.API_VERSION}/compliance/audit', methods=['GET'])
@token_required
def get_audit_logs():
    """Retrieve audit logs for compliance reporting"""
    try:
        user_id = g.current_user.get('user_id')
        
        # Mock audit logs
        audit_logs = {
            "user_id": user_id,
            "period": "last_30_days",
            "total_activities": 45,
            "activities": [
                {
                    "timestamp": "2025-09-18T10:30:00Z",
                    "activity": "data_query",
                    "dataset_id": "banking-transactions-001",
                    "query_id": "q-20250918103000",
                    "rows_accessed": 1500,
                    "compliance_status": "approved",
                    "data_classification": "PII-masked"
                },
                {
                    "timestamp": "2025-09-17T14:15:00Z",
                    "activity": "subscription_created",
                    "dataset_id": "fintech-metrics-003",
                    "subscription_type": "trial",
                    "compliance_status": "approved"
                }
            ],
            "compliance_summary": {
                "gdpr_requests": 0,
                "data_retention_compliant": True,
                "access_reviews_current": True,
                "policy_violations": 0
            }
        }
        
        return jsonify(audit_logs), 200
        
    except Exception as e:
        logger.error(f"Error retrieving audit logs: {e}")
        return jsonify({'error': 'Failed to retrieve audit logs'}), 500

# ============================================================================
# HEALTH CHECK AND STATUS
# ============================================================================

@app.route(f'/api/{config.API_VERSION}/health', methods=['GET'])
def health_check():
    """API health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": config.API_VERSION,
        "services": {
            "api": "operational",
            "storage": "operational",
            "authentication": "operational",
            "billing": "operational"
        }
    }), 200

@app.route(f'/api/{config.API_VERSION}/status', methods=['GET'])
@token_required
def get_system_status():
    """Get detailed system status"""
    return jsonify({
        "marketplace_status": "operational",
        "active_users": 1247,
        "total_datasets": 156,
        "queries_today": 8934,
        "uptime_percentage": 99.95,
        "last_incident": "2025-08-15T09:00:00Z",
        "maintenance_window": {
            "next_scheduled": "2025-10-15T02:00:00Z",
            "duration_hours": 2,
            "description": "Routine security updates"
        }
    }), 200

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)