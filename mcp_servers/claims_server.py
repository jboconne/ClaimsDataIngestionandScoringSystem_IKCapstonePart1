#!/usr/bin/env python3
"""
Claims MCP Server for loss estimation and fraud analysis

This server provides tools for estimating claim losses and analyzing
potential fraud indicators using fictitious industry data.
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
class LossEstimation:
    """Loss estimation result"""
    estimated_amount: float
    low_estimate: float
    high_estimate: float
    confidence_level: int
    estimation_basis: str
    factors: List[str]


@dataclass
class FraudAnalysis:
    """Fraud analysis result"""
    fraud_score: int
    risk_level: str
    red_flags: List[str]
    recommendations: List[str]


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


class ClaimsMCPServer:
    """MCP Server for claims processing tools"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize industry benchmarks and patterns
        self._initialize_loss_benchmarks()
        self._initialize_fraud_patterns()
        
        # Create FastAPI app
        self.app = FastAPI(
            title="Claims MCP Server", 
            description="MCP server providing claims processing tools",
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
    
    def _initialize_loss_benchmarks(self):
        """Initialize loss estimation benchmarks"""
        
        # Cost per square foot for different types of property damage
        self.property_costs = {
            "fire_damage": {"min": 15, "max": 150, "avg": 75},  # per sq ft
            "water_damage": {"min": 5, "max": 50, "avg": 20},
            "wind_damage": {"min": 10, "max": 80, "avg": 35},
            "hail_damage": {"min": 8, "max": 25, "avg": 15},
            "theft": {"min": 500, "max": 50000, "avg": 5000},  # total loss
            "vandalism": {"min": 200, "max": 10000, "avg": 2000}
        }
        
        # Auto claim costs
        self.auto_costs = {
            "property_damage": {"min": 500, "max": 75000, "avg": 8000},
            "bodily_injury": {"min": 1000, "max": 500000, "avg": 25000},
            "collision": {"min": 1000, "max": 50000, "avg": 6000},
            "comprehensive": {"min": 500, "max": 30000, "avg": 3000}
        }
        
        # Liability claim costs
        self.liability_costs = {
            "slip_and_fall": {"min": 2000, "max": 150000, "avg": 20000},
            "product_liability": {"min": 5000, "max": 1000000, "avg": 50000},
            "professional_liability": {"min": 10000, "max": 500000, "avg": 75000},
            "general_liability": {"min": 1000, "max": 250000, "avg": 15000}
        }
    
    def _initialize_fraud_patterns(self):
        """Initialize fraud detection patterns"""
        
        # Red flag keywords and patterns
        self.fraud_indicators = {
            "suspicious_timing": [
                "immediately after policy inception",
                "shortly before policy expiration", 
                "weekend incident",
                "holiday occurrence"
            ],
            "suspicious_circumstances": [
                "no witnesses",
                "conflicting statements",
                "previous claims",
                "financial difficulties",
                "unusual circumstances"
            ],
            "documentation_issues": [
                "missing receipts",
                "altered documents",
                "late reporting",
                "incomplete information"
            ],
            "behavioral_indicators": [
                "excessive pressure for settlement",
                "unwilling to cooperate",
                "evasive answers",
                "coaching of witnesses"
            ]
        }
        
        # Risk multipliers based on claim characteristics
        self.risk_multipliers = {
            "large_claim": 1.5,  # Claims over $50k
            "repeat_claimant": 2.0,  # Multiple claims in 3 years
            "cash_business": 1.3,  # Cash-heavy businesses
            "high_risk_industry": 1.4,  # Construction, restaurants, etc.
            "remote_location": 1.2,  # Hard to verify locations
            "new_policy": 1.8  # Claims within 90 days of inception
        }
    
    def _estimate_property_loss(self, claim_details: str) -> LossEstimation:
        """Estimate property damage loss"""
        
        details_lower = claim_details.lower()
        
        # Determine damage type
        damage_type = "fire_damage"  # default
        for damage in self.property_costs.keys():
            if damage.replace("_", " ") in details_lower:
                damage_type = damage
                break
        
        cost_data = self.property_costs[damage_type]
        
        # Extract square footage if mentioned
        sq_ft_match = re.search(r'(\d+)\s*(?:sq\.?\s*ft\.?|square\s+feet)', details_lower)
        square_footage = int(sq_ft_match.group(1)) if sq_ft_match else random.randint(500, 5000)
        
        # Calculate base estimate
        avg_cost_per_sqft = cost_data["avg"]
        base_estimate = square_footage * avg_cost_per_sqft
        
        # Add variability based on severity indicators
        severity_multiplier = 1.0
        if any(word in details_lower for word in ["severe", "extensive", "major", "total"]):
            severity_multiplier = random.uniform(1.5, 2.0)
        elif any(word in details_lower for word in ["minor", "light", "small", "limited"]):
            severity_multiplier = random.uniform(0.3, 0.7)
        
        estimated_amount = base_estimate * severity_multiplier
        
        # Calculate range
        variance = 0.3  # 30% variance
        low_estimate = estimated_amount * (1 - variance)
        high_estimate = estimated_amount * (1 + variance)
        
        # Determine confidence based on available information
        confidence = 75  # base confidence
        if sq_ft_match:
            confidence += 10  # specific size mentioned
        if any(word in details_lower for word in ["photos", "inspection", "documented"]):
            confidence += 10  # documentation available
        
        factors = [
            f"Property type: {damage_type.replace('_', ' ')}",
            f"Estimated square footage: {square_footage:,}",
            f"Severity multiplier: {severity_multiplier:.1f}x",
            f"Cost per sq ft: ${avg_cost_per_sqft}/sq ft"
        ]
        
        return LossEstimation(
            estimated_amount=round(estimated_amount, 2),
            low_estimate=round(low_estimate, 2),
            high_estimate=round(high_estimate, 2),
            confidence_level=min(confidence, 95),
            estimation_basis=f"Industry benchmark for {damage_type.replace('_', ' ')}",
            factors=factors
        )
    
    def _estimate_auto_loss(self, claim_details: str) -> LossEstimation:
        """Estimate auto claim loss"""
        
        details_lower = claim_details.lower()
        
        # Determine claim type
        claim_type = "collision"  # default
        if "bodily injury" in details_lower or "injury" in details_lower:
            claim_type = "bodily_injury"
        elif "comprehensive" in details_lower or "theft" in details_lower or "vandalism" in details_lower:
            claim_type = "comprehensive"
        elif "property damage" in details_lower:
            claim_type = "property_damage"
        
        cost_data = self.auto_costs[claim_type]
        
        # Base estimate with some randomness
        base_estimate = random.uniform(cost_data["min"], cost_data["max"])
        
        # Adjust based on severity
        if any(word in details_lower for word in ["total loss", "totaled", "destroyed"]):
            base_estimate = cost_data["max"] * random.uniform(0.8, 1.0)
        elif any(word in details_lower for word in ["minor", "fender bender", "small"]):
            base_estimate = cost_data["min"] * random.uniform(1.0, 2.0)
        
        # Calculate range
        variance = 0.4  # 40% variance for auto claims
        low_estimate = base_estimate * (1 - variance)
        high_estimate = base_estimate * (1 + variance)
        
        confidence = random.randint(65, 85)
        
        factors = [
            f"Claim type: {claim_type.replace('_', ' ')}",
            f"Industry average: ${cost_data['avg']:,.2f}",
            f"Claim range: ${cost_data['min']:,.2f} - ${cost_data['max']:,.2f}"
        ]
        
        return LossEstimation(
            estimated_amount=round(base_estimate, 2),
            low_estimate=round(low_estimate, 2),
            high_estimate=round(high_estimate, 2),
            confidence_level=confidence,
            estimation_basis=f"Auto insurance benchmarks for {claim_type}",
            factors=factors
        )
    
    def _estimate_liability_loss(self, claim_details: str) -> LossEstimation:
        """Estimate liability claim loss"""
        
        details_lower = claim_details.lower()
        
        # Determine liability type
        liability_type = "general_liability"  # default
        for liability in self.liability_costs.keys():
            if liability.replace("_", " ") in details_lower:
                liability_type = liability
                break
        
        cost_data = self.liability_costs[liability_type]
        
        # Base estimate
        base_estimate = random.uniform(cost_data["min"], cost_data["max"])
        
        # Adjust for severity
        if any(word in details_lower for word in ["serious", "permanent", "disability", "death"]):
            base_estimate = cost_data["max"] * random.uniform(0.7, 1.0)
        elif any(word in details_lower for word in ["minor", "small", "superficial"]):
            base_estimate = cost_data["min"] * random.uniform(1.0, 3.0)
        
        # Calculate range
        variance = 0.6  # 60% variance for liability claims
        low_estimate = base_estimate * (1 - variance)
        high_estimate = base_estimate * (1 + variance)
        
        confidence = random.randint(50, 75)  # Lower confidence for liability
        
        factors = [
            f"Liability type: {liability_type.replace('_', ' ')}",
            f"Industry average: ${cost_data['avg']:,.2f}",
            f"High variability expected"
        ]
        
        return LossEstimation(
            estimated_amount=round(base_estimate, 2),
            low_estimate=round(low_estimate, 2),
            high_estimate=round(high_estimate, 2),
            confidence_level=confidence,
            estimation_basis=f"Liability benchmarks for {liability_type}",
            factors=factors
        )
    
    def _analyze_fraud_indicators(self, claim_data: str) -> FraudAnalysis:
        """Analyze claim for fraud indicators"""
        
        claim_lower = claim_data.lower()
        red_flags = []
        fraud_score = 0
        
        # Check for suspicious timing
        for indicator in self.fraud_indicators["suspicious_timing"]:
            if any(word in claim_lower for word in indicator.split()):
                red_flags.append(f"Timing concern: {indicator}")
                fraud_score += 15
        
        # Check for suspicious circumstances
        for indicator in self.fraud_indicators["suspicious_circumstances"]:
            if any(word in claim_lower for word in indicator.split()):
                red_flags.append(f"Circumstantial concern: {indicator}")
                fraud_score += 10
        
        # Check for documentation issues
        for indicator in self.fraud_indicators["documentation_issues"]:
            if any(word in claim_lower for word in indicator.split()):
                red_flags.append(f"Documentation concern: {indicator}")
                fraud_score += 12
        
        # Check for behavioral indicators
        for indicator in self.fraud_indicators["behavioral_indicators"]:
            if any(word in claim_lower for word in indicator.split()):
                red_flags.append(f"Behavioral concern: {indicator}")
                fraud_score += 8
        
        # Apply risk multipliers
        if "large claim" in claim_lower or re.search(r'\$\s*[1-9]\d{4,}', claim_data):  # $10k+
            fraud_score = int(fraud_score * self.risk_multipliers["large_claim"])
            red_flags.append("Large claim amount increases risk")
        
        # Determine risk level
        if fraud_score < 30:
            risk_level = "LOW"
        elif fraud_score < 70:
            risk_level = "MEDIUM"
        else:
            risk_level = "HIGH"
        
        # Generate recommendations
        recommendations = []
        if risk_level == "HIGH":
            recommendations.extend([
                "Conduct detailed investigation",
                "Obtain independent expert evaluation",
                "Review claimant's claims history",
                "Consider surveillance if appropriate"
            ])
        elif risk_level == "MEDIUM":
            recommendations.extend([
                "Additional documentation required",
                "Independent inspection recommended",
                "Verify all facts and circumstances"
            ])
        else:
            recommendations.append("Standard claim handling procedures")
        
        return FraudAnalysis(
            fraud_score=min(fraud_score, 100),
            risk_level=risk_level,
            red_flags=red_flags[:10],  # Limit to top 10
            recommendations=recommendations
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
                "tools": ["loss_estimation", "fraud_analysis"],
                "description": "Claims processing and analysis tools"
            }
        
        @self.app.post("/estimate")
        async def estimate_loss(request: MCPRequest):
            """Estimate claim loss amount"""
            try:
                parameters = request.parameters
                claim_details = parameters.get("claim_details", "")
                
                # Determine claim type and estimate accordingly
                details_lower = claim_details.lower()
                
                if any(word in details_lower for word in ["property", "building", "fire", "water", "wind", "hail"]):
                    estimation = self._estimate_property_loss(claim_details)
                elif any(word in details_lower for word in ["auto", "vehicle", "car", "truck", "collision"]):
                    estimation = self._estimate_auto_loss(claim_details)
                elif any(word in details_lower for word in ["liability", "injury", "bodily", "slip", "fall"]):
                    estimation = self._estimate_liability_loss(claim_details)
                else:
                    # Default to property estimation
                    estimation = self._estimate_property_loss(claim_details)
                
                return MCPResponse(
                    success=True,
                    data={"estimation": asdict(estimation)},
                    request_id=request.request_id
                )
                
            except Exception as e:
                return MCPResponse(
                    success=False,
                    error=f"Estimation error: {str(e)}",
                    request_id=request.request_id
                )
        
        @self.app.post("/fraud")
        async def analyze_fraud(request: MCPRequest):
            """Analyze fraud indicators in claim"""
            try:
                parameters = request.parameters
                claim_data = parameters.get("claim_data", "")
                
                analysis = self._analyze_fraud_indicators(claim_data)
                
                return MCPResponse(
                    success=True,
                    data={"analysis": asdict(analysis)},
                    request_id=request.request_id
                )
                
            except Exception as e:
                return MCPResponse(
                    success=False,
                    error=f"Fraud analysis error: {str(e)}",
                    request_id=request.request_id
                )
    
    def run_server(self, host: str = "0.0.0.0", port: int = 8002):
        """Run the MCP server"""
        self.logger.info(f"Starting Claims MCP Server on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port)


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and run server
    server = ClaimsMCPServer()
    server.run_server()