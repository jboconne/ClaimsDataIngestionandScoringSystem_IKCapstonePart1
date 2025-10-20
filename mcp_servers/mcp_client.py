#!/usr/bin/env python3
"""
MCP Client for accessing P&C data sources

This client provides a unified interface for accessing all MCP servers
used by the agentic AI system.
"""

import asyncio
import logging
import json
from typing import Dict, List, Optional, Any
from datetime import datetime

import httpx
from pydantic import BaseModel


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


class MCPClient:
    """Client for accessing MCP servers providing P&C data"""
    
    def __init__(self, 
                 policy_server_url: str = "http://localhost:8001",
                 claims_server_url: str = "http://localhost:8002", 
                 underwriting_server_url: str = "http://localhost:8003",
                 timeout: int = 30):
        """
        Initialize MCP Client
        
        Args:
            policy_server_url: URL for policy data MCP server
            claims_server_url: URL for claims data MCP server
            underwriting_server_url: URL for underwriting MCP server
            timeout: Request timeout in seconds
        """
        self.policy_server_url = policy_server_url
        self.claims_server_url = claims_server_url
        self.underwriting_server_url = underwriting_server_url
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)
        
        # Server endpoints mapping
        self.server_endpoints = {
            "policy_search": f"{policy_server_url}/search",
            "policy_details": f"{policy_server_url}/details",
            "loss_estimation": f"{claims_server_url}/estimate",
            "fraud_analysis": f"{claims_server_url}/fraud",
            "risk_assessment": f"{underwriting_server_url}/risk",
            "settlement_analysis": f"{underwriting_server_url}/settlement",
            "policy_review": f"{underwriting_server_url}/review"
        }
        
        # HTTP client for async requests
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def call_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Call a specific tool on the appropriate MCP server
        
        Args:
            tool_name: Name of the tool to call
            parameters: Parameters for the tool
            
        Returns:
            Tool response data or None if error
        """
        try:
            if tool_name not in self.server_endpoints:
                raise ValueError(f"Unknown tool: {tool_name}")
            
            endpoint = self.server_endpoints[tool_name]
            
            # Create MCP request
            request = MCPRequest(
                tool=tool_name,
                parameters=parameters,
                request_id=f"{tool_name}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            )
            
            self.logger.info(f"Calling MCP tool: {tool_name} at {endpoint}")
            
            # Make HTTP request to MCP server
            response = await self.client.post(
                endpoint,
                json=request.dict(),
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                response_data = response.json()
                mcp_response = MCPResponse(**response_data)
                
                if mcp_response.success:
                    return mcp_response.data
                else:
                    self.logger.error(f"MCP tool error: {mcp_response.error}")
                    return None
            else:
                self.logger.error(f"HTTP error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error calling MCP tool {tool_name}: {e}")
            return None
    
    async def health_check(self) -> Dict[str, bool]:
        """
        Check health of all MCP servers
        
        Returns:
            Dictionary with server health status
        """
        health_status = {}
        
        servers = {
            "policy_server": f"{self.policy_server_url}/health",
            "claims_server": f"{self.claims_server_url}/health", 
            "underwriting_server": f"{self.underwriting_server_url}/health"
        }
        
        for server_name, health_url in servers.items():
            try:
                response = await self.client.get(health_url, timeout=5)
                health_status[server_name] = response.status_code == 200
            except Exception as e:
                self.logger.error(f"Health check failed for {server_name}: {e}")
                health_status[server_name] = False
        
        return health_status
    
    async def get_available_tools(self) -> Dict[str, List[str]]:
        """
        Get list of available tools from all servers
        
        Returns:
            Dictionary mapping server names to available tools
        """
        available_tools = {}
        
        servers = {
            "policy_server": f"{self.policy_server_url}/tools",
            "claims_server": f"{self.claims_server_url}/tools",
            "underwriting_server": f"{self.underwriting_server_url}/tools"
        }
        
        for server_name, tools_url in servers.items():
            try:
                response = await self.client.get(tools_url)
                if response.status_code == 200:
                    tools_data = response.json()
                    available_tools[server_name] = tools_data.get("tools", [])
                else:
                    available_tools[server_name] = []
            except Exception as e:
                self.logger.error(f"Error getting tools from {server_name}: {e}")
                available_tools[server_name] = []
        
        return available_tools
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()


# Convenience functions for specific operations
async def search_policies(client: MCPClient, query: str, limit: int = 10) -> Optional[Dict[str, Any]]:
    """Search for policies"""
    return await client.call_tool("policy_search", {"query": query, "limit": limit})


async def get_policy_details(client: MCPClient, policy_number: str) -> Optional[Dict[str, Any]]:
    """Get detailed policy information"""
    return await client.call_tool("policy_details", {"policy_number": policy_number})


async def estimate_loss(client: MCPClient, claim_details: str) -> Optional[Dict[str, Any]]:
    """Estimate loss amount"""
    return await client.call_tool("loss_estimation", {"claim_details": claim_details})


async def analyze_fraud(client: MCPClient, claim_data: str) -> Optional[Dict[str, Any]]:
    """Analyze fraud indicators"""
    return await client.call_tool("fraud_analysis", {"claim_data": claim_data})


async def assess_risk(client: MCPClient, data: str) -> Optional[Dict[str, Any]]:
    """Assess risk factors"""
    return await client.call_tool("risk_assessment", {"data": data})


async def analyze_settlement(client: MCPClient, data: str) -> Optional[Dict[str, Any]]:
    """Analyze settlement options"""
    return await client.call_tool("settlement_analysis", {"data": data})


async def review_policy(client: MCPClient, data: str) -> Optional[Dict[str, Any]]:
    """Review policy coverage"""
    return await client.call_tool("policy_review", {"data": data})