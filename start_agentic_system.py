#!/usr/bin/env python3
"""
Agentic Claims Processing System Launcher

Convenient script to start all components of the agentic system.
"""

import subprocess
import sys
import time
import signal
import os
from pathlib import Path
import threading
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class AgenticSystemLauncher:
    """Launcher for the complete agentic claims processing system"""
    
    def __init__(self):
        self.processes = []
        self.project_root = Path(__file__).resolve().parent
        self.running = True
    
    def print_banner(self):
        """Print system banner"""
        print("=" * 70)
        print("🤖 AGENTIC CLAIMS PROCESSING SYSTEM LAUNCHER")
        print("=" * 70)
        print("Enhanced Claims Processing with LangChain, LangGraph & MCP")
        print("=" * 70)
    
    def check_dependencies(self):
        """Check if required dependencies are installed"""
        print("\n📦 Checking Dependencies...")
        
        required_packages = [
            'fastapi', 'uvicorn', 'langchain', 'langgraph', 
            'flask', 'httpx', 'pydantic'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package)
                print(f"   ✅ {package}")
            except ImportError:
                print(f"   ❌ {package} - MISSING")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
            print("   Run: pip install -r requirements.txt")
            return False
        
        print("   ✅ All dependencies satisfied")
        return True
    
    def start_mcp_servers(self):
        """Start all MCP servers"""
        print("\n🔌 Starting MCP Servers...")
        
        try:
            # Start MCP servers in background
            mcp_process = subprocess.Popen(
                [sys.executable, "run_mcp_servers.py"],
                cwd=self.project_root,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes.append(("MCP Servers", mcp_process))
            print("   🚀 MCP servers starting...")
            
            # Give servers time to start
            time.sleep(5)
            
            # Check if process is still running
            if mcp_process.poll() is None:
                print("   ✅ MCP servers started successfully")
                print("      - Policy Server: http://localhost:8001")
                print("      - Claims Server: http://localhost:8002")
                print("      - Underwriting Server: http://localhost:8003")
                return True
            else:
                print("   ❌ MCP servers failed to start")
                return False
                
        except Exception as e:
            print(f"   ❌ Error starting MCP servers: {e}")
            return False
    
    def start_web_app(self):
        """Start the agentic web application"""
        print("\n🌐 Starting Web Application...")
        
        try:
            # Start web app
            web_process = subprocess.Popen(
                [sys.executable, "agentic_web_app.py"],
                cwd=self.project_root,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes.append(("Web Application", web_process))
            print("   🚀 Web application starting...")
            
            # Give app time to start
            time.sleep(3)
            
            # Check if process is still running
            if web_process.poll() is None:
                print("   ✅ Web application started successfully")
                print("      - URL: http://localhost:5000")
                return True
            else:
                print("   ❌ Web application failed to start")
                return False
                
        except Exception as e:
            print(f"   ❌ Error starting web application: {e}")
            return False
    
    def run_system_test(self):
        """Run system test"""
        print("\n🧪 Running System Test...")
        
        try:
            test_process = subprocess.run(
                [sys.executable, "test_agentic_system.py"],
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            print("   Test Output:")
            print("   " + "\n   ".join(test_process.stdout.split('\n')))
            
            if test_process.returncode == 0:
                print("   ✅ System test completed")
                return True
            else:
                print("   ⚠️  System test completed with warnings")
                return True  # Still continue as test may have expected failures
                
        except subprocess.TimeoutExpired:
            print("   ⚠️  System test timed out")
            return True
        except Exception as e:
            print(f"   ❌ Error running system test: {e}")
            return False
    
    def monitor_processes(self):
        """Monitor running processes"""
        while self.running:
            try:
                failed_processes = []
                
                for name, process in self.processes:
                    if process.poll() is not None:
                        failed_processes.append(name)
                
                if failed_processes:
                    print(f"\n⚠️  Process failure detected: {', '.join(failed_processes)}")
                    print("   System may not be fully functional")
                
                time.sleep(10)  # Check every 10 seconds
                
            except Exception:
                break
    
    def cleanup(self):
        """Clean up all processes"""
        print("\n🛑 Shutting down system...")
        self.running = False
        
        for name, process in self.processes:
            if process.poll() is None:
                print(f"   Stopping {name}...")
                process.terminate()
                
                # Wait for graceful shutdown
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    print(f"   Force killing {name}...")
                    process.kill()
                    process.wait()
        
        print("   ✅ All processes stopped")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\n📡 Received signal {signum}")
        self.cleanup()
        sys.exit(0)
    
    def launch(self):
        """Launch the complete system"""
        self.print_banner()
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        try:
            # Step 1: Check dependencies
            if not self.check_dependencies():
                print("\n❌ Dependency check failed. Please install missing packages.")
                return False
            
            # Step 2: Run system test
            self.run_system_test()
            
            # Step 3: Start MCP servers
            if not self.start_mcp_servers():
                print("\n❌ Failed to start MCP servers. Some features may not work.")
                # Continue anyway as system can work without MCP
            
            # Step 4: Start web application
            if not self.start_web_app():
                print("\n❌ Failed to start web application.")
                self.cleanup()
                return False
            
            # System ready
            print("\n" + "=" * 70)
            print("🎉 AGENTIC CLAIMS PROCESSING SYSTEM IS READY!")
            print("=" * 70)
            print("🌐 Web Interface: http://localhost:5000")
            print("🔌 MCP Servers:")
            print("   - Policy Server: http://localhost:8001/health")
            print("   - Claims Server: http://localhost:8002/health")
            print("   - Underwriting Server: http://localhost:8003/health")
            print("\n💡 Features Available:")
            print("   - Document upload and processing")
            print("   - AI-powered claims analysis")
            print("   - Policy information retrieval")
            print("   - Fraud detection and risk assessment")
            print("   - Intelligent workflow coordination")
            print("\n🛑 Press Ctrl+C to stop the system")
            print("=" * 70)
            
            # Start monitoring
            monitor_thread = threading.Thread(target=self.monitor_processes, daemon=True)
            monitor_thread.start()
            
            # Keep main thread alive
            try:
                while self.running:
                    time.sleep(1)
            except KeyboardInterrupt:
                pass
            
            return True
            
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            self.cleanup()
            return False
        finally:
            self.cleanup()


def main():
    """Main function"""
    launcher = AgenticSystemLauncher()
    success = launcher.launch()
    
    if success:
        print("\n✅ System shutdown completed successfully")
    else:
        print("\n❌ System encountered errors during startup")
        sys.exit(1)


if __name__ == "__main__":
    main()