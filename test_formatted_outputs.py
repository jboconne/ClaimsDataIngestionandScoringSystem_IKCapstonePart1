#!/usr/bin/env python3
"""
Test Formatted Output Objects
Demonstrates the new standardized result formatting for Search, AI Agents, and Workflow functions
"""

import asyncio
import json
from datetime import datetime
from lib.result_formatters import (
    ResultFormatter, ResultStatus, ProcessingStep, WorkflowStepResult,
    SearchResultFormatted, AgentResultFormatted, WorkflowResultFormatted
)

def print_formatted_json(data, title):
    """Print formatted JSON with title"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print('='*60)
    print(json.dumps(data, indent=2))

async def demonstrate_formatted_outputs():
    """Demonstrate all formatted output types"""
    
    print("FORMATTED OUTPUT OBJECTS DEMONSTRATION")
    print("=" * 60)
    print("This demonstrates the new standardized result formatting")
    print("for Search, AI Agents, and Workflow functions.")
    
    # 1. SEARCH RESULTS FORMATTING
    search_results = [
        {
            "chunk_id": "claim_001_chunk_1",
            "content": "Fire damage to commercial warehouse building on January 15, 2024. Approximately 2,500 square feet affected by smoke and flame damage. Estimated loss of $125,000 for building repairs and $75,000 for inventory damage.",
            "source_file": "claim_001_fire_report.pdf", 
            "score": 0.8945,
            "metadata": {
                "file_type": "pdf",
                "claim_type": "property_damage",
                "loss_date": "2024-01-15"
            }
        },
        {
            "chunk_id": "claim_003_chunk_2",
            "content": "Kitchen fire at downtown restaurant resulted in extensive damage to cooking equipment and dining area. Fire suppression system activated successfully, limiting structural damage.",
            "source_file": "claim_003_restaurant_fire.pdf",
            "score": 0.7832,
            "metadata": {
                "file_type": "pdf", 
                "claim_type": "property_damage",
                "business_type": "restaurant"
            }
        }
    ]
    
    formatted_search = ResultFormatter.format_search_result(
        query="fire damage commercial property",
        search_type="vector",
        results=search_results,
        search_time_ms=245.67,
        status=ResultStatus.SUCCESS,
        filters={"top_k": 10, "min_score": 0.7},
        metadata={
            "request_id": "req_20240315_001",
            "user_id": "claims_adjuster_123",
            "session_id": "session_abc789"
        }
    )
    
    print_formatted_json(formatted_search.to_dict(), "SEARCH RESULTS - Formatted Output")
    
    # 2. AI AGENT RESULTS FORMATTING
    agent_output = {
        "claim_assessment": {
            "claim_type": "Property Damage",
            "estimated_loss": 200000,
            "fraud_risk_score": 25,
            "coverage_applicable": True,
            "deductible": 5000,
            "settlement_recommendation": "Approve claim with standard processing"
        },
        "policy_analysis": {
            "policy_number": "CPP-789456123", 
            "coverage_limits": {
                "building": 2000000,
                "contents": 500000,
                "business_income": 250000
            },
            "policy_status": "active",
            "premium_current": True
        }
    }
    
    formatted_agent = ResultFormatter.format_agent_result(
        agent_type="ClaimsProcessingAgent",
        processing_step=ProcessingStep.CLAIMS_PROCESSING,
        input_data={
            "file_path": "/claims/fire_damage_report.pdf",
            "claim_number": "CLM-2024-0315-001"
        },
        output_data=agent_output,
        status=ResultStatus.SUCCESS,
        confidence_score=0.87,
        recommendations=[
            "Approve claim for $195,000 (estimated loss minus deductible)",
            "Conduct site inspection within 5 business days",
            "Verify receipts for inventory loss claims",
            "Consider premium adjustment for next renewal period"
        ],
        warnings=[
            "High-value claim requires senior adjuster review",
            "Property age may affect replacement cost calculations"
        ],
        processing_time_ms=1247.89,
        metadata={
            "request_id": "req_20240315_002",
            "user_id": "claims_adjuster_123",
            "claim_priority": "high"
        }
    )
    
    print_formatted_json(formatted_agent.to_dict(), "AI AGENT RESULTS - Formatted Output")
    
    # 3. WORKFLOW RESULTS FORMATTING
    workflow_steps = [
        WorkflowStepResult(
            step_name="Extract Claim Data",
            step_type=ProcessingStep.CLAIMS_PROCESSING,
            status=ResultStatus.SUCCESS,
            input_data={"files": ["/claims/fire_damage_report.pdf", "/claims/photos.zip"]},
            output_data={
                "extracted_text": "Fire damage report text...",
                "claim_data": {
                    "claim_type": "Property Damage",
                    "loss_date": "2024-01-15",
                    "claimant": "Acme Manufacturing Corp"
                }
            },
            processing_time_ms=456.78
        ),
        WorkflowStepResult(
            step_name="Policy Retrieval",
            step_type=ProcessingStep.POLICY_RETRIEVAL,
            status=ResultStatus.SUCCESS,
            input_data={"policy_number": "CPP-789456123", "insured_name": "Acme Manufacturing Corp"},
            output_data={
                "policies_found": 1,
                "policy_details": {
                    "policy_number": "CPP-789456123",
                    "policy_type": "Commercial Property",
                    "coverage_limits": {"building": 2000000, "contents": 500000}
                }
            },
            processing_time_ms=234.56
        ),
        WorkflowStepResult(
            step_name="Claims Assessment",
            step_type=ProcessingStep.CLAIMS_PROCESSING,
            status=ResultStatus.SUCCESS,
            input_data={"claim_data": {}, "policy_data": {}},
            output_data={
                "estimated_loss": 200000,
                "fraud_score": 25,
                "coverage_determination": "Covered",
                "recommended_settlement": 195000
            },
            processing_time_ms=789.12
        ),
        WorkflowStepResult(
            step_name="Underwriting Analysis", 
            step_type=ProcessingStep.UNDERWRITING_ANALYSIS,
            status=ResultStatus.SUCCESS,
            input_data={"claims_assessment": {}, "policy_info": {}},
            output_data={
                "risk_score": 65,
                "settlement_strategy": "Standard Processing",
                "premium_impact": "Minimal increase expected"
            },
            processing_time_ms=345.67
        ),
        WorkflowStepResult(
            step_name="Final Review",
            step_type=ProcessingStep.WORKFLOW_COORDINATION,
            status=ResultStatus.SUCCESS,
            input_data={"all_analyses": {}},
            output_data={
                "final_recommendation": "APPROVE - Claim meets all policy requirements. Settlement amount: $195,000",
                "next_steps": ["Schedule site inspection", "Process payment", "Update claim status"]
            },
            processing_time_ms=123.45
        )
    ]
    
    formatted_workflow = ResultFormatter.format_workflow_result(
        workflow_id="workflow_20240315_143052",
        workflow_type="ComprehensiveClaimsProcessing",
        steps=workflow_steps,
        final_output={
            "claim_decision": "APPROVED",
            "settlement_amount": 195000,
            "processing_time_total": "32.4 minutes",
            "confidence_level": "High",
            "next_actions": [
                "Generate settlement documentation",
                "Schedule payment processing",
                "Send approval notification to claimant",
                "Update claim status to 'Approved - Pending Payment'"
            ]
        },
        total_processing_time_ms=1949.58,
        status=ResultStatus.SUCCESS,
        summary={
            "files_processed": 2,
            "policies_reviewed": 1, 
            "agents_utilized": 4,
            "total_processing_time": "32.4 minutes",
            "outcome": "Approved for payment",
            "estimated_settlement": "$195,000",
            "confidence_score": 0.87,
            "risk_assessment": "Low-Medium Risk"
        },
        metadata={
            "request_id": "req_20240315_003",
            "user_id": "claims_adjuster_123",
            "session_id": "session_abc789",
            "priority_level": "high",
            "claim_category": "commercial_property"
        }
    )
    
    print_formatted_json(formatted_workflow.to_dict(), "WORKFLOW RESULTS - Formatted Output")
    
    # 4. ERROR HANDLING EXAMPLES
    print(f"\n{'='*60}")
    print("ERROR HANDLING EXAMPLES")
    print('='*60)
    
    # Search Error Example
    search_error = ResultFormatter.format_search_result(
        query="invalid query syntax",
        search_type="vector",
        results=[],
        search_time_ms=12.34,
        status=ResultStatus.ERROR,
        error=Exception("Search index not available"),
        metadata={"request_id": "req_error_001"}
    )
    
    print("\nSearch Error Example:")
    error_summary = search_error.to_dict()
    print(f"Status: {error_summary['status']}")
    print(f"Error Code: {error_summary['error']['code']}")
    print(f"Error Message: {error_summary['error']['message']}")
    
    # Agent Error Example
    agent_error = ResultFormatter.format_agent_result(
        agent_type="PolicyRetrievalAgent",
        processing_step=ProcessingStep.POLICY_RETRIEVAL,
        input_data={"policy_number": "INVALID-123"},
        output_data={},
        status=ResultStatus.ERROR,
        error=Exception("Policy not found in database"),
        metadata={"request_id": "req_error_002"}
    )
    
    print("\nAgent Error Example:")
    agent_error_summary = agent_error.to_dict()
    print(f"Status: {agent_error_summary['status']}")
    print(f"Agent: {agent_error_summary['agent_type']}")
    print(f"Error: {agent_error_summary['error']['message']}")
    
    print(f"\n{'='*60}")
    print("FORMATTING DEMONSTRATION COMPLETE")
    print('='*60)
    print("All result objects now provide:")
    print("- Consistent structure across all functions")
    print("- Standardized status codes (success, error, warning, partial)")
    print("- Comprehensive metadata and timing information") 
    print("- Proper error handling with detailed error objects")
    print("- Request tracking and session management")
    print("- Easy JSON serialization for API responses")

if __name__ == "__main__":
    asyncio.run(demonstrate_formatted_outputs())