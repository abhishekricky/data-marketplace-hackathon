"""
Natural Language Processing module for query understanding
"""

import re
import nltk
from typing import Dict, List, Any, Tuple
import spacy
from collections import defaultdict

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class AdvancedQueryProcessor:
    """Advanced NLP processor for understanding complex financial queries"""
    
    def __init__(self):
        self.financial_entities = self._load_financial_entities()
        self.intent_classifiers = self._load_intent_classifiers()
        self.context_extractors = self._load_context_extractors()
        
        # Load spaCy model for NER
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def _load_financial_entities(self) -> Dict[str, List[str]]:
        """Load financial domain entities and synonyms"""
        return {
            "fraud_indicators": [
                "fraud", "fraudulent", "suspicious", "anomaly", "anomalous", "unusual",
                "irregular", "outlier", "abnormal", "deceptive", "illegitimate"
            ],
            "credit_terms": [
                "credit", "score", "rating", "creditworthiness", "default", "delinquent",
                "payment history", "debt-to-income", "utilization", "bureau", "fico"
            ],
            "transaction_types": [
                "transaction", "payment", "transfer", "withdrawal", "deposit", "purchase",
                "sale", "refund", "chargeback", "settlement", "clearing"
            ],
            "risk_indicators": [
                "risk", "risky", "exposure", "volatility", "uncertainty", "probability",
                "likelihood", "hazard", "vulnerability", "threat"
            ],
            "market_terms": [
                "market", "trading", "investment", "portfolio", "asset", "equity",
                "bond", "commodity", "currency", "forex", "derivative"
            ],
            "customer_terms": [
                "customer", "client", "user", "account holder", "subscriber", "member",
                "participant", "individual", "consumer", "end-user"
            ],
            "geographic_entities": [
                "singapore", "malaysia", "thailand", "indonesia", "philippines", "vietnam",
                "hong kong", "taiwan", "south korea", "japan", "asia", "asean", "apac"
            ],
            "time_periods": [
                "daily", "weekly", "monthly", "quarterly", "annually", "real-time",
                "historical", "current", "past", "future", "trending"
            ],
            "data_characteristics": [
                "anonymized", "masked", "encrypted", "compliant", "gdpr", "pci-dss",
                "high-quality", "clean", "validated", "structured", "unstructured"
            ]
        }
    
    def _load_intent_classifiers(self) -> Dict[str, Dict[str, Any]]:
        """Load intent classification patterns and weights"""
        return {
            "fraud_detection": {
                "primary_patterns": [
                    r"detect.*fraud", r"fraud.*detection", r"identify.*suspicious",
                    r"anomaly.*detection", r"unusual.*activity", r"security.*monitoring"
                ],
                "secondary_patterns": [
                    r"prevent.*fraud", r"anti.*fraud", r"risk.*monitoring",
                    r"suspicious.*transaction", r"illegitimate.*activity"
                ],
                "context_words": ["transaction", "payment", "account", "behavior", "pattern"],
                "weight": 1.0
            },
            "credit_assessment": {
                "primary_patterns": [
                    r"credit.*scor", r"assess.*creditworthiness", r"loan.*approval",
                    r"default.*predict", r"underwriting", r"credit.*risk"
                ],
                "secondary_patterns": [
                    r"lending.*decision", r"risk.*assessment", r"payment.*behavior",
                    r"financial.*health", r"debt.*analysis"
                ],
                "context_words": ["borrower", "applicant", "loan", "mortgage", "credit"],
                "weight": 1.0
            },
            "market_intelligence": {
                "primary_patterns": [
                    r"market.*analysis", r"investment.*research", r"trading.*strategy",
                    r"sentiment.*analysis", r"market.*intelligence"
                ],
                "secondary_patterns": [
                    r"price.*prediction", r"volatility.*analysis", r"trend.*analysis",
                    r"market.*research", r"competitive.*intelligence"
                ],
                "context_words": ["stock", "market", "price", "volume", "sentiment"],
                "weight": 1.0
            },
            "customer_analytics": {
                "primary_patterns": [
                    r"customer.*segment", r"user.*behavior", r"retention.*analysis",
                    r"churn.*predict", r"engagement.*analysis"
                ],
                "secondary_patterns": [
                    r"customer.*journey", r"lifetime.*value", r"usage.*pattern",
                    r"satisfaction.*analysis", r"behavioral.*analytics"
                ],
                "context_words": ["customer", "user", "behavior", "engagement", "retention"],
                "weight": 1.0
            },
            "compliance_monitoring": {
                "primary_patterns": [
                    r"compliance.*monitoring", r"regulatory.*reporting", r"aml.*detection",
                    r"kyc.*verification", r"audit.*trail"
                ],
                "secondary_patterns": [
                    r"policy.*enforcement", r"regulation.*compliance", r"legal.*requirement",
                    r"supervisory.*reporting", r"governance.*monitoring"
                ],
                "context_words": ["regulation", "compliance", "audit", "policy", "governance"],
                "weight": 1.0
            },
            "operational_efficiency": {
                "primary_patterns": [
                    r"process.*optimization", r"efficiency.*analysis", r"performance.*monitoring",
                    r"cost.*reduction", r"automation.*opportunity"
                ],
                "secondary_patterns": [
                    r"workflow.*improvement", r"resource.*utilization", r"productivity.*analysis",
                    r"operational.*metrics", r"efficiency.*metrics"
                ],
                "context_words": ["process", "operation", "efficiency", "performance", "cost"],
                "weight": 0.8
            }
        }
    
    def _load_context_extractors(self) -> Dict[str, List[str]]:
        """Load context extraction patterns"""
        return {
            "industry_context": [
                r"banking.*sector", r"insurance.*industry", r"fintech.*company",
                r"investment.*firm", r"financial.*institution"
            ],
            "use_case_context": [
                r"for.*purpose", r"in.*order.*to", r"to.*help.*with",
                r"looking.*for", r"need.*data.*for"
            ],
            "constraint_context": [
                r"within.*budget", r"real.*time.*requirement", r"privacy.*concern",
                r"compliance.*requirement", r"geographic.*restriction"
            ],
            "quality_context": [
                r"high.*quality", r"accurate.*data", r"reliable.*source",
                r"verified.*data", r"clean.*dataset"
            ]
        }
    
    def process_advanced_query(self, query: str) -> Dict[str, Any]:
        """Process query with advanced NLP techniques"""
        result = {
            "original_query": query,
            "processed_query": self._preprocess_query(query),
            "entities": self._extract_entities(query),
            "intents": self._classify_intents(query),
            "context": self._extract_context(query),
            "requirements": self._extract_requirements(query),
            "confidence_score": 0.0
        }
        
        # Calculate overall confidence
        result["confidence_score"] = self._calculate_confidence(result)
        
        return result
    
    def _preprocess_query(self, query: str) -> str:
        """Preprocess query text"""
        # Convert to lowercase
        processed = query.lower()
        
        # Remove extra whitespace
        processed = re.sub(r'\s+', ' ', processed).strip()
        
        # Expand common abbreviations
        abbreviations = {
            "ml": "machine learning",
            "ai": "artificial intelligence",
            "aml": "anti money laundering",
            "kyc": "know your customer",
            "roi": "return on investment",
            "ltv": "lifetime value",
            "cac": "customer acquisition cost"
        }
        
        for abbr, expansion in abbreviations.items():
            processed = re.sub(rf'\b{abbr}\b', expansion, processed)
        
        return processed
    
    def _extract_entities(self, query: str) -> Dict[str, List[str]]:
        """Extract financial domain entities"""
        entities = defaultdict(list)
        query_lower = query.lower()
        
        # Extract domain-specific entities
        for entity_type, entity_list in self.financial_entities.items():
            for entity in entity_list:
                if entity.lower() in query_lower:
                    entities[entity_type].append(entity)
        
        # Use spaCy for named entity recognition if available
        if self.nlp:
            doc = self.nlp(query)
            for ent in doc.ents:
                if ent.label_ in ["ORG", "GPE", "MONEY", "PERCENT"]:
                    entities["named_entities"].append({
                        "text": ent.text,
                        "label": ent.label_,
                        "start": ent.start_char,
                        "end": ent.end_char
                    })
        
        return dict(entities)
    
    def _classify_intents(self, query: str) -> List[Dict[str, Any]]:
        """Classify query intents with confidence scores"""
        intents = []
        query_lower = query.lower()
        
        for intent_name, patterns in self.intent_classifiers.items():
            primary_score = 0
            secondary_score = 0
            context_score = 0
            
            # Check primary patterns
            for pattern in patterns["primary_patterns"]:
                if re.search(pattern, query_lower):
                    primary_score += 1
            
            # Check secondary patterns
            for pattern in patterns["secondary_patterns"]:
                if re.search(pattern, query_lower):
                    secondary_score += 0.5
            
            # Check context words
            context_words_found = 0
            for word in patterns["context_words"]:
                if word.lower() in query_lower:
                    context_words_found += 1
            
            if patterns["context_words"]:
                context_score = context_words_found / len(patterns["context_words"])
            
            # Calculate overall intent score
            intent_score = (
                (primary_score * 0.6) + 
                (secondary_score * 0.3) + 
                (context_score * 0.1)
            ) * patterns["weight"]
            
            if intent_score > 0.3:  # Minimum threshold
                intents.append({
                    "intent": intent_name,
                    "confidence": min(1.0, intent_score),
                    "primary_matches": primary_score,
                    "secondary_matches": secondary_score,
                    "context_score": context_score
                })
        
        # Sort by confidence
        intents.sort(key=lambda x: x["confidence"], reverse=True)
        return intents
    
    def _extract_context(self, query: str) -> Dict[str, List[str]]:
        """Extract contextual information"""
        context = defaultdict(list)
        query_lower = query.lower()
        
        for context_type, patterns in self.context_extractors.items():
            for pattern in patterns:
                matches = re.findall(pattern, query_lower)
                if matches:
                    context[context_type].extend(matches)
        
        return dict(context)
    
    def _extract_requirements(self, query: str) -> Dict[str, Any]:
        """Extract specific data and technical requirements"""
        requirements = {
            "data_types": [],
            "geographic_scope": [],
            "time_sensitivity": [],
            "quality_requirements": [],
            "compliance_needs": [],
            "technical_constraints": []
        }
        
        query_lower = query.lower()
        
        # Data type requirements
        data_type_patterns = {
            "transaction_data": r"transaction|payment|purchase|sale",
            "user_behavior": r"user.*behavior|customer.*activity|engagement",
            "market_data": r"market.*data|price.*data|trading.*data",
            "demographic_data": r"demographic|age|gender|location|income",
            "financial_metrics": r"financial.*metric|revenue|profit|income|expense"
        }
        
        for data_type, pattern in data_type_patterns.items():
            if re.search(pattern, query_lower):
                requirements["data_types"].append(data_type)
        
        # Geographic scope
        geographic_patterns = {
            "global": r"global|worldwide|international",
            "regional": r"asia|apac|asean|region",
            "country_specific": r"singapore|malaysia|thailand|indonesia|philippines"
        }
        
        for scope, pattern in geographic_patterns.items():
            if re.search(pattern, query_lower):
                requirements["geographic_scope"].append(scope)
        
        # Time sensitivity
        time_patterns = {
            "real_time": r"real.*time|live|streaming|immediate",
            "near_real_time": r"near.*real.*time|recent|current",
            "historical": r"historical|past|archived|trend"
        }
        
        for time_req, pattern in time_patterns.items():
            if re.search(pattern, query_lower):
                requirements["time_sensitivity"].append(time_req)
        
        # Quality requirements
        quality_patterns = {
            "high_accuracy": r"accurate|precise|reliable|verified",
            "completeness": r"complete|comprehensive|full|entire",
            "consistency": r"consistent|standardized|normalized"
        }
        
        for quality_req, pattern in quality_patterns.items():
            if re.search(pattern, query_lower):
                requirements["quality_requirements"].append(quality_req)
        
        # Compliance needs
        compliance_patterns = {
            "privacy": r"privacy|pii|gdpr|personal.*data",
            "security": r"secure|encrypted|protected|confidential",
            "regulatory": r"compliant|regulation|legal|audit"
        }
        
        for compliance_req, pattern in compliance_patterns.items():
            if re.search(pattern, query_lower):
                requirements["compliance_needs"].append(compliance_req)
        
        return requirements
    
    def _calculate_confidence(self, result: Dict[str, Any]) -> float:
        """Calculate overall confidence score for query processing"""
        confidence_factors = []
        
        # Intent confidence
        if result["intents"]:
            avg_intent_confidence = sum(intent["confidence"] for intent in result["intents"]) / len(result["intents"])
            confidence_factors.append(avg_intent_confidence * 0.4)
        
        # Entity extraction confidence
        entity_score = min(1.0, len(result["entities"]) / 5.0)  # Normalize to max 5 entity types
        confidence_factors.append(entity_score * 0.3)
        
        # Requirements specificity
        total_requirements = sum(len(req_list) for req_list in result["requirements"].values())
        requirements_score = min(1.0, total_requirements / 10.0)  # Normalize to max 10 requirements
        confidence_factors.append(requirements_score * 0.2)
        
        # Query length and complexity (longer, more specific queries are better)
        query_length_score = min(1.0, len(result["original_query"].split()) / 20.0)
        confidence_factors.append(query_length_score * 0.1)
        
        if confidence_factors:
            return sum(confidence_factors)
        else:
            return 0.5  # Default moderate confidence

class QueryEnhancer:
    """Enhance queries with domain knowledge and context"""
    
    def __init__(self):
        self.domain_knowledge = self._load_domain_knowledge()
        self.query_templates = self._load_query_templates()
    
    def _load_domain_knowledge(self) -> Dict[str, Dict[str, Any]]:
        """Load financial domain knowledge for query enhancement"""
        return {
            "fraud_detection": {
                "key_indicators": ["unusual_amounts", "frequency_patterns", "location_anomalies", "time_patterns"],
                "data_requirements": ["transaction_history", "user_behavior", "merchant_data", "device_info"],
                "typical_features": ["amount", "merchant_category", "location", "time", "frequency"],
                "success_metrics": ["precision", "recall", "false_positive_rate", "detection_speed"]
            },
            "credit_scoring": {
                "key_indicators": ["payment_history", "credit_utilization", "length_of_history", "credit_mix"],
                "data_requirements": ["credit_bureau_data", "alternative_data", "income_verification", "debt_info"],
                "typical_features": ["payment_history", "debt_to_income", "credit_age", "inquiries"],
                "success_metrics": ["accuracy", "approval_rate", "default_rate", "bias_metrics"]
            },
            "market_analysis": {
                "key_indicators": ["price_movements", "volume_patterns", "sentiment_signals", "volatility"],
                "data_requirements": ["price_data", "volume_data", "news_sentiment", "economic_indicators"],
                "typical_features": ["price", "volume", "sentiment_score", "volatility_index"],
                "success_metrics": ["prediction_accuracy", "sharpe_ratio", "max_drawdown", "alpha"]
            }
        }
    
    def _load_query_templates(self) -> Dict[str, List[str]]:
        """Load query enhancement templates"""
        return {
            "clarification_questions": [
                "What is the primary business objective?",
                "What is the expected timeline for implementation?",
                "Are there specific regulatory requirements?",
                "What is the acceptable cost range?",
                "Do you need real-time or batch processing?"
            ],
            "suggestion_templates": [
                "Consider also looking at {alternative_dataset} for additional insights",
                "You might benefit from combining this with {complementary_data}",
                "For better results, consider {feature_engineering_suggestion}",
                "To meet compliance requirements, ensure {compliance_recommendation}"
            ]
        }
    
    def enhance_query(self, original_query: str, processing_result: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance query with additional context and suggestions"""
        enhanced_result = processing_result.copy()
        
        # Add domain-specific enhancements
        enhanced_result["enhancements"] = {
            "suggested_features": self._suggest_features(processing_result),
            "complementary_data": self._suggest_complementary_data(processing_result),
            "implementation_considerations": self._suggest_implementation_considerations(processing_result),
            "success_metrics": self._suggest_success_metrics(processing_result),
            "clarification_questions": self._generate_clarification_questions(processing_result)
        }
        
        # Enhance requirements with domain knowledge
        enhanced_result["enhanced_requirements"] = self._enhance_requirements(processing_result)
        
        return enhanced_result
    
    def _suggest_features(self, result: Dict[str, Any]) -> List[str]:
        """Suggest relevant features based on detected intents"""
        suggestions = []
        
        for intent_info in result["intents"]:
            intent = intent_info["intent"]
            if intent in self.domain_knowledge:
                suggestions.extend(self.domain_knowledge[intent]["typical_features"])
        
        return list(set(suggestions))  # Remove duplicates
    
    def _suggest_complementary_data(self, result: Dict[str, Any]) -> List[str]:
        """Suggest complementary datasets"""
        suggestions = []
        
        for intent_info in result["intents"]:
            intent = intent_info["intent"]
            if intent in self.domain_knowledge:
                suggestions.extend(self.domain_knowledge[intent]["data_requirements"])
        
        return list(set(suggestions))
    
    def _suggest_implementation_considerations(self, result: Dict[str, Any]) -> List[str]:
        """Suggest implementation considerations"""
        considerations = []
        
        # Based on compliance needs
        if "privacy" in result["requirements"].get("compliance_needs", []):
            considerations.append("Implement PII masking and anonymization")
            considerations.append("Ensure GDPR compliance mechanisms")
        
        # Based on time sensitivity
        if "real_time" in result["requirements"].get("time_sensitivity", []):
            considerations.append("Set up streaming data pipelines")
            considerations.append("Implement low-latency processing")
        
        # Based on data types
        if "transaction_data" in result["requirements"].get("data_types", []):
            considerations.append("Implement fraud detection safeguards")
            considerations.append("Set up transaction monitoring")
        
        return considerations
    
    def _suggest_success_metrics(self, result: Dict[str, Any]) -> List[str]:
        """Suggest relevant success metrics"""
        metrics = []
        
        for intent_info in result["intents"]:
            intent = intent_info["intent"]
            if intent in self.domain_knowledge:
                metrics.extend(self.domain_knowledge[intent]["success_metrics"])
        
        return list(set(metrics))
    
    def _generate_clarification_questions(self, result: Dict[str, Any]) -> List[str]:
        """Generate clarification questions based on query analysis"""
        questions = []
        
        # If multiple intents detected
        if len(result["intents"]) > 1:
            questions.append("Which use case is your primary focus?")
        
        # If no geographic scope specified
        if not result["requirements"].get("geographic_scope"):
            questions.append("What geographic region are you targeting?")
        
        # If no time sensitivity specified
        if not result["requirements"].get("time_sensitivity"):
            questions.append("Do you need real-time or historical data?")
        
        # If high confidence but vague requirements
        if result["confidence_score"] > 0.8 and len(result["requirements"].get("data_types", [])) < 2:
            questions.append("Are there specific data characteristics you require?")
        
        return questions
    
    def _enhance_requirements(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance requirements with domain knowledge"""
        enhanced = result["requirements"].copy()
        
        # Add implicit requirements based on intents
        for intent_info in result["intents"]:
            intent = intent_info["intent"]
            
            # Add common requirements for specific intents
            if intent == "fraud_detection":
                if "security" not in enhanced.get("compliance_needs", []):
                    enhanced.setdefault("compliance_needs", []).append("security")
                if "real_time" not in enhanced.get("time_sensitivity", []):
                    enhanced.setdefault("time_sensitivity", []).append("near_real_time")
            
            elif intent == "credit_assessment":
                if "privacy" not in enhanced.get("compliance_needs", []):
                    enhanced.setdefault("compliance_needs", []).append("privacy")
                if "high_accuracy" not in enhanced.get("quality_requirements", []):
                    enhanced.setdefault("quality_requirements", []).append("high_accuracy")
        
        return enhanced