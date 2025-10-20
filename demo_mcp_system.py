#!/usr/bin/env python3
"""
Demo script showing the agentic MCP system in action
"""

import asyncio
import json
from mcp_servers.mcp_client import MCPClient

async def demo_policy_search():
    """Demo policy search functionality"""
    print("=== POLICY SEARCH DEMO ===")
    
    try:
        async with MCPClient() as client:
            # Search for Acme policies
            print("Searching for 'Acme' policies...")
            result = await client.call_tool("policy_search", {"query": "Acme", "limit": 3})
            
            if result and 'policies' in result:
                policies = result['policies']
                print(f"Found {len(policies)} policies:")
                
                for i, policy in enumerate(policies, 1):
                    print(f"\n{i}. Policy: {policy['policy_number']}")
                    print(f"   Insured: {policy['insured_name']}")
                    print(f"   Type: {policy['policy_type']}")
                    print(f"   Premium: ${policy['annual_premium']:,.2f}")
                    print(f"   Status: {policy['status']}")
                
                # Get details for first policy
                if policies:
                    first_policy = policies[0]['policy_number']
                    print(f"\n--- Getting details for {first_policy} ---")
                    
                    details = await client.call_tool("policy_details", {"policy_number": first_policy})
                    if details and 'policy' in details:
                        policy_detail = details['policy']
                        print(f"Coverage Limits: {policy_detail['coverage_limits']}")
                        print(f"Deductibles: {policy_detail['deductibles']}")
                        if policy_detail['policy_conditions']:
                            print(f"Special Conditions: {policy_detail['policy_conditions']}")
            else:
                print("No policies found")
                
    except Exception as e:
        print(f"Error: {e}")

async def demo_claims_analysis():
    """Demo claims analysis functionality"""
    print("\n=== CLAIMS ANALYSIS DEMO ===")
    
    try:
        async with MCPClient() as client:
            # Test loss estimation
            claim_details = "Fire damage to warehouse building, approximately 2000 square feet affected"
            print(f"Estimating loss for: {claim_details}")
            
            result = await client.call_tool("loss_estimation", {"claim_details": claim_details})
            
            if result and 'estimation' in result:
                est = result['estimation']
                print(f"\nLoss Estimation:")
                print(f"  Estimated Amount: ${est['estimated_amount']:,.2f}")
                print(f"  Range: ${est['low_estimate']:,.2f} - ${est['high_estimate']:,.2f}")
                print(f"  Confidence: {est['confidence_level']}%")
                print(f"  Basis: {est['estimation_basis']}")
                
            # Test fraud analysis
            print("\n--- Fraud Analysis ---")
            claim_data = "Large claim reported immediately after policy inception, no witnesses, conflicting statements"
            
            fraud_result = await client.call_tool("fraud_analysis", {"claim_data": claim_data})
            
            if fraud_result and 'analysis' in fraud_result:
                fraud = fraud_result['analysis']
                print(f"Fraud Risk Level: {fraud['risk_level']}")
                print(f"Fraud Score: {fraud['fraud_score']}/100")
                if fraud['red_flags']:
                    print(f"Red Flags: {fraud['red_flags']}")
                
    except Exception as e:
        print(f"Error: {e}")

async def demo_underwriting_analysis():
    """Demo underwriting analysis functionality"""
    print("\n=== UNDERWRITING ANALYSIS DEMO ===")
    
    try:
        async with MCPClient() as client:
            # Test risk assessment
            risk_data = "Construction company with 2 claims in past 3 years, high employee turnover, operates in flood zone"
            print(f"Risk assessment for: {risk_data}")
            
            result = await client.call_tool("risk_assessment", {"data": risk_data})
            
            if result and 'assessment' in result:
                assessment = result['assessment']
                print(f"\nRisk Assessment:")
                print(f"  Risk Score: {assessment['risk_score']}/100")
                print(f"  Risk Level: {assessment['risk_level']}")
                if assessment['risk_factors']:
                    print(f"  Risk Factors: {assessment['risk_factors']}")
                if assessment['mitigation_recommendations']:
                    print(f"  Recommendations: {assessment['mitigation_recommendations']}")
                
            # Test settlement analysis
            print("\n--- Settlement Analysis ---")
            settlement_data = "Clear liability, well documented damages, $75000 claim amount"
            
            settlement_result = await client.call_tool("settlement_analysis", {"data": settlement_data})
            
            if settlement_result and 'analysis' in settlement_result:
                settlement = settlement_result['analysis']
                print(f"Settlement Recommendation: ${settlement['recommended_amount']:,.2f}")
                print(f"Settlement Range: ${settlement['min_settlement']:,.2f} - ${settlement['max_settlement']:,.2f}")
                print(f"Strategy: {settlement['strategy']}")
                
    except Exception as e:
        print(f"Error: {e}")

async def demo_system_status():
    """Demo system status check"""
    print("\n=== SYSTEM STATUS ===")
    
    try:
        async with MCPClient() as client:
            # Check server health
            health = await client.health_check()
            print("Server Health Status:")
            for server, status in health.items():
                status_text = "HEALTHY" if status else "UNHEALTHY"
                print(f"  {server}: {status_text}")
            
            # Get available tools
            tools = await client.get_available_tools()
            print("\nAvailable Tools:")
            for server, tool_list in tools.items():
                print(f"  {server}: {tool_list}")
                
    except Exception as e:
        print(f"Error: {e}")

async def main():
    """Main demo function"""
    print("*** AGENTIC CLAIMS PROCESSING SYSTEM DEMO ***")
    print("=" * 60)
    
    await demo_system_status()
    await demo_policy_search()
    await demo_claims_analysis()
    await demo_underwriting_analysis()
    
    print("\n" + "=" * 60)
    print("*** DEMO COMPLETED ***")
    print("\nThe system demonstrates:")
    print("1. Policy search and retrieval from fictitious P&C database")
    print("2. AI-powered loss estimation and fraud detection")
    print("3. Risk assessment and settlement analysis")
    print("4. Multi-server MCP architecture for data access")
    print("\nWeb interface available at: http://localhost:5000")

if __name__ == "__main__":
    asyncio.run(main())