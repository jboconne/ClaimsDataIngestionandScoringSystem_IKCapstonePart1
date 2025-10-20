#!/usr/bin/env python3
"""
Policy Retrieval Agent using LangChain and MCP

This agent retrieves policy information from fictitious P&C data sources
to support claims processing with contextual policy details.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field

from langchain_core.agents import AgentAction, AgentFinish
from langchain_core.tools import BaseTool, tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnablePassthrough


class PolicyInfo(BaseModel):
    """Structured policy information"""
    policy_number: str = Field(description="Policy identification number")
    policy_type: str = Field(description="Type of policy (e.g., Commercial Property, General Liability)")
    insured_name: str = Field(description="Name of the insured party")
    coverage_limits: Dict[str, float] = Field(description="Coverage limits by coverage type")
    deductibles: Dict[str, float] = Field(description="Deductibles by coverage type")
    effective_date: str = Field(description="Policy effective date")
    expiration_date: str = Field(description="Policy expiration date")
    premium: float = Field(description="Annual premium amount")
    broker_agent: str = Field(description="Broker or agent information")
    underwriter: str = Field(description="Underwriter information")
    policy_conditions: List[str] = Field(description="Special policy conditions or endorsements")


class PolicySearchTool(BaseTool):
    """Tool for searching policy information via MCP"""
    
    name: str = "policy_search"
    description: str = "Search for policy information by policy number, insured name, or other criteria"
    mcp_client: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, mcp_client, **kwargs):
        super().__init__(mcp_client=mcp_client, **kwargs)
    
    def _run(self, query: str) -> str:
        """Search for policy information synchronously"""
        return asyncio.run(self._arun(query))
    
    async def _arun(self, query: str) -> str:
        """Search for policy information asynchronously"""
        try:
            self.logger.info(f"Searching for policy information: {query}")
            
            # Call MCP server for policy search
            result = await self.mcp_client.call_tool(
                "policy_search",
                {"query": query, "limit": 10}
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


class PolicyDetailsTool(BaseTool):
    """Tool for retrieving detailed policy information"""
    
    name: str = "policy_details"
    description: str = "Retrieve detailed information for a specific policy by policy number"
    mcp_client: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, mcp_client, **kwargs):
        super().__init__(mcp_client=mcp_client, **kwargs)
    
    def _run(self, policy_number: str) -> str:
        """Get policy details synchronously"""
        return asyncio.run(self._arun(policy_number))
    
    async def _arun(self, policy_number: str) -> str:
        """Get policy details asynchronously"""
        try:
            self.logger.info(f"Retrieving details for policy: {policy_number}")
            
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


class PolicyRetrievalAgent:
    """Agent for retrieving policy information to support claims processing"""
    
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
        
        # Initialize tools
        self.policy_search_tool = PolicySearchTool(mcp_client)
        self.policy_details_tool = PolicyDetailsTool(mcp_client)
        
        # Create prompt template for policy analysis
        self.policy_analysis_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a property & casualty insurance policy expert. 
            Analyze the provided policy information and extract relevant details for claims processing.
            Focus on coverage limits, deductibles, conditions, and any exclusions that might apply to the claim.
            Provide clear, structured information that claims adjusters can use immediately."""),
            ("human", """Policy Information:
{policy_info}

Claim Context:
{claim_context}

Please analyze this policy information and highlight:
1. Relevant coverage that applies to this type of claim
2. Coverage limits and deductibles
3. Any conditions or exclusions that might impact the claim
4. Recommendations for the claims adjuster
""")
        ])
        
        # Set up output parser
        self.output_parser = PydanticOutputParser(pydantic_object=PolicyInfo)
    
    async def search_policies(self, search_criteria: str) -> str:
        """Search for policies based on criteria"""
        return await self.policy_search_tool._arun(search_criteria)
    
    async def get_policy_details(self, policy_number: str) -> str:
        """Get detailed information for a specific policy"""
        return await self.policy_details_tool._arun(policy_number)
    
    async def analyze_policy_for_claim(self, policy_number: str, claim_context: str) -> str:
        """
        Analyze a policy in the context of a specific claim
        
        Args:
            policy_number: Policy number to analyze
            claim_context: Context about the claim (type, details, etc.)
            
        Returns:
            Analysis of policy coverage relevant to the claim
        """
        try:
            # Get detailed policy information
            policy_info = await self.get_policy_details(policy_number)
            
            if not self.llm:
                return f"Policy Details:\n{policy_info}\n\nClaim Context: {claim_context}"
            
            # Use LLM to analyze policy in context of claim
            chain = (
                {"policy_info": RunnablePassthrough(), "claim_context": RunnablePassthrough()}
                | self.policy_analysis_prompt
                | self.llm
            )
            
            result = await chain.ainvoke({
                "policy_info": policy_info,
                "claim_context": claim_context
            })
            
            return result.content if hasattr(result, 'content') else str(result)
            
        except Exception as e:
            self.logger.error(f"Error analyzing policy for claim: {e}")
            return f"Error analyzing policy: {str(e)}"
    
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
                    analysis = await self.analyze_policy_for_claim(
                        claim_info['policy_number'],
                        f"Claim Type: {claim_info.get('claim_type', 'Unknown')}\n"
                        f"Description: {claim_info.get('description', 'No description')}"
                    )
                    relevant_policies.append({
                        "policy_number": claim_info['policy_number'],
                        "details": policy_details,
                        "analysis": analysis
                    })
            
            # Search by insured name if no policy number or as backup
            if claim_info.get('insured_name') and (not relevant_policies or len(relevant_policies) == 0):
                search_results = await self.search_policies(claim_info['insured_name'])
                
                # Parse search results and get details for top matches
                # This is a simplified implementation - in practice you'd parse the search results more carefully
                if "Policy:" in search_results:
                    lines = search_results.split('\n')
                    for line in lines:
                        if line.startswith('Policy:'):
                            policy_num = line.split('Policy:')[1].strip()
                            if policy_num != 'N/A':
                                policy_details = await self.get_policy_details(policy_num)
                                if "not found" not in policy_details.lower():
                                    analysis = await self.analyze_policy_for_claim(
                                        policy_num,
                                        f"Claim Type: {claim_info.get('claim_type', 'Unknown')}\n"
                                        f"Description: {claim_info.get('description', 'No description')}"
                                    )
                                    relevant_policies.append({
                                        "policy_number": policy_num,
                                        "details": policy_details,
                                        "analysis": analysis
                                    })
                                    break  # Just get the first relevant match for now
            
            return relevant_policies
            
        except Exception as e:
            self.logger.error(f"Error finding relevant policies: {e}")
            return []
    
    def get_available_tools(self) -> List[BaseTool]:
        """Get list of available tools for this agent"""
        return [self.policy_search_tool, self.policy_details_tool]