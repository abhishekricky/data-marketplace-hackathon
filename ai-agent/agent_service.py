"""
AI Query Agent Service
Intelligent data source recommendation system for the Secure Data Marketplace
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import openai
import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import re
from dataclasses import dataclass, asdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'your-openai-api-key')
AZURE_OPENAI_ENDPOINT = os.getenv('AZURE_OPENAI_ENDPOINT', 'https://your-openai.openai.azure.com/')
AZURE_OPENAI_API_VERSION = os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-15-preview')

# Initialize OpenAI client
if AZURE_OPENAI_ENDPOINT:
    openai.api_type = "azure"
    openai.api_base = AZURE_OPENAI_ENDPOINT
    openai.api_version = AZURE_OPENAI_API_VERSION
    openai.api_key = OPENAI_API_KEY
else:
    openai.api_key = OPENAI_API_KEY

@dataclass
class DatasetMetadata:
    """Dataset metadata structure"""
    dataset_id: str
    name: str
    description: str
    provider: str
    industry: str
    data_types: List[str]
    use_cases: List[str]
    geographic_coverage: List[str]
    update_frequency: str
    size_gb: float
    price_per_query: float
    compliance_tags: List[str]
    quality_score: float
    popularity_score: float
    features: List[str]
    schema: Dict[str, str]
    sample_data: Dict[str, Any]

@dataclass
class RecommendationResult:
    """Recommendation result structure"""
    dataset_id: str
    name: str
    compatibility_score: float
    reasoning: str
    use_case_match: List[str]
    missing_features: List[str]
    alternative_suggestions: List[str]
    estimated_cost: float
    implementation_complexity: str

class DatasetKnowledgeBase:
    """Knowledge base of available datasets with enhanced metadata"""
    
    def __init__(self):
        self.datasets = self._initialize_datasets()
        self.use_case_mappings = self._initialize_use_case_mappings()
        self.industry_keywords = self._initialize_industry_keywords()
        self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self._build_search_index()
    
    def _initialize_datasets(self) -> List[DatasetMetadata]:
        """Initialize comprehensive dataset catalog"""
        return [
            DatasetMetadata(
                dataset_id="banking-transactions-001",
                name="Banking Transaction Patterns",
                description="Comprehensive anonymized transaction data from 50+ financial institutions across Asia-Pacific. Includes fraud labels, merchant categories, and behavioral patterns.",
                provider="FirstNational Bank Consortium",
                industry="banking",
                data_types=["transactions", "fraud_detection", "behavioral_analytics"],
                use_cases=["fraud_detection", "credit_scoring", "risk_assessment", "customer_segmentation", "anti_money_laundering"],
                geographic_coverage=["Singapore", "Malaysia", "Thailand", "Philippines", "Indonesia"],
                update_frequency="daily",
                size_gb=125.5,
                price_per_query=0.50,
                compliance_tags=["PII-Masked", "GDPR-Compliant", "PCI-DSS", "MAS-Approved"],
                quality_score=94.7,
                popularity_score=89.2,
                features=[
                    "transaction_id", "account_id", "amount", "merchant_category", "location",
                    "timestamp", "payment_method", "channel", "fraud_label", "risk_score",
                    "customer_age_group", "account_balance_tier", "transaction_velocity"
                ],
                schema={
                    "transaction_id": "string",
                    "amount": "decimal",
                    "merchant_category": "categorical",
                    "fraud_label": "boolean",
                    "risk_score": "float",
                    "timestamp": "datetime"
                },
                sample_data={
                    "avg_transaction_amount": 87.50,
                    "fraud_rate": 0.034,
                    "total_transactions": 15000000
                }
            ),
            DatasetMetadata(
                dataset_id="insurance-claims-002",
                name="Insurance Claims Analytics",
                description="Historical claims data across multiple insurance types including auto, health, property, and life insurance. Includes claim outcomes, processing times, and fraud indicators.",
                provider="AsiaPac Insurance Alliance",
                industry="insurance",
                data_types=["claims", "risk_assessment", "fraud_detection", "underwriting"],
                use_cases=["claim_processing", "fraud_detection", "risk_modeling", "premium_pricing", "underwriting_automation"],
                geographic_coverage=["Hong Kong", "Taiwan", "South Korea", "Japan", "Singapore"],
                update_frequency="weekly",
                size_gb=89.2,
                price_per_query=0.75,
                compliance_tags=["PII-Masked", "HIPAA-Compliant", "GDPR-Compliant", "Local-Privacy-Laws"],
                quality_score=91.3,
                popularity_score=76.8,
                features=[
                    "claim_id", "policy_type", "claim_amount", "claim_type", "processing_days",
                    "approval_status", "fraud_score", "policyholder_age", "region",
                    "previous_claims", "policy_duration", "settlement_amount"
                ],
                schema={
                    "claim_id": "string",
                    "claim_amount": "decimal",
                    "policy_type": "categorical",
                    "fraud_score": "float",
                    "processing_days": "integer"
                },
                sample_data={
                    "avg_claim_amount": 12500.00,
                    "approval_rate": 0.847,
                    "avg_processing_days": 14.5
                }
            ),
            DatasetMetadata(
                dataset_id="fintech-performance-003",
                name="FinTech Performance Metrics",
                description="Real-time performance and user behavior analytics from leading FinTech platforms including digital payments, lending, and investment apps.",
                provider="FinTech Analytics Consortium",
                industry="fintech",
                data_types=["user_behavior", "performance_metrics", "engagement_analytics", "conversion_data"],
                use_cases=["user_retention", "product_optimization", "market_analysis", "competitive_intelligence", "growth_modeling"],
                geographic_coverage=["Singapore", "Indonesia", "Thailand", "Vietnam", "Malaysia"],
                update_frequency="real_time",
                size_gb=45.8,
                price_per_query=1.25,
                compliance_tags=["Anonymized", "GDPR-Compliant", "User-Consent-Based"],
                quality_score=96.1,
                popularity_score=82.4,
                features=[
                    "user_id", "session_duration", "feature_usage", "conversion_events",
                    "transaction_volume", "app_version", "device_type", "churn_probability",
                    "ltv_estimate", "engagement_score", "feature_adoption_rate"
                ],
                schema={
                    "user_id": "string",
                    "session_duration": "integer",
                    "conversion_events": "array",
                    "churn_probability": "float",
                    "ltv_estimate": "decimal"
                },
                sample_data={
                    "avg_session_duration": 4.2,
                    "conversion_rate": 0.167,
                    "monthly_active_users": 2500000
                }
            ),
            DatasetMetadata(
                dataset_id="credit-bureau-004",
                name="Alternative Credit Scoring Data",
                description="Non-traditional credit indicators including utility payments, mobile money usage, and social commerce patterns for underbanked populations.",
                provider="Regional Credit Bureau Network",
                industry="credit_assessment",
                data_types=["credit_history", "alternative_data", "payment_behavior", "social_indicators"],
                use_cases=["credit_scoring", "financial_inclusion", "risk_assessment", "loan_approval", "microfinance"],
                geographic_coverage=["Philippines", "Indonesia", "Vietnam", "Cambodia", "Myanmar"],
                update_frequency="monthly",
                size_gb=67.3,
                price_per_query=0.85,
                compliance_tags=["PII-Masked", "GDPR-Compliant", "Local-Regulations", "Consent-Based"],
                quality_score=88.9,
                popularity_score=71.2,
                features=[
                    "applicant_id", "utility_payment_history", "mobile_money_usage", "social_commerce_activity",
                    "employment_type", "income_stability", "education_level", "geographic_mobility",
                    "digital_footprint", "peer_network_quality", "alternative_credit_score"
                ],
                schema={
                    "applicant_id": "string",
                    "utility_payment_history": "array",
                    "income_stability": "float",
                    "alternative_credit_score": "integer"
                },
                sample_data={
                    "avg_alternative_score": 652,
                    "approval_rate": 0.743,
                    "default_rate": 0.089
                }
            ),
            DatasetMetadata(
                dataset_id="market-sentiment-005",
                name="Financial Market Sentiment Analysis",
                description="Real-time sentiment analysis from financial news, social media, and analyst reports across Asian markets with impact correlation to market movements.",
                provider="Financial Intelligence Network",
                industry="investment",
                data_types=["sentiment_analysis", "market_data", "news_analytics", "social_media"],
                use_cases=["algorithmic_trading", "risk_management", "market_prediction", "investment_research", "portfolio_optimization"],
                geographic_coverage=["Hong Kong", "Singapore", "Tokyo", "Seoul", "Shanghai"],
                update_frequency="real_time",
                size_gb=156.7,
                price_per_query=2.00,
                compliance_tags=["Public-Data", "GDPR-Compliant", "Market-Regulation-Compliant"],
                quality_score=92.6,
                popularity_score=85.9,
                features=[
                    "timestamp", "source_type", "sentiment_score", "entity_mentions", "market_impact",
                    "confidence_level", "language", "topic_category", "influence_score",
                    "correlation_metrics", "volatility_indicator", "market_sector"
                ],
                schema={
                    "timestamp": "datetime",
                    "sentiment_score": "float",
                    "market_impact": "float",
                    "confidence_level": "float"
                },
                sample_data={
                    "avg_sentiment_score": 0.23,
                    "market_correlation": 0.67,
                    "daily_updates": 50000
                }
            ),
            DatasetMetadata(
                dataset_id="sme-banking-006",
                name="SME Banking Behavior Patterns",
                description="Small and medium enterprise banking patterns including cash flow, business cycles, and financial health indicators across various industries.",
                provider="SME Banking Consortium",
                industry="commercial_banking",
                data_types=["business_banking", "cash_flow", "industry_analytics", "risk_indicators"],
                use_cases=["business_lending", "cash_flow_prediction", "industry_analysis", "risk_assessment", "product_development"],
                geographic_coverage=["Singapore", "Malaysia", "Thailand", "Indonesia", "Philippines"],
                update_frequency="weekly",
                size_gb=98.4,
                price_per_query=0.95,
                compliance_tags=["Business-Data", "PII-Masked", "GDPR-Compliant", "Commercial-Privacy"],
                quality_score=90.8,
                popularity_score=78.3,
                features=[
                    "business_id", "industry_sector", "monthly_revenue", "cash_flow_patterns",
                    "seasonal_variations", "employee_count", "business_age", "loan_history",
                    "payment_behavior", "supplier_relationships", "financial_health_score"
                ],
                schema={
                    "business_id": "string",
                    "monthly_revenue": "decimal",
                    "cash_flow_patterns": "array",
                    "financial_health_score": "float"
                },
                sample_data={
                    "avg_monthly_revenue": 125000,
                    "default_rate": 0.034,
                    "growth_rate": 0.156
                }
            )
        ]
    
    def _initialize_use_case_mappings(self) -> Dict[str, List[str]]:
        """Map use cases to relevant keywords and concepts"""
        return {
            "fraud_detection": [
                "fraud", "anomaly", "suspicious", "unusual", "detection", "prevention",
                "security", "risk", "transaction", "pattern", "behavior", "outlier"
            ],
            "credit_scoring": [
                "credit", "score", "rating", "risk", "lending", "loan", "approval",
                "default", "payment", "history", "behavior", "assessment", "underwriting"
            ],
            "risk_assessment": [
                "risk", "assessment", "evaluation", "modeling", "prediction", "analysis",
                "probability", "exposure", "management", "mitigation", "monitoring"
            ],
            "customer_segmentation": [
                "customer", "segment", "group", "cluster", "behavior", "demographic",
                "profile", "targeting", "personalization", "analytics", "classification"
            ],
            "market_analysis": [
                "market", "trend", "analysis", "sentiment", "intelligence", "research",
                "competitive", "industry", "sector", "performance", "outlook"
            ],
            "investment_research": [
                "investment", "research", "analysis", "portfolio", "asset", "valuation",
                "performance", "returns", "strategy", "optimization", "allocation"
            ],
            "algorithmic_trading": [
                "trading", "algorithm", "strategy", "execution", "automation", "signal",
                "backtest", "optimization", "performance", "market", "timing"
            ],
            "user_retention": [
                "retention", "churn", "engagement", "loyalty", "lifetime", "value",
                "behavior", "usage", "activity", "satisfaction", "conversion"
            ],
            "anti_money_laundering": [
                "aml", "money", "laundering", "compliance", "suspicious", "transaction",
                "monitoring", "reporting", "investigation", "regulatory", "kyc"
            ],
            "insurance_pricing": [
                "insurance", "premium", "pricing", "actuarial", "underwriting", "risk",
                "claims", "modeling", "policy", "coverage", "assessment"
            ]
        }
    
    def _initialize_industry_keywords(self) -> Dict[str, List[str]]:
        """Map industries to relevant keywords"""
        return {
            "banking": [
                "bank", "financial", "transaction", "account", "payment", "lending",
                "deposit", "withdrawal", "credit", "debit", "merchant", "atm"
            ],
            "insurance": [
                "insurance", "claim", "policy", "premium", "coverage", "underwriting",
                "actuarial", "risk", "health", "auto", "life", "property"
            ],
            "fintech": [
                "fintech", "digital", "mobile", "app", "platform", "startup",
                "innovation", "technology", "api", "user", "engagement"
            ],
            "investment": [
                "investment", "portfolio", "trading", "market", "stock", "bond",
                "asset", "fund", "return", "performance", "risk"
            ],
            "credit_assessment": [
                "credit", "scoring", "assessment", "alternative", "data", "underbanked",
                "inclusion", "microfinance", "lending", "approval"
            ]
        }
    
    def _build_search_index(self):
        """Build TF-IDF search index for semantic matching"""
        documents = []
        for dataset in self.datasets:
            # Combine all text features for indexing
            doc_text = " ".join([
                dataset.name,
                dataset.description,
                " ".join(dataset.use_cases),
                " ".join(dataset.data_types),
                " ".join(dataset.features),
                dataset.industry
            ])
            documents.append(doc_text)
        
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(documents)
    
    def search_datasets(self, query: str, limit: int = 10) -> List[Tuple[DatasetMetadata, float]]:
        """Search datasets using semantic similarity"""
        query_vector = self.tfidf_vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Get top matches
        top_indices = similarities.argsort()[-limit:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0.1:  # Minimum relevance threshold
                results.append((self.datasets[idx], similarities[idx]))
        
        return results

class QueryAnalyzer:
    """Analyze natural language queries to extract intent and requirements"""
    
    def __init__(self):
        self.intent_patterns = {
            "fraud_detection": [
                r"fraud", r"suspicious", r"anomaly", r"detection", r"unusual.*transaction",
                r"security.*analysis", r"risk.*detection"
            ],
            "credit_scoring": [
                r"credit.*scor", r"loan.*approval", r"default.*predict", r"underwriting",
                r"creditworthiness", r"lending.*decision"
            ],
            "market_analysis": [
                r"market.*trend", r"sentiment.*analysis", r"investment.*research",
                r"trading.*strategy", r"market.*intelligence"
            ],
            "customer_analytics": [
                r"customer.*segment", r"user.*behavior", r"retention.*analysis",
                r"churn.*predict", r"engagement.*metrics"
            ],
            "risk_assessment": [
                r"risk.*assess", r"risk.*model", r"exposure.*analysis",
                r"compliance.*monitoring", r"regulatory.*report"
            ]
        }
        
        self.industry_patterns = {
            "banking": [r"bank", r"financial.*institution", r"transaction", r"payment"],
            "insurance": [r"insurance", r"claim", r"policy", r"underwriting"],
            "fintech": [r"fintech", r"digital.*payment", r"mobile.*app", r"startup"],
            "investment": [r"investment", r"portfolio", r"trading", r"asset.*management"]
        }
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """Analyze query to extract intent, industry, and requirements"""
        query_lower = query.lower()
        
        # Extract intent
        detected_intents = []
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    detected_intents.append(intent)
                    break
        
        # Extract industry
        detected_industries = []
        for industry, patterns in self.industry_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    detected_industries.append(industry)
                    break
        
        # Extract data requirements
        data_requirements = self._extract_data_requirements(query_lower)
        
        # Extract geographic requirements
        geographic_hints = self._extract_geographic_requirements(query_lower)
        
        return {
            "intents": detected_intents,
            "industries": detected_industries,
            "data_requirements": data_requirements,
            "geographic_requirements": geographic_hints,
            "original_query": query,
            "confidence": self._calculate_confidence(detected_intents, detected_industries)
        }
    
    def _extract_data_requirements(self, query: str) -> List[str]:
        """Extract specific data requirements from query"""
        requirements = []
        
        # Look for specific data types
        data_type_patterns = {
            "transaction_data": [r"transaction", r"payment", r"purchase"],
            "user_behavior": [r"user.*behavior", r"customer.*activity", r"engagement"],
            "historical_data": [r"historical", r"past", r"trend", r"time.*series"],
            "real_time": [r"real.*time", r"live", r"streaming", r"current"],
            "demographic": [r"demographic", r"age", r"gender", r"location"],
            "financial_metrics": [r"financial", r"revenue", r"profit", r"income"]
        }
        
        for data_type, patterns in data_type_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query):
                    requirements.append(data_type)
                    break
        
        return requirements
    
    def _extract_geographic_requirements(self, query: str) -> List[str]:
        """Extract geographic requirements from query"""
        geographic_patterns = {
            "asia_pacific": [r"asia", r"apac", r"asia.*pacific"],
            "southeast_asia": [r"southeast.*asia", r"sea", r"asean"],
            "singapore": [r"singapore", r"sg"],
            "malaysia": [r"malaysia", r"my"],
            "thailand": [r"thailand", r"th"],
            "indonesia": [r"indonesia", r"id"],
            "philippines": [r"philippines", r"ph"],
            "hong_kong": [r"hong.*kong", r"hk"],
            "taiwan": [r"taiwan", r"tw"]
        }
        
        requirements = []
        for region, patterns in geographic_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query):
                    requirements.append(region)
                    break
        
        return requirements
    
    def _calculate_confidence(self, intents: List[str], industries: List[str]) -> float:
        """Calculate confidence score for query analysis"""
        base_confidence = 0.5
        
        # Increase confidence based on detected intents and industries
        if intents:
            base_confidence += 0.3
        if industries:
            base_confidence += 0.2
        
        return min(1.0, base_confidence)

class RecommendationEngine:
    """Generate intelligent dataset recommendations"""
    
    def __init__(self, knowledge_base: DatasetKnowledgeBase):
        self.kb = knowledge_base
        self.analyzer = QueryAnalyzer()
    
    def get_recommendations(self, query: str, limit: int = 5) -> List[RecommendationResult]:
        """Get dataset recommendations for a natural language query"""
        # Analyze the query
        analysis = self.analyzer.analyze_query(query)
        
        # Search for relevant datasets
        search_results = self.kb.search_datasets(query, limit * 2)
        
        # Score and rank datasets
        recommendations = []
        for dataset, semantic_score in search_results:
            compatibility_score = self._calculate_compatibility_score(
                dataset, analysis, semantic_score
            )
            
            if compatibility_score > 0.3:  # Minimum threshold
                recommendation = self._create_recommendation(
                    dataset, analysis, compatibility_score
                )
                recommendations.append(recommendation)
        
        # Sort by compatibility score and return top results
        recommendations.sort(key=lambda x: x.compatibility_score, reverse=True)
        return recommendations[:limit]
    
    def _calculate_compatibility_score(self, dataset: DatasetMetadata, 
                                     analysis: Dict[str, Any], 
                                     semantic_score: float) -> float:
        """Calculate comprehensive compatibility score"""
        score = semantic_score * 0.4  # Base semantic similarity
        
        # Intent matching
        intent_match = 0
        for intent in analysis["intents"]:
            if intent in dataset.use_cases:
                intent_match += 1
        
        if analysis["intents"]:
            intent_score = intent_match / len(analysis["intents"])
            score += intent_score * 0.3
        
        # Industry matching
        industry_match = 0
        for industry in analysis["industries"]:
            if industry == dataset.industry:
                industry_match = 1
                break
        
        score += industry_match * 0.2
        
        # Geographic matching
        geo_match = 0
        if analysis["geographic_requirements"]:
            for geo in analysis["geographic_requirements"]:
                if any(geo.lower() in coverage.lower() 
                      for coverage in dataset.geographic_coverage):
                    geo_match = 1
                    break
            score += geo_match * 0.1
        
        return min(1.0, score)
    
    def _create_recommendation(self, dataset: DatasetMetadata, 
                             analysis: Dict[str, Any], 
                             compatibility_score: float) -> RecommendationResult:
        """Create detailed recommendation result"""
        # Generate reasoning
        reasoning = self._generate_reasoning(dataset, analysis, compatibility_score)
        
        # Find matching use cases
        use_case_matches = [
            use_case for use_case in analysis["intents"]
            if use_case in dataset.use_cases
        ]
        
        # Identify missing features (placeholder logic)
        missing_features = self._identify_missing_features(dataset, analysis)
        
        # Generate alternative suggestions
        alternatives = self._generate_alternatives(dataset, analysis)
        
        # Estimate cost
        estimated_cost = self._estimate_cost(dataset, analysis)
        
        # Assess implementation complexity
        complexity = self._assess_complexity(dataset, analysis)
        
        return RecommendationResult(
            dataset_id=dataset.dataset_id,
            name=dataset.name,
            compatibility_score=round(compatibility_score, 3),
            reasoning=reasoning,
            use_case_match=use_case_matches,
            missing_features=missing_features,
            alternative_suggestions=alternatives,
            estimated_cost=estimated_cost,
            implementation_complexity=complexity
        )
    
    def _generate_reasoning(self, dataset: DatasetMetadata, 
                           analysis: Dict[str, Any], 
                           score: float) -> str:
        """Generate human-readable reasoning for recommendation"""
        reasons = []
        
        # Intent alignment
        matching_intents = [
            intent for intent in analysis["intents"]
            if intent in dataset.use_cases
        ]
        
        if matching_intents:
            reasons.append(f"Perfect match for {', '.join(matching_intents)} use cases")
        
        # Industry alignment
        if dataset.industry in analysis["industries"]:
            reasons.append(f"Specifically designed for {dataset.industry} sector")
        
        # Geographic coverage
        if analysis["geographic_requirements"]:
            matching_regions = [
                region for region in analysis["geographic_requirements"]
                if any(region.lower() in coverage.lower() 
                      for coverage in dataset.geographic_coverage)
            ]
            if matching_regions:
                reasons.append(f"Covers required geographic regions: {', '.join(matching_regions)}")
        
        # Data quality
        if dataset.quality_score > 90:
            reasons.append(f"High data quality score ({dataset.quality_score}%)")
        
        # Update frequency
        if dataset.update_frequency in ["daily", "real_time"]:
            reasons.append(f"Frequent updates ({dataset.update_frequency})")
        
        if not reasons:
            reasons.append("Semantic similarity to query requirements")
        
        return ". ".join(reasons) + "."
    
    def _identify_missing_features(self, dataset: DatasetMetadata, 
                                  analysis: Dict[str, Any]) -> List[str]:
        """Identify potentially missing features for the use case"""
        missing = []
        
        # Common features for different use cases
        feature_requirements = {
            "fraud_detection": ["fraud_labels", "risk_scores", "behavioral_features"],
            "credit_scoring": ["payment_history", "income_data", "debt_ratios"],
            "market_analysis": ["price_data", "volume_data", "volatility_metrics"],
            "customer_segmentation": ["demographic_data", "behavior_features", "preferences"]
        }
        
        for intent in analysis["intents"]:
            if intent in feature_requirements:
                required_features = feature_requirements[intent]
                for feature in required_features:
                    # Simple check if feature concepts are present
                    if not any(feature.lower() in dataset_feature.lower() 
                             for dataset_feature in dataset.features):
                        missing.append(feature)
        
        return missing[:3]  # Limit to top 3 missing features
    
    def _generate_alternatives(self, dataset: DatasetMetadata, 
                             analysis: Dict[str, Any]) -> List[str]:
        """Generate alternative dataset suggestions"""
        alternatives = []
        
        # Find similar datasets
        for other_dataset in self.kb.datasets:
            if (other_dataset.dataset_id != dataset.dataset_id and 
                other_dataset.industry == dataset.industry):
                alternatives.append(other_dataset.name)
        
        return alternatives[:2]  # Limit to 2 alternatives
    
    def _estimate_cost(self, dataset: DatasetMetadata, 
                      analysis: Dict[str, Any]) -> float:
        """Estimate cost based on typical usage patterns"""
        base_cost = dataset.price_per_query
        
        # Estimate queries per month based on use case
        use_case_multipliers = {
            "fraud_detection": 1000,  # High volume
            "credit_scoring": 500,    # Medium volume
            "market_analysis": 200,   # Lower volume
            "customer_segmentation": 100  # Periodic analysis
        }
        
        estimated_queries = 100  # Default
        for intent in analysis["intents"]:
            if intent in use_case_multipliers:
                estimated_queries = max(estimated_queries, use_case_multipliers[intent])
        
        return round(base_cost * estimated_queries, 2)
    
    def _assess_complexity(self, dataset: DatasetMetadata, 
                          analysis: Dict[str, Any]) -> str:
        """Assess implementation complexity"""
        complexity_factors = 0
        
        # Data size complexity
        if dataset.size_gb > 100:
            complexity_factors += 1
        
        # Number of features
        if len(dataset.features) > 20:
            complexity_factors += 1
        
        # Update frequency
        if dataset.update_frequency == "real_time":
            complexity_factors += 1
        
        if complexity_factors == 0:
            return "Low"
        elif complexity_factors <= 2:
            return "Medium"
        else:
            return "High"

# Initialize global components
knowledge_base = DatasetKnowledgeBase()
recommendation_engine = RecommendationEngine(knowledge_base)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "AI Query Agent",
        "version": "1.0.0"
    })

@app.route('/api/v1/agent/recommend', methods=['POST'])
def get_recommendations():
    """Get dataset recommendations for a natural language query"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                "error": "Missing required field 'query'"
            }), 400
        
        query = data['query']
        limit = data.get('limit', 5)
        
        # Get recommendations
        recommendations = recommendation_engine.get_recommendations(query, limit)
        
        # Convert to JSON-serializable format
        result = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "total_recommendations": len(recommendations),
            "recommendations": [asdict(rec) for rec in recommendations],
            "analysis": recommendation_engine.analyzer.analyze_query(query)
        }
        
        logger.info(f"Generated {len(recommendations)} recommendations for query: {query}")
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error generating recommendations: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/api/v1/agent/analyze', methods=['POST'])
def analyze_query():
    """Analyze a natural language query to extract intent and requirements"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                "error": "Missing required field 'query'"
            }), 400
        
        query = data['query']
        
        # Analyze query
        analysis = recommendation_engine.analyzer.analyze_query(query)
        
        result = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "analysis": analysis
        }
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error analyzing query: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/api/v1/agent/datasets', methods=['GET'])
def get_available_datasets():
    """Get list of all available datasets with metadata"""
    try:
        datasets = [asdict(dataset) for dataset in knowledge_base.datasets]
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_datasets": len(datasets),
            "datasets": datasets
        }
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error retrieving datasets: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/api/v1/agent/explain/<recommendation_id>', methods=['GET'])
def explain_recommendation(recommendation_id: str):
    """Get detailed explanation for a specific recommendation"""
    try:
        # In a real implementation, this would fetch from a database
        # For demo purposes, we'll generate a detailed explanation
        
        explanation = {
            "recommendation_id": recommendation_id,
            "timestamp": datetime.now().isoformat(),
            "detailed_analysis": {
                "feature_relevance": "Analysis of how dataset features align with query requirements",
                "use_case_mapping": "Explanation of how the dataset supports specific use cases",
                "quality_assessment": "Data quality metrics and reliability indicators",
                "cost_benefit_analysis": "Projected ROI and cost considerations",
                "implementation_guidance": "Step-by-step integration recommendations"
            },
            "confidence_factors": [
                "Semantic similarity to query",
                "Historical usage patterns",
                "Data quality scores",
                "Provider reputation"
            ],
            "alternative_approaches": [
                "Consider combining multiple datasets",
                "Explore feature engineering opportunities",
                "Evaluate synthetic data options"
            ]
        }
        
        return jsonify(explanation)
    
    except Exception as e:
        logger.error(f"Error explaining recommendation: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    logger.info("Starting AI Query Agent Service...")
    app.run(host='0.0.0.0', port=8000, debug=True)