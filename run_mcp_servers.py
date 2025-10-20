#!/usr/bin/env python3
"""
MCP Servers Launcher

Starts all MCP servers for the agentic claims processing system.
"""

import asyncio
import logging
import multiprocessing
import sys
import time
from pathlib import Path
from typing import List

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from mcp_servers.policy_server import PolicyMCPServer
from mcp_servers.claims_server import ClaimsMCPServer
from mcp_servers.underwriting_server import UnderwritingMCPServer


def run_policy_server():
    """Run the policy MCP server"""
    server = PolicyMCPServer()
    server.run_server(host="0.0.0.0", port=8001)


def run_claims_server():
    """Run the claims MCP server"""
    server = ClaimsMCPServer()
    server.run_server(host="0.0.0.0", port=8002)


def run_underwriting_server():
    """Run the underwriting MCP server"""
    server = UnderwritingMCPServer()
    server.run_server(host="0.0.0.0", port=8003)


def main():
    """Main function to start all MCP servers"""
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    
    logger.info("Starting MCP Servers for Agentic Claims Processing")
    logger.info("=" * 60)
    
    # Create server processes
    processes = []
    
    try:
        # Start Policy Server
        logger.info("Starting Policy MCP Server on port 8001...")
        policy_process = multiprocessing.Process(target=run_policy_server)
        policy_process.start()
        processes.append(("Policy Server", policy_process))
        
        # Start Claims Server
        logger.info("Starting Claims MCP Server on port 8002...")
        claims_process = multiprocessing.Process(target=run_claims_server)
        claims_process.start()
        processes.append(("Claims Server", claims_process))
        
        # Start Underwriting Server
        logger.info("Starting Underwriting MCP Server on port 8003...")
        underwriting_process = multiprocessing.Process(target=run_underwriting_server)
        underwriting_process.start()
        processes.append(("Underwriting Server", underwriting_process))
        
        # Give servers time to start
        logger.info("Waiting for servers to start...")
        time.sleep(3)
        
        logger.info("=" * 60)
        logger.info("MCP Servers Status:")
        logger.info("  Policy Server:      http://localhost:8001")
        logger.info("  Claims Server:      http://localhost:8002")
        logger.info("  Underwriting Server: http://localhost:8003")
        logger.info("=" * 60)
        logger.info("Press Ctrl+C to stop all servers")
        
        # Wait for processes
        while True:
            # Check if all processes are still running
            all_running = True
            for name, process in processes:
                if not process.is_alive():
                    logger.error(f"{name} has stopped unexpectedly")
                    all_running = False
            
            if not all_running:
                logger.error("One or more servers have stopped - shutting down")
                break
            
            time.sleep(1)
    
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    
    except Exception as e:
        logger.error(f"Error running servers: {e}")
    
    finally:
        # Cleanup: terminate all processes
        logger.info("Shutting down all MCP servers...")
        for name, process in processes:
            if process.is_alive():
                logger.info(f"Stopping {name}...")
                process.terminate()
                process.join(timeout=5)
                
                if process.is_alive():
                    logger.warning(f"Force killing {name}...")
                    process.kill()
                    process.join()
        
        logger.info("All MCP servers stopped")


if __name__ == "__main__":
    main()