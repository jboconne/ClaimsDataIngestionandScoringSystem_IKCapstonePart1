#!/usr/bin/env python3
"""
Policy MCP Server for fictitious P&C policy data

This server provides access to a fictitious database of property & casualty
insurance policies for testing and demonstration purposes.
"""

import asyncio
import logging
import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn


@dataclass
class PolicyRecord:
    """Fictitious policy record"""
    policy_number: str
    insured_name: str
    policy_type: str
    effective_date: str
    expiration_date: str
    annual_premium: float
    coverage_limits: Dict[str, float]
    deductibles: Dict[str, float]
    broker_agent: str
    underwriter: str
    policy_conditions: List[str]
    status: str
    risk_score: int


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


class PolicyMCPServer:
    """MCP Server for policy data access"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.policies_db = self._generate_fictitious_policies()
        
        # Create FastAPI app
        self.app = FastAPI(
            title="Policy MCP Server",
            description="MCP server providing access to P&C policy data",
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
    
    def _generate_fictitious_policies(self) -> List[PolicyRecord]:
        """Generate fictitious policy data for testing"""
        
        # Company names for insureds
        company_names = [
            "Acme Manufacturing Corp", "Global Industries LLC", "Northside Properties Inc",
            "Riverside Construction Co", "Metro Restaurant Group", "Pinnacle Tech Solutions",
            "Westfield Retail Centers", "Skyline Transportation", "Greenfield Energy LLC",
            "Coastal Marine Services", "Summit Healthcare Group", "Valley Auto Sales",
            "Hillcrest Real Estate", "Midwest Logistics Co", "Pacific Coast Hotels",
            "Mountain View Apartments", "Sunset Electronics", "Brookfield Insurance Agency",
            "Fairway Golf Club", "Lakeside Marina", "Downtown Office Complex",
            "Industrial Park Properties", "City Center Mall", "Suburban Shopping Plaza"
        ]
        
        # Policy types and their typical coverage structures
        policy_types = {
            "Commercial Property": {
                "Building": (500000, 5000000),
                "Contents": (100000, 2000000),
                "Business Income": (250000, 1000000)
            },
            "General Liability": {
                "Per Occurrence": (1000000, 5000000),
                "General Aggregate": (2000000, 10000000),
                "Products Aggregate": (2000000, 10000000)
            },
            "Commercial Auto": {
                "Liability": (1000000, 5000000),
                "Physical Damage": (50000, 500000),
                "Uninsured Motorist": (1000000, 2000000)
            },
            "Workers Compensation": {
                "Per Accident": (100000, 1000000),
                "Disease Policy Limit": (500000, 1000000),
                "Disease Each Employee": (100000, 1000000)
            }
        }
        
        # Broker/Agent names
        brokers = [
            "Johnson Insurance Services", "Smith & Associates", "Premier Risk Solutions",
            "Alliance Insurance Group", "Coastal Insurance Brokers", "Mountain Risk Advisors"
        ]
        
        # Underwriter names
        underwriters = [
            "Sarah Johnson, CPCU", "Michael Chen, ARM", "Lisa Rodriguez, CIC",
            "David Kim, CPCU", "Jennifer Davis, ARM", "Robert Wilson, CIC"
        ]
        
        policies = []
        
        # Generate 50 fictitious policies
        for i in range(50):
            policy_num = f"CPP-{random.randint(100000000, 999999999)}"
            company = random.choice(company_names)
            policy_type = random.choice(list(policy_types.keys()))
            
            # Generate dates
            start_date = datetime.now() - timedelta(days=random.randint(0, 365))
            end_date = start_date + timedelta(days=365)
            
            # Generate coverage limits based on policy type
            coverage_structure = policy_types[policy_type]
            coverage_limits = {}
            deductibles = {}
            
            for coverage, (min_limit, max_limit) in coverage_structure.items():
                limit = random.randint(min_limit, max_limit)
                # Round to nearest thousand
                limit = round(limit / 1000) * 1000
                coverage_limits[coverage] = float(limit)
                
                # Deductibles are typically 1-5% of limits
                deductible = min(limit * random.uniform(0.01, 0.05), 25000)
                deductibles[coverage] = float(round(deductible / 100) * 100)
            
            # Calculate annual premium (rough estimate)
            total_limits = sum(coverage_limits.values())
            premium_rate = random.uniform(0.001, 0.01)  # 0.1% to 1% of total limits
            annual_premium = total_limits * premium_rate
            
            # Add some risk-based adjustments
            risk_score = random.randint(1, 100)
            if risk_score > 80:
                annual_premium *= 1.5  # High risk surcharge
            elif risk_score < 30:
                annual_premium *= 0.8  # Low risk discount
            
            # Generate policy conditions
            possible_conditions = [
                "Property must be protected by approved security system",
                "Monthly safety inspections required",
                "Fire suppression system maintenance required quarterly",
                "All employees must complete safety training annually",
                "No storage of hazardous materials without approval",
                "Building upgrades required by next renewal",
                "Loss control consultant visit required annually"
            ]
            
            conditions = random.sample(possible_conditions, random.randint(0, 3))
            
            policy = PolicyRecord(
                policy_number=policy_num,
                insured_name=company,
                policy_type=policy_type,
                effective_date=start_date.strftime("%Y-%m-%d"),
                expiration_date=end_date.strftime("%Y-%m-%d"),
                annual_premium=round(annual_premium, 2),
                coverage_limits=coverage_limits,
                deductibles=deductibles,
                broker_agent=random.choice(brokers),
                underwriter=random.choice(underwriters),
                policy_conditions=conditions,
                status="Active" if end_date > datetime.now() else "Expired",
                risk_score=risk_score
            )
            
            policies.append(policy)
        
        return policies
    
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
                "tools": ["policy_search", "policy_details"],
                "description": "Policy data access tools"
            }
        
        @self.app.post("/search")
        async def search_policies(request: MCPRequest):
            """Search for policies"""
            try:
                parameters = request.parameters
                query = parameters.get("query", "").lower()
                limit = parameters.get("limit", 10)
                
                # Search through policies
                matching_policies = []
                
                for policy in self.policies_db:
                    # Search in multiple fields
                    search_text = f"{policy.policy_number} {policy.insured_name} {policy.policy_type}".lower()
                    
                    if query in search_text:
                        matching_policies.append(asdict(policy))
                    
                    if len(matching_policies) >= limit:
                        break
                
                return MCPResponse(
                    success=True,
                    data={"policies": matching_policies[:limit]},
                    request_id=request.request_id
                )
                
            except Exception as e:
                return MCPResponse(
                    success=False,
                    error=f"Search error: {str(e)}",
                    request_id=request.request_id
                )
        
        @self.app.post("/details")
        async def get_policy_details(request: MCPRequest):
            """Get detailed policy information"""
            try:
                parameters = request.parameters
                policy_number = parameters.get("policy_number", "")
                
                # Find the specific policy
                policy = None
                for p in self.policies_db:
                    if p.policy_number == policy_number:
                        policy = p
                        break
                
                if policy:
                    return MCPResponse(
                        success=True,
                        data={"policy": asdict(policy)},
                        request_id=request.request_id
                    )
                else:
                    return MCPResponse(
                        success=False,
                        error=f"Policy {policy_number} not found",
                        request_id=request.request_id
                    )
                    
            except Exception as e:
                return MCPResponse(
                    success=False,
                    error=f"Details error: {str(e)}",
                    request_id=request.request_id
                )
    
    def run_server(self, host: str = "0.0.0.0", port: int = 8001):
        """Run the MCP server"""
        self.logger.info(f"Starting Policy MCP Server on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port)


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and run server
    server = PolicyMCPServer()
    server.run_server()