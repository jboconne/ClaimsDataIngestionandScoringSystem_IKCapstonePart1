#!/usr/bin/env python3
"""
Claims Processing Agent using LangChain and MCP

This agent processes claims using the enhanced text extraction capabilities
combined with policy information from the Policy Retrieval Agent.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pydantic import BaseModel, Field

from langchain_core.tools import BaseTool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnablePassthrough


class ClaimAssessment(BaseModel):
    """Structured claim assessment"""
    claim_number: str = Field(description="Claim identification number")
    policy_number: str = Field(description="Associated policy number")
    claim_type: str = Field(description="Type of claim (e.g., Property Damage, Liability)")
    loss_date: str = Field(description="Date of loss")
    reported_date: str = Field(description="Date claim was reported")
    claimant_name: str = Field(description="Name of the claimant")
    loss_description: str = Field(description="Description of the loss")
    estimated_loss_amount: float = Field(description="Estimated loss amount")
    coverage_assessment: str = Field(description="Assessment of coverage applicability")
    recommended_reserves: float = Field(description="Recommended reserve amount")
    next_steps: List[str] = Field(description="Recommended next steps for claim handling")
    priority_level: str = Field(description="Claim priority (High, Medium, Low)")
    red_flags: List[str] = Field(description="Any potential red flags or concerns")


class ClaimExtractionTool(BaseTool):
    """Tool for extracting claim information from documents"""
    
    name: str = "claim_extraction"
    description: str = "Extract claim information from processed text documents"
    text_extractor: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, text_extractor, **kwargs):
        super().__init__(text_extractor=text_extractor, **kwargs)
    
    def _run(self, file_path: str) -> str:
        """Extract claim information from a file synchronously"""
        return asyncio.run(self._arun(file_path))
    
    async def _arun(self, file_path: str) -> str:
        """Extract claim information from a file asynchronously"""
        try:
            # Use the existing text extraction capabilities
            extracted_text = self.text_extractor.extract_text_from_file(file_path)
            
            if extracted_text:
                return f"Extracted text from {file_path}:\n{extracted_text}"
            else:
                return f"No text could be extracted from {file_path}"
                
        except Exception as e:
            self.logger.error(f"Error extracting claim information: {e}")
            return f"Error extracting claim information: {str(e)}"


class LossEstimationTool(BaseTool):
    """Tool for estimating loss amounts based on claim details"""
    
    name: str = "loss_estimation"
    description: str = "Estimate loss amounts based on claim details and industry standards"
    mcp_client: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, mcp_client, **kwargs):
        super().__init__(mcp_client=mcp_client, **kwargs)
    
    def _run(self, claim_details: str) -> str:
        """Estimate loss amount synchronously"""
        return asyncio.run(self._arun(claim_details))
    
    async def _arun(self, claim_details: str) -> str:
        """Estimate loss amount asynchronously"""
        try:
            # Call MCP server for loss estimation
            result = await self.mcp_client.call_tool(
                "loss_estimation",
                {"claim_details": claim_details}
            )
            
            if result and result.get('estimation'):
                estimation = result['estimation']
                return (
                    f"Loss Estimation Analysis:\n"
                    f"Estimated Amount: ${estimation.get('estimated_amount', 0):,.2f}\n"
                    f"Confidence Level: {estimation.get('confidence_level', 'Unknown')}%\n"
                    f"Basis: {estimation.get('estimation_basis', 'Not specified')}\n"
                    f"Range: ${estimation.get('low_estimate', 0):,.2f} - ${estimation.get('high_estimate', 0):,.2f}\n"
                    f"Factors: {', '.join(estimation.get('factors', []))}"
                )
            else:
                return "Unable to estimate loss amount with provided information."
                
        except Exception as e:
            self.logger.error(f"Error estimating loss: {e}")
            return f"Error estimating loss: {str(e)}"


class FraudDetectionTool(BaseTool):
    """Tool for detecting potential fraud indicators"""
    
    name: str = "fraud_detection"
    description: str = "Analyze claim for potential fraud indicators"
    mcp_client: Any = Field(default=None, exclude=True)
    logger: Any = Field(default_factory=lambda: logging.getLogger(__name__), exclude=True)
    
    def __init__(self, mcp_client, **kwargs):
        super().__init__(mcp_client=mcp_client, **kwargs)
    
    def _run(self, claim_data: str) -> str:
        """Analyze fraud indicators synchronously"""
        return asyncio.run(self._arun(claim_data))
    
    async def _arun(self, claim_data: str) -> str:
        """Analyze fraud indicators asynchronously"""
        try:
            # Call MCP server for fraud analysis
            result = await self.mcp_client.call_tool(
                "fraud_analysis",
                {"claim_data": claim_data}
            )
            
            if result and result.get('analysis'):
                analysis = result['analysis']
                
                fraud_score = analysis.get('fraud_score', 0)
                risk_level = "LOW" if fraud_score < 30 else "MEDIUM" if fraud_score < 70 else "HIGH"
                
                return (
                    f"Fraud Analysis Results:\n"
                    f"Risk Level: {risk_level}\n"
                    f"Fraud Score: {fraud_score}/100\n"
                    f"Red Flags Detected: {len(analysis.get('red_flags', []))}\n"
                    f"Key Indicators:\n" +
                    "\n".join([f"  • {flag}" for flag in analysis.get('red_flags', [])]) +
                    f"\nRecommendations:\n" +
                    "\n".join([f"  • {rec}" for rec in analysis.get('recommendations', [])])
                )
            else:
                return "Fraud analysis could not be completed."
                
        except Exception as e:
            self.logger.error(f"Error in fraud detection: {e}")
            return f"Error in fraud detection: {str(e)}"


class ClaimsProcessingAgent:
    """Agent for processing insurance claims with AI assistance"""
    
    def __init__(self, text_extractor, mcp_client, policy_agent, llm=None):
        """
        Initialize the Claims Processing Agent
        
        Args:
            text_extractor: Text extraction system from base project
            mcp_client: MCP client for accessing external data
            policy_agent: Policy retrieval agent instance
            llm: Language model for intelligent processing
        """
        self.text_extractor = text_extractor
        self.mcp_client = mcp_client
        self.policy_agent = policy_agent
        self.llm = llm
        self.logger = logging.getLogger(__name__)
        
        # Initialize tools
        self.claim_extraction_tool = ClaimExtractionTool(text_extractor)
        self.loss_estimation_tool = LossEstimationTool(mcp_client)
        self.fraud_detection_tool = FraudDetectionTool(mcp_client)
        
        # Create prompt template for claim analysis
        self.claim_analysis_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert insurance claims adjuster with extensive experience in property & casualty insurance.
            Analyze the provided claim information along with policy details to provide a comprehensive assessment.
            
            Focus on:
            1. Coverage determination and applicability
            2. Loss evaluation and reserve recommendations  
            3. Claim handling priorities and next steps
            4. Any potential issues or red flags
            5. Compliance with policy terms and conditions
            
            Provide actionable recommendations that claims adjusters can implement immediately."""),
            ("human", """Claim Information:
{claim_info}

Policy Information:
{policy_info}

Loss Estimation:
{loss_estimation}

Fraud Analysis:
{fraud_analysis}

Please provide a comprehensive claim assessment including:
1. Coverage analysis and determination
2. Recommended reserve amount
3. Priority level and handling approach
4. Next steps for claim processing
5. Any concerns or red flags to investigate
""")
        ])
        
        # Set up output parser
        self.output_parser = PydanticOutputParser(pydantic_object=ClaimAssessment)
    
    async def extract_claim_from_document(self, file_path: str) -> str:
        """Extract claim information from a document"""
        return await self.claim_extraction_tool._arun(file_path)
    
    async def estimate_loss(self, claim_details: str) -> str:
        """Estimate loss amount for a claim"""
        return await self.loss_estimation_tool._arun(claim_details)
    
    async def analyze_fraud_risk(self, claim_data: str) -> str:
        """Analyze potential fraud indicators in a claim"""
        return await self.fraud_detection_tool._arun(claim_data)
    
    async def process_claim(self, claim_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a complete claim with policy lookup and analysis
        
        Args:
            claim_info: Dictionary containing claim details
            
        Returns:
            Comprehensive claim assessment
        """
        try:
            self.logger.info(f"Processing claim for {claim_info.get('claimant_name', 'Unknown')}")
            
            # Step 1: Get relevant policy information
            relevant_policies = await self.policy_agent.find_relevant_policies(claim_info)
            
            policy_info = "No relevant policies found."
            if relevant_policies:
                policy_info = "\n\n".join([
                    f"Policy {p['policy_number']}:\n{p['details']}\n\nAnalysis:\n{p['analysis']}"
                    for p in relevant_policies
                ])
            
            # Step 2: Estimate loss if details provided
            loss_estimation = "Loss estimation not available."
            if claim_info.get('loss_description'):
                loss_estimation = await self.estimate_loss(
                    f"Claim Type: {claim_info.get('claim_type', 'Unknown')}\n"
                    f"Description: {claim_info['loss_description']}\n"
                    f"Date of Loss: {claim_info.get('loss_date', 'Unknown')}"
                )
            
            # Step 3: Fraud analysis
            fraud_analysis = await self.analyze_fraud_risk(str(claim_info))
            
            # Step 4: Comprehensive analysis if LLM available
            if self.llm:
                analysis_chain = (
                    {
                        "claim_info": RunnablePassthrough(),
                        "policy_info": RunnablePassthrough(),
                        "loss_estimation": RunnablePassthrough(),
                        "fraud_analysis": RunnablePassthrough()
                    }
                    | self.claim_analysis_prompt
                    | self.llm
                )
                
                comprehensive_analysis = await analysis_chain.ainvoke({
                    "claim_info": str(claim_info),
                    "policy_info": policy_info,
                    "loss_estimation": loss_estimation,
                    "fraud_analysis": fraud_analysis
                })
                
                analysis_result = comprehensive_analysis.content if hasattr(comprehensive_analysis, 'content') else str(comprehensive_analysis)
            else:
                analysis_result = f"""
                Claim Processing Summary:
                
                Claim Details: {claim_info}
                
                Policy Information:
                {policy_info}
                
                Loss Estimation:
                {loss_estimation}
                
                Fraud Analysis:
                {fraud_analysis}
                """
            
            return {
                "claim_info": claim_info,
                "policy_analysis": policy_info,
                "loss_estimation": loss_estimation,
                "fraud_analysis": fraud_analysis,
                "comprehensive_analysis": analysis_result,
                "processing_timestamp": datetime.now().isoformat(),
                "relevant_policies": relevant_policies
            }
            
        except Exception as e:
            self.logger.error(f"Error processing claim: {e}")
            return {
                "error": f"Error processing claim: {str(e)}",
                "claim_info": claim_info,
                "processing_timestamp": datetime.now().isoformat()
            }
    
    async def batch_process_claims(self, claims_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process multiple claims in batch
        
        Args:
            claims_list: List of claim dictionaries
            
        Returns:
            List of processed claim assessments
        """
        results = []
        
        for claim in claims_list:
            try:
                result = await self.process_claim(claim)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error processing claim in batch: {e}")
                results.append({
                    "error": f"Error processing claim: {str(e)}",
                    "claim_info": claim,
                    "processing_timestamp": datetime.now().isoformat()
                })
        
        return results
    
    def get_available_tools(self) -> List[BaseTool]:
        """Get list of available tools for this agent"""
        return [
            self.claim_extraction_tool,
            self.loss_estimation_tool,
            self.fraud_detection_tool
        ]