#!/usr/bin/env python3
"""
Underwriting MCP Server for risk assessment and settlement analysis

This server provides underwriting tools including risk assessment,
settlement analysis, and policy review capabilities.
"""

import asyncio
import logging
import json
import random
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn


@dataclass
class RiskAssessment:
    """Risk assessment result"""
    risk_score: int
    risk_level: str
    risk_factors: List[str]
    mitigation_recommendations: List[str]


@dataclass
class SettlementAnalysis:
    """Settlement analysis result"""
    recommended_amount: float
    min_settlement: float
    max_settlement: float
    confidence: int
    strategy: str
    considerations: List[str]
    risks: List[str]


@dataclass
class PolicyReview:
    """Policy review result"""
    coverage_applicable: bool
    coverage_percentage: int
    deductible_amount: float
    covered_perils: List[str]
    exclusions: List[str]
    special_conditions: List[str]


class MCPRequest(BaseModel):
    """MCP request structure"""
    tool: str
    parameters: Dict[str, Any]
    request_id: Optional[str] = None


class MCPResponse(BaseModel):
    """MCP response structure"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    request_id: Optional[str] = None


class UnderwritingMCPServer:
    """MCP Server for underwriting analysis tools"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize underwriting knowledge base
        self._initialize_risk_factors()
        self._initialize_settlement_guidelines()
        self._initialize_coverage_rules()
        
        # Create FastAPI app
        self.app = FastAPI(
            title="Underwriting MCP Server",
            description="MCP server providing underwriting analysis tools",
            version="1.0.0"
        )
        
        # Add CORS middleware
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Set up routes
        self._setup_routes()
    
    def _initialize_risk_factors(self):
        """Initialize risk assessment factors"""
        
        self.risk_factors = {
            "industry_risks": {
                "construction": 85,
                "manufacturing": 70,
                "restaurant": 75,
                "retail": 45,
                "office": 25,
                "healthcare": 60,
                "transportation": 80
            },
            "location_risks": {
                "flood_zone": 40,
                "high_crime": 35,
                "earthquake_zone": 45,
                "hurricane_zone": 50,
                "wildfire_area": 55,
                "urban_core": 30
            },
            "operational_risks": {
                "24_hour_operation": 25,
                "hazardous_materials": 60,
                "high_employee_turnover": 30,
                "poor_maintenance": 45,
                "inadequate_security": 35,
                "financial_distress": 70
            },
            "claims_history": {
                "no_claims_5_years": -20,
                "1_claim_3_years": 15,
                "2_claims_3_years": 35,
                "3_plus_claims_3_years": 60,
                "large_claim_history": 45
            }
        }
        
        self.mitigation_strategies = {
            "high_risk": [
                "Implement comprehensive safety program",
                "Increase deductibles to reduce moral hazard",
                "Require quarterly loss control visits",
                "Install monitored security systems",
                "Mandate employee safety training"
            ],
            "medium_risk": [
                "Annual safety inspections required",
                "Implement basic loss prevention measures",
                "Provide safety training resources",
                "Monitor claims frequency closely"
            ],
            "low_risk": [
                "Standard risk management practices",
                "Annual policy review recommended",
                "Maintain current safety standards"
            ]
        }
    
    def _initialize_settlement_guidelines(self):
        """Initialize settlement analysis guidelines"""
        
        self.settlement_factors = {
            "liability_strength": {
                "clear_liability": 0.9,  # 90% of damages
                "probable_liability": 0.75,  # 75% of damages
                "disputed_liability": 0.5,  # 50% of damages
                "questionable_liability": 0.25  # 25% of damages
            },
            "damages_certainty": {
                "well_documented": 1.0,
                "adequately_documented": 0.9,
                "poorly_documented": 0.7,
                "disputed_damages": 0.6
            },
            "legal_considerations": {
                "statute_of_limitations": 0.8,
                "comparative_negligence": 0.7,
                "contributory_negligence": 0.5,
                "joint_and_several": 1.2
            }
        }
        
        self.settlement_strategies = {
            "aggressive": "Quick settlement to minimize costs and exposure",
            "conservative": "Thorough investigation before settlement",
            "defensive": "Prepare for litigation while negotiating",
            "collaborative": "Work cooperatively with claimant counsel"
        }
    
    def _initialize_coverage_rules(self):
        """Initialize policy coverage rules"""
        
        self.coverage_triggers = {
            "occurrence": ["accident", "incident", "event", "happening"],
            "claims_made": ["claim", "demand", "suit", "proceeding"],
            "discovery": ["discovered", "found", "identified", "became_aware"]
        }
        
        self.common_exclusions = {
            "pollution": ["pollution", "contamination", "toxic", "hazardous_waste"],
            "professional": ["professional_services", "errors_omissions", "negligent_act"],
            "employment": ["discrimination", "harassment", "wrongful_termination"],
            "cyber": ["data_breach", "cyber_attack", "computer_virus", "hacking"],
            "war": ["war", "terrorism", "hostile_act", "military_action"],
            "nuclear": ["nuclear", "radioactive", "atomic_energy"]
        }
        
        self.coverage_conditions = {
            "notice_requirements": "Prompt notice required",
            "cooperation_clause": "Insured must cooperate with investigation",
            "no_voluntary_payments": "No payments without consent",
            "preservation_of_property": "Duty to preserve damaged property"
        }
    
    def _assess_risk_score(self, data: str) -> RiskAssessment:
        """Assess risk based on provided data"""
        
        data_lower = data.lower()
        risk_score = 50  # Base risk score
        identified_factors = []
        
        # Industry risk assessment
        for industry, score in self.risk_factors["industry_risks"].items():
            if industry in data_lower:
                risk_score += (score - 50) * 0.3  # Weight industry risk
                identified_factors.append(f"Industry risk: {industry} (+{score-50} points)")
                break
        
        # Location risk assessment
        for location_risk, score in self.risk_factors["location_risks"].items():
            if any(word in data_lower for word in location_risk.split("_")):
                risk_score += score * 0.2  # Weight location risk
                identified_factors.append(f"Location risk: {location_risk} (+{score} points)")
        
        # Operational risk assessment
        for op_risk, score in self.risk_factors["operational_risks"].items():
            if any(word in data_lower for word in op_risk.split("_")):
                risk_score += score * 0.25  # Weight operational risk
                identified_factors.append(f"Operational risk: {op_risk} (+{score} points)")
        
        # Claims history assessment
        for history_factor, score in self.risk_factors["claims_history"].items():
            if any(word in data_lower for word in history_factor.split("_")):
                risk_score += score * 0.4  # Weight claims history heavily
                identified_factors.append(f"Claims history: {history_factor} ({score:+d} points)")
        
        # Ensure score is within bounds
        risk_score = max(1, min(100, int(risk_score)))
        
        # Determine risk level
        if risk_score >= 80:
            risk_level = "HIGH"
            recommendations = self.mitigation_strategies["high_risk"]
        elif risk_score >= 60:
            risk_level = "MEDIUM-HIGH"
            recommendations = self.mitigation_strategies["high_risk"][:3]
        elif risk_score >= 40:
            risk_level = "MEDIUM"
            recommendations = self.mitigation_strategies["medium_risk"]
        else:
            risk_level = "LOW"
            recommendations = self.mitigation_strategies["low_risk"]
        
        return RiskAssessment(
            risk_score=risk_score,
            risk_level=risk_level,
            risk_factors=identified_factors,
            mitigation_recommendations=recommendations
        )
    
    def _analyze_settlement(self, data: str) -> SettlementAnalysis:
        """Analyze settlement options"""
        
        data_lower = data.lower()
        
        # Extract claim amount if mentioned
        amount_match = re.search(r'\$[\d,]+(?:\.\d{2})?', data)
        base_amount = 10000  # Default base amount
        if amount_match:
            amount_str = amount_match.group().replace('$', '').replace(',', '')
            base_amount = float(amount_str)
        
        # Assess liability strength
        liability_factor = 0.75  # Default to probable liability
        for liability_type, factor in self.settlement_factors["liability_strength"].items():
            if any(word in data_lower for word in liability_type.split("_")):
                liability_factor = factor
                break
        
        # Assess damages certainty
        damages_factor = 0.9  # Default to adequately documented
        for damage_type, factor in self.settlement_factors["damages_certainty"].items():
            if any(word in data_lower for word in damage_type.split("_")):
                damages_factor = factor
                break
        
        # Calculate recommended settlement
        recommended_amount = base_amount * liability_factor * damages_factor
        
        # Add some variability
        variance = random.uniform(0.8, 1.2)
        recommended_amount *= variance
        
        # Calculate settlement range
        min_settlement = recommended_amount * 0.6
        max_settlement = recommended_amount * 1.4
        
        # Determine confidence level
        confidence = 75  # Base confidence
        if "well documented" in data_lower:
            confidence += 15
        if "clear liability" in data_lower:
            confidence += 10
        if "disputed" in data_lower:
            confidence -= 20
        
        confidence = max(30, min(95, confidence))
        
        # Select strategy
        if liability_factor >= 0.9:
            strategy = self.settlement_strategies["aggressive"]
        elif liability_factor <= 0.5:
            strategy = self.settlement_strategies["defensive"]
        else:
            strategy = self.settlement_strategies["conservative"]
        
        # Generate considerations and risks
        considerations = [
            f"Liability assessment: {liability_factor*100:.0f}% probability",
            f"Damages certainty: {damages_factor*100:.0f}% confidence",
            "Consider policy limits and deductibles",
            "Evaluate litigation costs vs settlement"
        ]
        
        risks = []
        if liability_factor < 0.6:
            risks.append("Disputed liability increases litigation risk")
        if damages_factor < 0.8:
            risks.append("Uncertain damages may lead to higher verdict")
        if base_amount > 100000:
            risks.append("Large claim attracts more aggressive plaintiff counsel")
        
        return SettlementAnalysis(
            recommended_amount=round(recommended_amount, 2),
            min_settlement=round(min_settlement, 2),
            max_settlement=round(max_settlement, 2),
            confidence=confidence,
            strategy=strategy,
            considerations=considerations,
            risks=risks if risks else ["Standard settlement risks apply"]
        )
    
    def _review_policy_coverage(self, data: str) -> PolicyReview:
        """Review policy coverage applicability"""
        
        data_lower = data.lower()
        
        # Determine if coverage applies
        coverage_applies = True
        coverage_percentage = 100
        deductible = 0
        covered_perils = []
        exclusions = []
        conditions = []
        
        # Check for coverage triggers
        trigger_found = False
        for trigger_type, keywords in self.coverage_triggers.items():
            if any(word in data_lower for word in keywords):
                covered_perils.append(f"Coverage triggered by {trigger_type}")
                trigger_found = True
                break
        
        if not trigger_found:
            coverage_applies = False
            coverage_percentage = 0
            exclusions.append("No coverage trigger identified")
        
        # Check for exclusions
        for exclusion_type, keywords in self.common_exclusions.items():
            if any(word in data_lower for word in keywords):
                if exclusion_type == "pollution" and "sudden_accidental" in data_lower:
                    # Exception to pollution exclusion
                    covered_perils.append("Sudden and accidental pollution coverage")
                else:
                    exclusions.append(f"{exclusion_type.replace('_', ' ').title()} exclusion applies")
                    if coverage_applies:
                        coverage_percentage = 0
                        coverage_applies = False
        
        # Add standard covered perils if coverage applies
        if coverage_applies:
            standard_perils = [
                "Fire and lightning",
                "Windstorm and hail",
                "Explosion",
                "Vandalism",
                "Theft",
                "Water damage (excluding flood)"
            ]
            covered_perils.extend(standard_perils)
        
        # Extract deductible if mentioned
        deductible_match = re.search(r'deductible.*?\$[\d,]+', data_lower)
        if deductible_match:
            amount_match = re.search(r'\$[\d,]+', deductible_match.group())
            if amount_match:
                deductible = float(amount_match.group().replace('$', '').replace(',', ''))
        else:
            # Default deductible based on claim type
            if "property" in data_lower:
                deductible = 2500
            elif "liability" in data_lower:
                deductible = 0  # No deductible for liability
            else:
                deductible = 1000
        
        # Add standard policy conditions
        conditions = [
            self.coverage_conditions["notice_requirements"],
            self.coverage_conditions["cooperation_clause"]
        ]
        
        if "property" in data_lower:
            conditions.append(self.coverage_conditions["preservation_of_property"])
        
        if coverage_percentage > 0 and exclusions:
            # Partial coverage due to exclusions
            coverage_percentage = 50
        
        return PolicyReview(
            coverage_applicable=coverage_applies,
            coverage_percentage=coverage_percentage,
            deductible_amount=deductible,
            covered_perils=covered_perils,
            exclusions=exclusions,
            special_conditions=conditions
        )
    
    def _setup_routes(self):
        """Set up FastAPI routes"""
        
        @self.app.get("/health")
        async def health_check():
            """Health check endpoint"""
            return {"status": "healthy", "timestamp": datetime.now().isoformat()}
        
        @self.app.get("/tools")
        async def get_tools():
            """Get available tools"""
            return {
                "tools": ["risk_assessment", "settlement_analysis", "policy_review"],
                "description": "Underwriting analysis and decision support tools"
            }
        
        @self.app.post("/risk")
        async def assess_risk(request: MCPRequest):
            """Assess risk factors"""
            try:
                parameters = request.parameters
                data = parameters.get("data", "")
                
                assessment = self._assess_risk_score(data)
                
                return MCPResponse(
                    success=True,
                    data={"assessment": asdict(assessment)},
                    request_id=request.request_id
                )
                
            except Exception as e:
                return MCPResponse(
                    success=False,
                    error=f"Risk assessment error: {str(e)}",
                    request_id=request.request_id
                )
        
        @self.app.post("/settlement")
        async def analyze_settlement(request: MCPRequest):
            """Analyze settlement options"""
            try:
                parameters = request.parameters
                data = parameters.get("data", "")
                
                analysis = self._analyze_settlement(data)
                
                return MCPResponse(
                    success=True,
                    data={"analysis": asdict(analysis)},
                    request_id=request.request_id
                )
                
            except Exception as e:
                return MCPResponse(
                    success=False,
                    error=f"Settlement analysis error: {str(e)}",
                    request_id=request.request_id
                )
        
        @self.app.post("/review")
        async def review_policy(request: MCPRequest):
            """Review policy coverage"""
            try:
                parameters = request.parameters
                data = parameters.get("data", "")
                
                review = self._review_policy_coverage(data)
                
                return MCPResponse(
                    success=True,
                    data={"review": asdict(review)},
                    request_id=request.request_id
                )
                
            except Exception as e:
                return MCPResponse(
                    success=False,
                    error=f"Policy review error: {str(e)}",
                    request_id=request.request_id
                )
    
    def run_server(self, host: str = "0.0.0.0", port: int = 8003):
        """Run the MCP server"""
        self.logger.info(f"Starting Underwriting MCP Server on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port)


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and run server
    server = UnderwritingMCPServer()
    server.run_server()