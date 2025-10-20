#!/usr/bin/env python3
"""
System Test for Agentic Claims Processing

Basic test to verify all components are working correctly.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from agentic_claims_pipeline import AgenticClaimsPipeline
from mcp_servers.mcp_client import MCPClient


async def test_mcp_servers():
    """Test MCP server connectivity"""
    print("*** Testing MCP Server Connectivity...")
    
    try:
        async with MCPClient() as client:
            # Test health checks
            health = await client.health_check()
            print(f"   Server Health: {health}")
            
            # Test available tools
            tools = await client.get_available_tools()
            print(f"   Available Tools: {tools}")
            
            # Test policy search
            policy_result = await client.call_tool("policy_search", {"query": "Acme", "limit": 3})
            if policy_result:
                print(f"   Policy Search: Found {len(policy_result.get('policies', []))} policies")
            
            # Test loss estimation
            loss_result = await client.call_tool("loss_estimation", {"claim_details": "Fire damage to warehouse"})
            if loss_result and 'estimation' in loss_result:
                amount = loss_result['estimation'].get('estimated_amount', 0)
                print(f"   Loss Estimation: ${amount:,.2f}")
            
            return True
            
    except Exception as e:
        print(f"   [ERROR] MCP Server Error: {e}")
        return False


async def test_agentic_pipeline():
    """Test the agentic pipeline"""
    print("\n*** Testing Agentic Pipeline...")
    
    try:
        config = {
            'vector_db_type': 'pinecone',
            'index_name': 'claims-test'
        }
        
        async with AgenticClaimsPipeline(config=config) as pipeline:
            # Test agent status
            status = await pipeline.get_agent_status()
            print(f"   Agent Status: {status}")
            
            # Test search functionality
            search_result = await pipeline.search_claims_data("property damage", top_k=3)
            print(f"   Search Test: {search_result.get('query', 'No query')}")
            
            return True
            
    except Exception as e:
        print(f"   [ERROR] Pipeline Error: {e}")
        return False


def test_imports():
    """Test that all modules can be imported"""
    print("*** Testing Module Imports...")
    
    try:
        # Test agent imports
        from agents.policy_agent import PolicyRetrievalAgent
        from agents.claims_agent import ClaimsProcessingAgent
        from agents.underwriting_agent import UnderwritingAgent
        from agents.graph_coordinator import AgentCoordinator
        print("   [OK] Agent modules imported successfully")
        
        # Test MCP server imports
        from mcp_servers.policy_server import PolicyMCPServer
        from mcp_servers.claims_server import ClaimsMCPServer
        from mcp_servers.underwriting_server import UnderwritingMCPServer
        from mcp_servers.mcp_client import MCPClient
        print("   [OK] MCP server modules imported successfully")
        
        # Test pipeline import
        from agentic_claims_pipeline import AgenticClaimsPipeline
        print("   [OK] Pipeline module imported successfully")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Import Error: {e}")
        return False


async def test_individual_agents():
    """Test individual agents with mock data"""
    print("\n🔬 Testing Individual Agents...")
    
    try:
        # Create mock MCP client for testing
        from mcp_servers.mcp_client import MCPClient
        
        mcp_client = MCPClient()
        
        # Test Policy Agent
        from agents.policy_agent import PolicyRetrievalAgent
        policy_agent = PolicyRetrievalAgent(mcp_client)
        print("   ✅ Policy Agent initialized")
        
        # Test Claims Agent (requires text extractor)
        try:
            from lib.file_text_extractor import FileTextExtractor
            text_extractor = FileTextExtractor()
            
            from agents.claims_agent import ClaimsProcessingAgent
            claims_agent = ClaimsProcessingAgent(
                text_extractor=text_extractor,
                mcp_client=mcp_client,
                policy_agent=policy_agent
            )
            print("   ✅ Claims Agent initialized")
        except Exception as e:
            print(f"   ⚠️  Claims Agent Error: {e}")
        
        # Test Underwriting Agent
        from agents.underwriting_agent import UnderwritingAgent
        underwriting_agent = UnderwritingAgent(mcp_client)
        print("   ✅ Underwriting Agent initialized")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Agent Error: {e}")
        return False


def create_sample_data():
    """Create sample data files for testing"""
    print("\n📝 Creating Sample Data...")
    
    try:
        # Create sample claim file
        sample_dir = PROJECT_ROOT / "sample_data"
        sample_dir.mkdir(exist_ok=True)
        
        sample_claim = sample_dir / "sample_claim.txt"
        sample_claim.write_text("""
        CLAIM REPORT
        
        Policy Number: CPP-123456789
        Insured: Acme Manufacturing Corp
        Date of Loss: 2024-12-01
        Type of Loss: Property Damage - Fire
        
        Description:
        Fire occurred in warehouse building at 123 Industrial Drive.
        Damage to building structure and contents estimated at $50,000.
        No injuries reported. Fire department responded promptly.
        
        Claimant: John Smith, Operations Manager
        Contact: john.smith@acme.com
        
        Initial Report by: Safety Inspector
        """)
        
        print(f"   ✅ Created sample claim file: {sample_claim}")
        
        # Create sample policy document
        sample_policy = sample_dir / "sample_policy.txt"
        sample_policy.write_text("""
        COMMERCIAL PROPERTY POLICY
        
        Policy Number: CPP-123456789
        Insured: Acme Manufacturing Corp
        Effective Date: 2024-01-01
        Expiration Date: 2024-12-31
        
        Coverage Limits:
        - Building: $1,000,000
        - Contents: $500,000
        - Business Income: $250,000
        
        Deductibles:
        - Fire: $2,500
        - Wind: $5,000
        - Water: $1,000
        
        Special Conditions:
        - Monthly safety inspections required
        - Fire suppression system must be maintained
        """)
        
        print(f"   ✅ Created sample policy file: {sample_policy}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Sample Data Error: {e}")
        return False


async def run_full_test():
    """Run complete system test"""
    print("*** Agentic Claims Processing System Test ***")
    print("=" * 50)
    
    test_results = []
    
    # Test 1: Module Imports
    test_results.append(test_imports())
    
    # Test 2: Create Sample Data
    test_results.append(create_sample_data())
    
    # Test 3: Individual Agents
    test_results.append(await test_individual_agents())
    
    # Test 4: MCP Servers (might fail if not running)
    mcp_result = await test_mcp_servers()
    test_results.append(mcp_result)
    if not mcp_result:
        print("   ℹ️  Note: MCP servers may not be running. Start with 'python run_mcp_servers.py'")
    
    # Test 5: Agentic Pipeline
    pipeline_result = await test_agentic_pipeline()
    test_results.append(pipeline_result)
    if not pipeline_result:
        print("   ℹ️  Note: Pipeline test may require MCP servers and vector database setup")
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 50)
    passed = sum(test_results)
    total = len(test_results)
    print(f"Tests Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! System is ready for use.")
    elif passed >= total - 2:
        print("✅ Core functionality working. Some optional components may need setup.")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")
    
    print("\n🚀 Next Steps:")
    print("1. Start MCP servers: python run_mcp_servers.py")
    print("2. Start web application: python agentic_web_app.py") 
    print("3. Open browser to: http://localhost:5000")


def main():
    """Main test function"""
    
    # Set up logging
    logging.basicConfig(
        level=logging.WARNING,  # Reduce noise during testing
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run the test suite
    asyncio.run(run_full_test())


if __name__ == "__main__":
    main()