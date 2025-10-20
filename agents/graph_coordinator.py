#!/usr/bin/env python3
"""
Agent Coordinator using LangGraph

This module coordinates multiple agents using LangGraph to create
a comprehensive claims processing workflow.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Annotated
from datetime import datetime
from enum import Enum

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel, Field


class ProcessingState(str, Enum):
    """States in the claims processing workflow"""
    START = "start"
    EXTRACT_CLAIM = "extract_claim"
    RETRIEVE_POLICY = "retrieve_policy"
    PROCESS_CLAIM = "process_claim"
    UNDERWRITING_ANALYSIS = "underwriting_analysis"
    FINAL_REVIEW = "final_review"
    COMPLETE = "complete"
    ERROR = "error"


class ClaimsWorkflowState(BaseModel):
    """State object for the claims processing workflow"""
    
    # Input data
    input_files: List[str] = Field(default_factory=list, description="Input files to process")
    claim_data: Dict[str, Any] = Field(default_factory=dict, description="Extracted claim data")
    
    # Processing results
    extracted_text: str = Field(default="", description="Extracted text from documents")
    policy_information: List[Dict[str, Any]] = Field(default_factory=list, description="Retrieved policy information")
    claims_assessment: Dict[str, Any] = Field(default_factory=dict, description="Claims processing results")
    underwriting_analysis: Dict[str, Any] = Field(default_factory=dict, description="Underwriting analysis results")
    
    # Workflow control
    current_state: ProcessingState = Field(default=ProcessingState.START, description="Current workflow state")
    next_action: str = Field(default="", description="Next action to take")
    errors: List[str] = Field(default_factory=list, description="Processing errors")
    
    # Final results
    final_recommendation: str = Field(default="", description="Final processing recommendation")
    processing_summary: Dict[str, Any] = Field(default_factory=dict, description="Summary of all processing")
    
    # Metadata
    processing_start_time: str = Field(default_factory=lambda: datetime.now().isoformat())
    processing_end_time: Optional[str] = None
    workflow_id: str = Field(default_factory=lambda: f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}")


class AgentCoordinator:
    """Coordinates multiple agents using LangGraph for claims processing"""
    
    def __init__(self, 
                 policy_agent, 
                 claims_agent, 
                 underwriting_agent,
                 text_extractor=None,
                 llm=None):
        """
        Initialize the Agent Coordinator
        
        Args:
            policy_agent: Policy retrieval agent
            claims_agent: Claims processing agent
            underwriting_agent: Underwriting analysis agent
            text_extractor: Text extraction system
            llm: Language model for coordination
        """
        self.policy_agent = policy_agent
        self.claims_agent = claims_agent
        self.underwriting_agent = underwriting_agent
        self.text_extractor = text_extractor
        self.llm = llm
        self.logger = logging.getLogger(__name__)
        
        # Create the workflow graph
        self.graph = self._create_workflow_graph()
        
        # Memory for state persistence
        self.memory = MemorySaver()
        
        # Compiled graph with memory
        self.compiled_graph = self.graph.compile(checkpointer=self.memory)
    
    def _create_workflow_graph(self) -> StateGraph:
        """Create the LangGraph workflow for claims processing"""
        
        # Define the state schema
        workflow = StateGraph(ClaimsWorkflowState)
        
        # Add nodes for each processing step
        workflow.add_node("extract_claim", self._extract_claim_node)
        workflow.add_node("retrieve_policy", self._retrieve_policy_node)
        workflow.add_node("process_claim", self._process_claim_node)
        workflow.add_node("underwriting_analysis", self._underwriting_analysis_node)
        workflow.add_node("final_review", self._final_review_node)
        
        # Define the workflow edges
        workflow.set_entry_point("extract_claim")
        
        workflow.add_edge("extract_claim", "retrieve_policy")
        workflow.add_edge("retrieve_policy", "process_claim")
        workflow.add_edge("process_claim", "underwriting_analysis")
        workflow.add_edge("underwriting_analysis", "final_review")
        workflow.add_edge("final_review", END)
        
        return workflow
    
    async def _extract_claim_node(self, state: ClaimsWorkflowState) -> Dict[str, Any]:
        """Node for extracting claim information from documents"""
        try:
            self.logger.info("Extracting claim information from documents")
            
            extracted_texts = []
            
            # Extract text from all input files
            for file_path in state.input_files:
                if self.text_extractor:
                    try:
                        text = self.text_extractor.extract_text_from_file(file_path)
                        if text:
                            extracted_texts.append(f"File: {file_path}\n{text}")
                    except Exception as e:
                        self.logger.error(f"Error extracting from {file_path}: {e}")
                        state.errors.append(f"Extraction error for {file_path}: {str(e)}")
            
            # Combine all extracted text
            combined_text = "\n\n---\n\n".join(extracted_texts)
            
            # Extract structured claim data (simplified - would use LLM in practice)
            claim_data = self._parse_claim_data(combined_text)
            
            return {
                "extracted_text": combined_text,
                "claim_data": claim_data,
                "current_state": ProcessingState.RETRIEVE_POLICY,
                "next_action": "retrieve_policy"
            }
            
        except Exception as e:
            self.logger.error(f"Error in claim extraction: {e}")
            return {
                "errors": state.errors + [f"Claim extraction error: {str(e)}"],
                "current_state": ProcessingState.ERROR
            }
    
    async def _retrieve_policy_node(self, state: ClaimsWorkflowState) -> Dict[str, Any]:
        """Node for retrieving relevant policy information"""
        try:
            self.logger.info("Retrieving policy information")
            
            # Get relevant policies using the policy agent
            relevant_policies = await self.policy_agent.find_relevant_policies(state.claim_data)
            
            return {
                "policy_information": relevant_policies,
                "current_state": ProcessingState.PROCESS_CLAIM,
                "next_action": "process_claim"
            }
            
        except Exception as e:
            self.logger.error(f"Error in policy retrieval: {e}")
            return {
                "errors": state.errors + [f"Policy retrieval error: {str(e)}"],
                "current_state": ProcessingState.ERROR
            }
    
    async def _process_claim_node(self, state: ClaimsWorkflowState) -> Dict[str, Any]:
        """Node for processing the claim with AI analysis"""
        try:
            self.logger.info("Processing claim with AI analysis")
            
            # Process the claim using the claims agent
            claims_assessment = await self.claims_agent.process_claim(state.claim_data)
            
            return {
                "claims_assessment": claims_assessment,
                "current_state": ProcessingState.UNDERWRITING_ANALYSIS,
                "next_action": "underwriting_analysis"
            }
            
        except Exception as e:
            self.logger.error(f"Error in claim processing: {e}")
            return {
                "errors": state.errors + [f"Claim processing error: {str(e)}"],
                "current_state": ProcessingState.ERROR
            }
    
    async def _underwriting_analysis_node(self, state: ClaimsWorkflowState) -> Dict[str, Any]:
        """Node for performing underwriting analysis"""
        try:
            self.logger.info("Performing underwriting analysis")
            
            # Prepare data for underwriting analysis
            analysis_data = {
                "claim_info": state.claim_data,
                "policy_info": state.policy_information,
                "claims_assessment": state.claims_assessment
            }
            
            # Perform underwriting analysis
            underwriting_analysis = await self.underwriting_agent.comprehensive_underwriting_analysis(analysis_data)
            
            return {
                "underwriting_analysis": underwriting_analysis,
                "current_state": ProcessingState.FINAL_REVIEW,
                "next_action": "final_review"
            }
            
        except Exception as e:
            self.logger.error(f"Error in underwriting analysis: {e}")
            return {
                "errors": state.errors + [f"Underwriting analysis error: {str(e)}"],
                "current_state": ProcessingState.ERROR
            }
    
    async def _final_review_node(self, state: ClaimsWorkflowState) -> Dict[str, Any]:
        """Node for final review and recommendations"""
        try:
            self.logger.info("Performing final review and generating recommendations")
            
            # Create comprehensive summary
            processing_summary = {
                "workflow_id": state.workflow_id,
                "processing_duration": self._calculate_duration(state.processing_start_time),
                "files_processed": len(state.input_files),
                "policies_found": len(state.policy_information),
                "errors_encountered": len(state.errors),
                "claim_data": state.claim_data,
                "policy_information": state.policy_information,
                "claims_assessment": state.claims_assessment,
                "underwriting_analysis": state.underwriting_analysis
            }
            
            # Generate final recommendation
            final_recommendation = self._generate_final_recommendation(state)
            
            return {
                "final_recommendation": final_recommendation,
                "processing_summary": processing_summary,
                "current_state": ProcessingState.COMPLETE,
                "processing_end_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in final review: {e}")
            return {
                "errors": state.errors + [f"Final review error: {str(e)}"],
                "current_state": ProcessingState.ERROR
            }
    
    def _parse_claim_data(self, extracted_text: str) -> Dict[str, Any]:
        """Parse claim data from extracted text (simplified implementation)"""
        # This is a simplified implementation - in practice, you'd use the LLM
        # to intelligently extract structured data from the text
        
        claim_data = {
            "claim_type": "Unknown",
            "claimant_name": "Unknown",
            "loss_description": extracted_text[:500] if extracted_text else "No description available",
            "loss_date": "Unknown",
            "policy_number": "Unknown",
            "insured_name": "Unknown"
        }
        
        # Simple keyword-based extraction (would be replaced with LLM)
        text_lower = extracted_text.lower()
        
        if "property damage" in text_lower or "building damage" in text_lower:
            claim_data["claim_type"] = "Property Damage"
        elif "liability" in text_lower or "bodily injury" in text_lower:
            claim_data["claim_type"] = "General Liability"
        elif "auto" in text_lower or "vehicle" in text_lower:
            claim_data["claim_type"] = "Auto"
        
        return claim_data
    
    def _calculate_duration(self, start_time: str) -> str:
        """Calculate processing duration"""
        try:
            start = datetime.fromisoformat(start_time)
            end = datetime.now()
            duration = end - start
            return f"{duration.total_seconds():.2f} seconds"
        except:
            return "Unknown"
    
    def _generate_final_recommendation(self, state: ClaimsWorkflowState) -> str:
        """Generate final processing recommendation"""
        recommendations = []
        
        # Check for errors
        if state.errors:
            recommendations.append("⚠️  Processing completed with errors - review error log")
        
        # Check claims assessment
        if state.claims_assessment.get("fraud_analysis"):
            fraud_info = state.claims_assessment["fraud_analysis"]
            if "HIGH" in fraud_info:
                recommendations.append("🚨 HIGH fraud risk detected - recommend detailed investigation")
            elif "MEDIUM" in fraud_info:
                recommendations.append("⚠️  MEDIUM fraud risk - recommend additional verification")
        
        # Check underwriting analysis
        if state.underwriting_analysis.get("settlement_analysis"):
            recommendations.append("💰 Settlement analysis completed - review recommendations")
        
        # Default recommendation
        if not recommendations:
            recommendations.append("✅ Standard processing completed - proceed with normal claim handling")
        
        return "\n".join(recommendations)
    
    async def process_claims_workflow(self, 
                                   input_files: List[str], 
                                   workflow_config: Optional[Dict[str, Any]] = None,
                                   request_id: str = None) -> Dict[str, Any]:
        """
        Execute the complete claims processing workflow
        
        Args:
            input_files: List of file paths to process
            workflow_config: Optional configuration for the workflow
            request_id: Optional request ID for tracking
            
        Returns:
            Formatted complete workflow results
        """
        start_time = datetime.now()
        workflow_steps = []
        
        try:
            self.logger.info(f"Starting claims workflow for {len(input_files)} files")
            
            # Import formatters
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from lib.result_formatters import ResultFormatter, ResultStatus, ProcessingStep, WorkflowStepResult
            
            # Create initial state
            initial_state = ClaimsWorkflowState(
                input_files=input_files,
                current_state=ProcessingState.START
            )
            
            # Run the workflow
            config = RunnableConfig(
                configurable={"thread_id": initial_state.workflow_id}
            )
            
            # Execute the workflow graph
            final_state = await self.compiled_graph.ainvoke(
                initial_state.dict(),
                config=config
            )
            
            # Calculate processing time
            total_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Create workflow steps based on the execution
            workflow_steps.extend([
                WorkflowStepResult(
                    step_name="Extract Claims",
                    step_type=ProcessingStep.CLAIMS_PROCESSING,
                    status=ResultStatus.SUCCESS if not final_state.get('errors') else ResultStatus.ERROR,
                    input_data={"files": input_files},
                    output_data={"extracted_text": final_state.get('extracted_text', '')},
                    processing_time_ms=total_time * 0.2
                ),
                WorkflowStepResult(
                    step_name="Retrieve Policies",
                    step_type=ProcessingStep.POLICY_RETRIEVAL,
                    status=ResultStatus.SUCCESS if final_state.get('policy_information') else ResultStatus.WARNING,
                    input_data={"claim_data": final_state.get('claim_data', {})},
                    output_data={"policies": final_state.get('policy_information', [])},
                    processing_time_ms=total_time * 0.3
                ),
                WorkflowStepResult(
                    step_name="Process Claims",
                    step_type=ProcessingStep.CLAIMS_PROCESSING,
                    status=ResultStatus.SUCCESS if final_state.get('claims_assessment') else ResultStatus.WARNING,
                    input_data={"claim_data": final_state.get('claim_data', {})},
                    output_data=final_state.get('claims_assessment', {}),
                    processing_time_ms=total_time * 0.3
                ),
                WorkflowStepResult(
                    step_name="Underwriting Analysis",
                    step_type=ProcessingStep.UNDERWRITING_ANALYSIS,
                    status=ResultStatus.SUCCESS if final_state.get('underwriting_analysis') else ResultStatus.WARNING,
                    input_data={"claims_assessment": final_state.get('claims_assessment', {})},
                    output_data=final_state.get('underwriting_analysis', {}),
                    processing_time_ms=total_time * 0.2
                )
            ])
            
            # Create formatted workflow result
            workflow_status = ResultStatus.SUCCESS
            if final_state.get('errors'):
                workflow_status = ResultStatus.ERROR
            elif final_state.get('current_state') != ProcessingState.COMPLETE:
                workflow_status = ResultStatus.PARTIAL
            
            formatted_result = ResultFormatter.format_workflow_result(
                workflow_id=initial_state.workflow_id,
                workflow_type="ClaimsProcessingWorkflow",
                steps=workflow_steps,
                final_output=final_state,
                total_processing_time_ms=total_time,
                status=workflow_status,
                summary={
                    "files_processed": len(input_files),
                    "policies_found": len(final_state.get('policy_information', [])),
                    "final_state": final_state.get('current_state', 'Unknown'),
                    "recommendation": final_state.get('final_recommendation', 'No recommendation generated')
                },
                metadata={"request_id": request_id}
            )
            
            self.logger.info(f"Workflow completed: {final_state.get('current_state', 'Unknown')}")
            
            return formatted_result.to_dict()
            
        except Exception as e:
            self.logger.error(f"Error in workflow execution: {e}")
            total_time = (datetime.now() - start_time).total_seconds() * 1000
            
            from lib.result_formatters import ResultFormatter, ResultStatus
            error_result = ResultFormatter.format_workflow_result(
                workflow_id=f"workflow_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                workflow_type="ClaimsProcessingWorkflow",
                steps=workflow_steps,
                final_output={},
                total_processing_time_ms=total_time,
                status=ResultStatus.ERROR,
                error=e,
                metadata={"request_id": request_id}
            )
            return error_result.to_dict()
    
    async def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """Get the status of a running workflow"""
        try:
            config = RunnableConfig(
                configurable={"thread_id": workflow_id}
            )
            
            # Get current state from memory
            state = await self.compiled_graph.aget_state(config)
            
            return {
                "workflow_id": workflow_id,
                "current_state": state.values.get("current_state", "Unknown"),
                "next_action": state.values.get("next_action", "Unknown"),
                "errors": state.values.get("errors", []),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting workflow status: {e}")
            return {
                "error": f"Error getting workflow status: {str(e)}",
                "workflow_id": workflow_id
            }
    
    def get_workflow_graph_visualization(self) -> str:
        """Get a text representation of the workflow graph"""
        return """
Claims Processing Workflow:

┌─────────────────┐
│  Extract Claim  │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Retrieve Policy │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Process Claim   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Underwriting    │
│ Analysis        │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Final Review    │
└─────────┬───────┘
          │
          ▼
     [ END ]

Each node represents an AI agent performing specialized analysis.
The workflow maintains state and can handle errors gracefully.
"""