#!/usr/bin/env python3
"""
Simplified Policy Retrieval Agent

This agent retrieves policy information from fictitious P&C data sources
to support claims processing with contextual policy details.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from langchain_core.tools import tool


class SimplePolicyRetrievalAgent:
    """Simplified agent for retrieving policy information"""
    
    def __init__(self, mcp_client, llm=None):
        """
        Initialize the Policy Retrieval Agent
        
        Args:
            mcp_client: MCP client for accessing policy data
            llm: Language model for intelligent processing (optional)
        """
        self.mcp_client = mcp_client
        self.llm = llm
        self.logger = logging.getLogger(__name__)
    
    async def search_policies(self, search_criteria: str) -> str:
        """Search for policies based on criteria"""
        try:
            self.logger.info(f"Searching for policy information: {search_criteria}")
            
            if not self.mcp_client:
                return "MCP client not available"
            
            # Call MCP server for policy search
            result = await self.mcp_client.call_tool(
                "policy_search",
                {"query": search_criteria, "limit": 10}
            )
            
            if result and result.get('policies'):
                policies = result['policies']
                formatted_results = []
                
                for policy in policies[:5]:  # Limit to top 5 results
                    formatted_results.append(
                        f"Policy: {policy.get('policy_number', 'N/A')}\n"
                        f"Insured: {policy.get('insured_name', 'N/A')}\n"
                        f"Type: {policy.get('policy_type', 'N/A')}\n"
                        f"Status: {policy.get('status', 'N/A')}\n"
                        f"Effective: {policy.get('effective_date', 'N/A')} - {policy.get('expiration_date', 'N/A')}\n"
                    )
                
                return "\n---\n".join(formatted_results)
            else:
                return "No policies found matching the search criteria."
                
        except Exception as e:
            self.logger.error(f"Error searching policies: {e}")
            return f"Error searching policies: {str(e)}"
    
    async def get_policy_details(self, policy_number: str) -> str:
        """Get detailed information for a specific policy"""
        try:
            self.logger.info(f"Retrieving details for policy: {policy_number}")
            
            if not self.mcp_client:
                return "MCP client not available"
            
            # Call MCP server for detailed policy information
            result = await self.mcp_client.call_tool(
                "policy_details",
                {"policy_number": policy_number}
            )
            
            if result and result.get('policy'):
                policy = result['policy']
                
                # Format detailed policy information
                details = [
                    f"Policy Number: {policy.get('policy_number', 'N/A')}",
                    f"Insured: {policy.get('insured_name', 'N/A')}",
                    f"Policy Type: {policy.get('policy_type', 'N/A')}",
                    f"Effective Period: {policy.get('effective_date', 'N/A')} to {policy.get('expiration_date', 'N/A')}",
                    f"Annual Premium: ${policy.get('premium', 0):,.2f}",
                    f"Broker/Agent: {policy.get('broker_agent', 'N/A')}",
                    f"Underwriter: {policy.get('underwriter', 'N/A')}",
                    "",
                    "Coverage Limits:",
                ]
                
                for coverage, limit in policy.get('coverage_limits', {}).items():
                    details.append(f"  {coverage}: ${limit:,.2f}")
                
                details.append("\nDeductibles:")
                for coverage, deductible in policy.get('deductibles', {}).items():
                    details.append(f"  {coverage}: ${deductible:,.2f}")
                
                if policy.get('policy_conditions'):
                    details.append("\nSpecial Conditions:")
                    for condition in policy['policy_conditions']:
                        details.append(f"  • {condition}")
                
                return "\n".join(details)
            else:
                return f"Policy {policy_number} not found."
                
        except Exception as e:
            self.logger.error(f"Error retrieving policy details: {e}")
            return f"Error retrieving policy details: {str(e)}"
    
    async def find_relevant_policies(self, claim_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find policies relevant to a claim based on claim information
        
        Args:
            claim_info: Dictionary containing claim details
            
        Returns:
            List of relevant policies with analysis
        """
        try:
            relevant_policies = []
            
            # Search by policy number if available
            if claim_info.get('policy_number'):
                policy_details = await self.get_policy_details(claim_info['policy_number'])
                if "not found" not in policy_details.lower():
                    relevant_policies.append({
                        "policy_number": claim_info['policy_number'],
                        "details": policy_details,
                        "analysis": "Policy found by direct lookup"
                    })
            
            # Search by insured name if no policy number or as backup
            if claim_info.get('insured_name') and (not relevant_policies or len(relevant_policies) == 0):
                search_results = await self.search_policies(claim_info['insured_name'])
                
                if "Policy:" in search_results:
                    # Parse the first policy from search results
                    lines = search_results.split('\n')
                    for line in lines:
                        if line.startswith('Policy:'):
                            policy_num = line.split('Policy:')[1].strip()
                            if policy_num != 'N/A':
                                policy_details = await self.get_policy_details(policy_num)
                                if "not found" not in policy_details.lower():
                                    relevant_policies.append({
                                        "policy_number": policy_num,
                                        "details": policy_details,
                                        "analysis": "Policy found by insured name search"
                                    })
                                    break
            
            return relevant_policies
            
        except Exception as e:
            self.logger.error(f"Error finding relevant policies: {e}")
            return []