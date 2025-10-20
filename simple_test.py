#!/usr/bin/env python3
"""
Simple System Test for Agentic Claims Processing

Basic test to verify all components can be imported and initialized.
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing Module Imports...")
    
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
        print(f"   [ERROR] Import Error: {e}")
        return False

def test_mcp_server_creation():
    """Test that MCP servers can be created"""
    print("\nTesting MCP Server Creation...")
    
    try:
        from mcp_servers.policy_server import PolicyMCPServer
        from mcp_servers.claims_server import ClaimsMCPServer
        from mcp_servers.underwriting_server import UnderwritingMCPServer
        
        # Create servers (don't run them)
        policy_server = PolicyMCPServer()
        print("   [OK] Policy server created")
        
        claims_server = ClaimsMCPServer()
        print("   [OK] Claims server created")
        
        underwriting_server = UnderwritingMCPServer()
        print("   [OK] Underwriting server created")
        
        return True
        
    except Exception as e:
        print(f"   [ERROR] Server Creation Error: {e}")
        return False

def test_agents_creation():
    """Test that agents can be created"""
    print("\nTesting Agent Creation...")
    
    try:
        from mcp_servers.mcp_client import MCPClient
        from agents.simple_policy_agent import SimplePolicyRetrievalAgent
        
        # Create mock MCP client
        mcp_client = MCPClient()
        
        # Create simplified policy agent
        policy_agent = SimplePolicyRetrievalAgent(mcp_client)
        print("   [OK] Simplified policy agent created")
        
        return True
        
    except Exception as e:
        print(f"   [ERROR] Agent Creation Error: {e}")
        return False

def create_sample_data():
    """Create sample data files for testing"""
    print("\nCreating Sample Data...")
    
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
        """)
        
        print(f"   [OK] Created sample claim file")
        
        return True
        
    except Exception as e:
        print(f"   [ERROR] Sample Data Error: {e}")
        return False

def main():
    """Main test function"""
    print("*** Agentic Claims Processing System - Simple Test ***")
    print("=" * 60)
    
    test_results = []
    
    # Test 1: Module Imports
    test_results.append(test_imports())
    
    # Test 2: MCP Server Creation
    test_results.append(test_mcp_server_creation())
    
    # Test 3: Agent Creation
    test_results.append(test_agents_creation())
    
    # Test 4: Sample Data Creation
    test_results.append(create_sample_data())
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(test_results)
    total = len(test_results)
    print(f"Tests Passed: {passed}/{total}")
    
    if passed == total:
        print("\n[SUCCESS] All basic tests passed! Core system is functional.")
        print("\nNext Steps:")
        print("1. Start MCP servers: python run_mcp_servers.py")
        print("2. Start web application: python agentic_web_app.py") 
        print("3. Open browser to: http://localhost:5000")
    else:
        print("\n[WARNING] Some tests failed. Check the error messages above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)