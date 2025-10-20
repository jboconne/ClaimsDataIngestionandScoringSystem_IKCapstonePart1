#!/usr/bin/env python3
"""
Result Formatters Module
Provides standardized result object structures for Search, AI Agents, and Workflow functions

Author: LLM Claims Processing Team
Version: 1.0
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from enum import Enum


class ResultStatus(str, Enum):
    """Status values for result objects"""
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"
    PARTIAL = "partial"


class ProcessingStep(str, Enum):
    """Processing step identifiers"""
    SEARCH = "search"
    POLICY_RETRIEVAL = "policy_retrieval"
    CLAIMS_PROCESSING = "claims_processing"
    UNDERWRITING_ANALYSIS = "underwriting_analysis"
    WORKFLOW_COORDINATION = "workflow_coordination"
    FRAUD_DETECTION = "fraud_detection"
    LOSS_ESTIMATION = "loss_estimation"


@dataclass
class ResultMetadata:
    """Metadata for result objects"""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    processing_time_ms: float = 0.0
    request_id: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None


@dataclass
class ErrorInfo:
    """Error information structure"""
    code: str
    message: str
    details: Optional[str] = None
    stack_trace: Optional[str] = None


@dataclass
class SearchResultFormatted:
    """Formatted search result object"""
    status: ResultStatus
    query: str
    search_type: str
    total_results: int
    results_returned: int
    search_time_ms: float
    results: List[Dict[str, Any]] = field(default_factory=list)
    filters_applied: Dict[str, Any] = field(default_factory=dict)
    metadata: ResultMetadata = field(default_factory=ResultMetadata)
    error: Optional[ErrorInfo] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = {
            "status": self.status.value,
            "query": self.query,
            "search_type": self.search_type,
            "total_results": self.total_results,
            "results_returned": self.results_returned,
            "search_time_ms": self.search_time_ms,
            "results": self.results,
            "filters_applied": self.filters_applied,
            "metadata": {
                "timestamp": self.metadata.timestamp,
                "processing_time_ms": self.metadata.processing_time_ms,
                "request_id": self.metadata.request_id,
                "user_id": self.metadata.user_id,
                "session_id": self.metadata.session_id
            }
        }
        
        if self.error:
            result["error"] = {
                "code": self.error.code,
                "message": self.error.message,
                "details": self.error.details,
                "stack_trace": self.error.stack_trace
            }
        
        return result


@dataclass
class AgentResultFormatted:
    """Formatted AI agent result object"""
    status: ResultStatus
    agent_type: str
    processing_step: ProcessingStep
    input_data: Dict[str, Any]
    output_data: Dict[str, Any] = field(default_factory=dict)
    confidence_score: Optional[float] = None
    recommendations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: ResultMetadata = field(default_factory=ResultMetadata)
    error: Optional[ErrorInfo] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = {
            "status": self.status.value,
            "agent_type": self.agent_type,
            "processing_step": self.processing_step.value,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "confidence_score": self.confidence_score,
            "recommendations": self.recommendations,
            "warnings": self.warnings,
            "metadata": {
                "timestamp": self.metadata.timestamp,
                "processing_time_ms": self.metadata.processing_time_ms,
                "request_id": self.metadata.request_id,
                "user_id": self.metadata.user_id,
                "session_id": self.metadata.session_id
            }
        }
        
        if self.error:
            result["error"] = {
                "code": self.error.code,
                "message": self.error.message,
                "details": self.error.details,
                "stack_trace": self.error.stack_trace
            }
            
        return result


@dataclass 
class WorkflowStepResult:
    """Individual workflow step result"""
    step_name: str
    step_type: ProcessingStep
    status: ResultStatus
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    processing_time_ms: float
    error: Optional[ErrorInfo] = None


@dataclass
class WorkflowResultFormatted:
    """Formatted workflow result object"""
    status: ResultStatus
    workflow_id: str
    workflow_type: str
    total_steps: int
    completed_steps: int
    failed_steps: int
    total_processing_time_ms: float
    steps: List[WorkflowStepResult] = field(default_factory=list)
    final_output: Dict[str, Any] = field(default_factory=dict)
    summary: Dict[str, Any] = field(default_factory=dict)
    metadata: ResultMetadata = field(default_factory=ResultMetadata)
    error: Optional[ErrorInfo] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = {
            "status": self.status.value,
            "workflow_id": self.workflow_id,
            "workflow_type": self.workflow_type,
            "total_steps": self.total_steps,
            "completed_steps": self.completed_steps,
            "failed_steps": self.failed_steps,
            "total_processing_time_ms": self.total_processing_time_ms,
            "steps": [
                {
                    "step_name": step.step_name,
                    "step_type": step.step_type.value,
                    "status": step.status.value,
                    "input_data": step.input_data,
                    "output_data": step.output_data,
                    "processing_time_ms": step.processing_time_ms,
                    "error": {
                        "code": step.error.code,
                        "message": step.error.message,
                        "details": step.error.details,
                        "stack_trace": step.error.stack_trace
                    } if step.error else None
                }
                for step in self.steps
            ],
            "final_output": self.final_output,
            "summary": self.summary,
            "metadata": {
                "timestamp": self.metadata.timestamp,
                "processing_time_ms": self.metadata.processing_time_ms,
                "request_id": self.metadata.request_id,
                "user_id": self.metadata.user_id,
                "session_id": self.metadata.session_id
            }
        }
        
        if self.error:
            result["error"] = {
                "code": self.error.code,
                "message": self.error.message,
                "details": self.error.details,
                "stack_trace": self.error.stack_trace
            }
            
        return result


class ResultFormatter:
    """Utility class for formatting results"""
    
    @staticmethod
    def format_search_result(
        query: str,
        search_type: str,
        results: List[Dict[str, Any]],
        search_time_ms: float,
        status: ResultStatus = ResultStatus.SUCCESS,
        filters: Optional[Dict[str, Any]] = None,
        error: Optional[Exception] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> SearchResultFormatted:
        """Format search results"""
        
        formatted_metadata = ResultMetadata()
        if metadata:
            formatted_metadata.request_id = metadata.get('request_id')
            formatted_metadata.user_id = metadata.get('user_id')
            formatted_metadata.session_id = metadata.get('session_id')
            formatted_metadata.processing_time_ms = search_time_ms
        
        error_info = None
        if error:
            error_info = ErrorInfo(
                code="SEARCH_ERROR",
                message=str(error),
                details=type(error).__name__
            )
        
        return SearchResultFormatted(
            status=status,
            query=query,
            search_type=search_type,
            total_results=len(results),
            results_returned=len(results),
            search_time_ms=search_time_ms,
            results=results,
            filters_applied=filters or {},
            metadata=formatted_metadata,
            error=error_info
        )
    
    @staticmethod
    def format_agent_result(
        agent_type: str,
        processing_step: ProcessingStep,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        status: ResultStatus = ResultStatus.SUCCESS,
        confidence_score: Optional[float] = None,
        recommendations: Optional[List[str]] = None,
        warnings: Optional[List[str]] = None,
        processing_time_ms: float = 0.0,
        error: Optional[Exception] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AgentResultFormatted:
        """Format agent results"""
        
        formatted_metadata = ResultMetadata()
        if metadata:
            formatted_metadata.request_id = metadata.get('request_id')
            formatted_metadata.user_id = metadata.get('user_id')
            formatted_metadata.session_id = metadata.get('session_id')
        formatted_metadata.processing_time_ms = processing_time_ms
        
        error_info = None
        if error:
            error_info = ErrorInfo(
                code="AGENT_ERROR",
                message=str(error),
                details=type(error).__name__
            )
        
        return AgentResultFormatted(
            status=status,
            agent_type=agent_type,
            processing_step=processing_step,
            input_data=input_data,
            output_data=output_data,
            confidence_score=confidence_score,
            recommendations=recommendations or [],
            warnings=warnings or [],
            metadata=formatted_metadata,
            error=error_info
        )
    
    @staticmethod
    def format_workflow_result(
        workflow_id: str,
        workflow_type: str,
        steps: List[WorkflowStepResult],
        final_output: Dict[str, Any],
        total_processing_time_ms: float,
        status: ResultStatus = ResultStatus.SUCCESS,
        summary: Optional[Dict[str, Any]] = None,
        error: Optional[Exception] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> WorkflowResultFormatted:
        """Format workflow results"""
        
        completed_steps = sum(1 for step in steps if step.status == ResultStatus.SUCCESS)
        failed_steps = sum(1 for step in steps if step.status == ResultStatus.ERROR)
        
        formatted_metadata = ResultMetadata()
        if metadata:
            formatted_metadata.request_id = metadata.get('request_id')
            formatted_metadata.user_id = metadata.get('user_id')
            formatted_metadata.session_id = metadata.get('session_id')
        formatted_metadata.processing_time_ms = total_processing_time_ms
        
        error_info = None
        if error:
            error_info = ErrorInfo(
                code="WORKFLOW_ERROR",
                message=str(error),
                details=type(error).__name__
            )
        
        return WorkflowResultFormatted(
            status=status,
            workflow_id=workflow_id,
            workflow_type=workflow_type,
            total_steps=len(steps),
            completed_steps=completed_steps,
            failed_steps=failed_steps,
            total_processing_time_ms=total_processing_time_ms,
            steps=steps,
            final_output=final_output,
            summary=summary or {},
            metadata=formatted_metadata,
            error=error_info
        )