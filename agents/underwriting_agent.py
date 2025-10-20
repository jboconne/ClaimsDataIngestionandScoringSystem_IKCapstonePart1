#!/usr/bin/env python3
"""
Underwriting Agent using LangChain and MCP

This agent provides underwriting support by analyzing risk factors,
policy terms, and providing recommendations for claim settlements.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field

from langchain_core.tools import BaseTool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnablePassthrough


class UnderwritingAssessment(BaseModel):
    """Structured underwriting assessment"""
    risk_score: int = Field(description="Overall risk score (1-100)")
    risk_factors: List[str] = Field(description="Identified risk factors")
    coverage_recommendations: List[str] = Field(description="Coverage recommendations")
    premium_impact: str = Field(description="Expected impact on future premiums")
    settlement_recommendation: str = Field(description="Settlement approach recommendation")
    policy_modifications: List[str] = Field(description="Suggested policy modifications")
    renewal_considerations: List[str] = Field(description="Considerations for policy renewal")


class RiskAssessmentTool(BaseTool):
    """Tool for assessing risk factors in claims"""
    
    name: str = "risk_assessment"
    description: str = "Assess risk factors based on claim and policy information"
    mcp_client: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, mcp_client, **kwargs):
        super().__init__(mcp_client=mcp_client, **kwargs)
    
    def _run(self, assessment_data: str) -> str:
        """Assess risk factors synchronously"""
        return asyncio.run(self._arun(assessment_data))
    
    async def _arun(self, assessment_data: str) -> str:
        """Assess risk factors asynchronously"""
        try:
            # Call MCP server for risk assessment
            result = await self.mcp_client.call_tool(
                "risk_assessment",
                {"data": assessment_data}
            )
            
            if result and result.get('assessment'):
                assessment = result['assessment']
                
                return (
                    f"Risk Assessment Results:\n"
                    f"Overall Risk Score: {assessment.get('risk_score', 'Unknown')}/100\n"
                    f"Risk Level: {assessment.get('risk_level', 'Unknown')}\n"
                    f"\nKey Risk Factors:\n" +
                    "\n".join([f"  • {factor}" for factor in assessment.get('risk_factors', [])]) +
                    f"\n\nMitigation Recommendations:\n" +
                    "\n".join([f"  • {rec}" for rec in assessment.get('mitigation_recommendations', [])])
                )
            else:
                return "Risk assessment could not be completed."
                
        except Exception as e:
            self.logger.error(f"Error in risk assessment: {e}")
            return f"Error in risk assessment: {str(e)}"


class SettlementAnalysisTool(BaseTool):
    """Tool for analyzing settlement options and recommendations"""
    
    name: str = "settlement_analysis"
    description: str = "Analyze settlement options and provide recommendations"
    mcp_client: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, mcp_client, **kwargs):
        super().__init__(mcp_client=mcp_client, **kwargs)
    
    def _run(self, settlement_data: str) -> str:
        """Analyze settlement options synchronously"""
        return asyncio.run(self._arun(settlement_data))
    
    async def _arun(self, settlement_data: str) -> str:
        """Analyze settlement options asynchronously"""
        try:
            # Call MCP server for settlement analysis
            result = await self.mcp_client.call_tool(
                "settlement_analysis",
                {"data": settlement_data}
            )
            
            if result and result.get('analysis'):
                analysis = result['analysis']
                
                return (
                    f"Settlement Analysis:\n"
                    f"Recommended Settlement: ${analysis.get('recommended_amount', 0):,.2f}\n"
                    f"Settlement Range: ${analysis.get('min_settlement', 0):,.2f} - ${analysis.get('max_settlement', 0):,.2f}\n"
                    f"Confidence Level: {analysis.get('confidence', 'Unknown')}%\n"
                    f"Settlement Strategy: {analysis.get('strategy', 'Standard')}\n"
                    f"\nConsiderations:\n" +
                    "\n".join([f"  • {consideration}" for consideration in analysis.get('considerations', [])]) +
                    f"\n\nRisks:\n" +
                    "\n".join([f"  • {risk}" for risk in analysis.get('risks', [])])
                )
            else:
                return "Settlement analysis could not be completed."
                
        except Exception as e:
            self.logger.error(f"Error in settlement analysis: {e}")
            return f"Error in settlement analysis: {str(e)}"


class PolicyReviewTool(BaseTool):
    """Tool for reviewing policy terms and coverage in context of claims"""
    
    name: str = "policy_review"
    description: str = "Review policy terms and coverage applicability"
    mcp_client: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, mcp_client, **kwargs):
        super().__init__(mcp_client=mcp_client, **kwargs)
    
    def _run(self, review_data: str) -> str:
        """Review policy terms synchronously"""
        return asyncio.run(self._arun(review_data))
    
    async def _arun(self, review_data: str) -> str:
        """Review policy terms asynchronously"""
        try:
            # Call MCP server for policy review
            result = await self.mcp_client.call_tool(
                "policy_review",
                {"data": review_data}
            )
            
            if result and result.get('review'):
                review = result['review']
                
                return (
                    f"Policy Review Results:\n"
                    f"Coverage Applicable: {review.get('coverage_applicable', 'Unknown')}\n"
                    f"Coverage Percentage: {review.get('coverage_percentage', 0)}%\n"
                    f"Deductible Applicable: ${review.get('deductible_amount', 0):,.2f}\n"
                    f"\nCovered Perils:\n" +
                    "\n".join([f"  ✓ {peril}" for peril in review.get('covered_perils', [])]) +
                    f"\n\nExclusions:\n" +
                    "\n".join([f"  ✗ {exclusion}" for exclusion in review.get('exclusions', [])]) +
                    f"\n\nSpecial Conditions:\n" +
                    "\n".join([f"  • {condition}" for condition in review.get('special_conditions', [])])
                )
            else:
                return "Policy review could not be completed."
                
        except Exception as e:
            self.logger.error(f"Error in policy review: {e}")
            return f"Error in policy review: {str(e)}"


class UnderwritingAgent:
    """Agent for providing underwriting support and analysis"""
    
    def __init__(self, mcp_client, llm=None):
        """
        Initialize the Underwriting Agent
        
        Args:
            mcp_client: MCP client for accessing underwriting data
            llm: Language model for intelligent analysis
        """
        self.mcp_client = mcp_client
        self.llm = llm
        self.logger = logging.getLogger(__name__)
        
        # Initialize tools
        self.risk_assessment_tool = RiskAssessmentTool(mcp_client)
        self.settlement_analysis_tool = SettlementAnalysisTool(mcp_client)
        self.policy_review_tool = PolicyReviewTool(mcp_client)
        
        # Create prompt template for underwriting analysis
        self.underwriting_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a senior underwriter with extensive experience in property & casualty insurance.
            Analyze the provided information to make informed underwriting decisions and recommendations.
            
            Consider:
            1. Risk assessment and mitigation strategies
            2. Coverage adequacy and gaps
            3. Settlement recommendations and strategies
            4. Future underwriting considerations
            5. Policy modifications or renewals
            6. Financial impact and reserves
            
            Provide practical, actionable recommendations that align with company policies and industry best practices."""),
            ("human", """Claim and Policy Information:
{claim_policy_info}

Risk Assessment:
{risk_assessment}

Settlement Analysis:
{settlement_analysis}

Policy Review:
{policy_review}

Please provide a comprehensive underwriting assessment including:
1. Overall risk evaluation
2. Settlement strategy and recommendations
3. Coverage analysis and gaps
4. Future underwriting considerations
5. Policy modification recommendations
6. Impact on renewals and pricing
""")
        ])
    
    async def assess_risk(self, claim_policy_data: Dict[str, Any]) -> str:
        """Assess risk factors for a claim and policy combination"""
        assessment_data = f"""
        Claim Information: {claim_policy_data.get('claim_info', {})}
        Policy Information: {claim_policy_data.get('policy_info', {})}
        Loss History: {claim_policy_data.get('loss_history', [])}
        """
        return await self.risk_assessment_tool._arun(assessment_data)
    
    async def analyze_settlement(self, settlement_data: Dict[str, Any]) -> str:
        """Analyze settlement options and provide recommendations"""
        data_str = f"""
        Claim Amount: {settlement_data.get('claim_amount', 0)}
        Policy Limits: {settlement_data.get('policy_limits', {})}
        Deductibles: {settlement_data.get('deductibles', {})}
        Liability Factors: {settlement_data.get('liability_factors', [])}
        """
        return await self.settlement_analysis_tool._arun(data_str)
    
    async def review_policy_coverage(self, policy_claim_data: Dict[str, Any]) -> str:
        """Review policy coverage in the context of a claim"""
        review_data = f"""
        Policy Terms: {policy_claim_data.get('policy_terms', {})}
        Claim Details: {policy_claim_data.get('claim_details', {})}
        Coverage Types: {policy_claim_data.get('coverage_types', [])}
        """
        return await self.policy_review_tool._arun(review_data)
    
    async def comprehensive_underwriting_analysis(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive underwriting analysis
        
        Args:
            analysis_data: Dictionary containing claim, policy, and additional data
            
        Returns:
            Comprehensive underwriting assessment
        """
        try:
            self.logger.info("Performing comprehensive underwriting analysis")
            
            # Step 1: Risk Assessment
            risk_assessment = await self.assess_risk(analysis_data)
            
            # Step 2: Settlement Analysis
            settlement_analysis = await self.analyze_settlement(analysis_data)
            
            # Step 3: Policy Review
            policy_review = await self.review_policy_coverage(analysis_data)
            
            # Step 4: Comprehensive Analysis with LLM
            if self.llm:
                analysis_chain = (
                    {
                        "claim_policy_info": RunnablePassthrough(),
                        "risk_assessment": RunnablePassthrough(),
                        "settlement_analysis": RunnablePassthrough(),
                        "policy_review": RunnablePassthrough()
                    }
                    | self.underwriting_prompt
                    | self.llm
                )
                
                comprehensive_analysis = await analysis_chain.ainvoke({
                    "claim_policy_info": str(analysis_data),
                    "risk_assessment": risk_assessment,
                    "settlement_analysis": settlement_analysis,
                    "policy_review": policy_review
                })
                
                final_analysis = comprehensive_analysis.content if hasattr(comprehensive_analysis, 'content') else str(comprehensive_analysis)
            else:
                final_analysis = f"""
                Underwriting Analysis Summary:
                
                Risk Assessment:
                {risk_assessment}
                
                Settlement Analysis:
                {settlement_analysis}
                
                Policy Review:
                {policy_review}
                """
            
            return {
                "risk_assessment": risk_assessment,
                "settlement_analysis": settlement_analysis,
                "policy_review": policy_review,
                "comprehensive_analysis": final_analysis,
                "analysis_timestamp": datetime.now().isoformat(),
                "analysis_data": analysis_data
            }
            
        except Exception as e:
            self.logger.error(f"Error in underwriting analysis: {e}")
            return {
                "error": f"Error in underwriting analysis: {str(e)}",
                "analysis_timestamp": datetime.now().isoformat(),
                "analysis_data": analysis_data
            }
    
    async def evaluate_renewal(self, renewal_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate policy for renewal based on claims history
        
        Args:
            renewal_data: Dictionary containing renewal evaluation data
            
        Returns:
            Renewal evaluation and recommendations
        """
        try:
            # Assess current risk profile
            risk_assessment = await self.assess_risk(renewal_data)
            
            # Calculate impact on future premiums
            loss_ratio = renewal_data.get('loss_ratio', 0)
            claims_frequency = len(renewal_data.get('claims_history', []))
            
            renewal_recommendation = "RENEW"
            if loss_ratio > 100 or claims_frequency > 3:
                renewal_recommendation = "RENEW_WITH_MODIFICATIONS"
            if loss_ratio > 150 or claims_frequency > 5:
                renewal_recommendation = "NON_RENEW"
            
            return {
                "renewal_recommendation": renewal_recommendation,
                "risk_assessment": risk_assessment,
                "loss_ratio": loss_ratio,
                "claims_frequency": claims_frequency,
                "recommended_modifications": self._get_renewal_modifications(loss_ratio, claims_frequency),
                "evaluation_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in renewal evaluation: {e}")
            return {
                "error": f"Error in renewal evaluation: {str(e)}",
                "evaluation_timestamp": datetime.now().isoformat()
            }
    
    def _get_renewal_modifications(self, loss_ratio: float, claims_frequency: int) -> List[str]:
        """Get recommended modifications for policy renewal"""
        modifications = []
        
        if loss_ratio > 80:
            modifications.append("Increase deductibles by 25-50%")
            modifications.append("Consider premium increase of 10-25%")
        
        if claims_frequency > 2:
            modifications.append("Add claims frequency monitoring")
            modifications.append("Require risk management program")
        
        if loss_ratio > 120:
            modifications.append("Reduce coverage limits")
            modifications.append("Add additional exclusions")
        
        return modifications
    
    def get_available_tools(self) -> List[BaseTool]:
        """Get list of available tools for this agent"""
        return [
            self.risk_assessment_tool,
            self.settlement_analysis_tool,
            self.policy_review_tool
        ]