#!/usr/bin/env python3
"""
Enhanced Web Application with Agentic AI

Web interface for the agentic claims processing system that provides
access to all AI agents and advanced processing capabilities.
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import threading

# Load environment variables from .env file
load_dotenv()

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(PROJECT_ROOT))

from agentic_claims_pipeline import AgenticClaimsPipeline


class AgenticWebApp:
    """Enhanced web application with agentic AI capabilities"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the web application"""
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Create Flask app
        self.app = Flask(__name__)
        self.app.secret_key = os.urandom(24)
        
        # Enable CORS
        CORS(self.app)
        
        # Initialize the agentic pipeline
        self.pipeline = None
        self.pipeline_lock = threading.Lock()
        
        # Set up routes
        self._setup_routes()
        
        # Initialize pipeline in background
        threading.Thread(target=self._initialize_pipeline, daemon=True).start()
    
    def _initialize_pipeline(self):
        """Initialize the agentic pipeline in background"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            pipeline_config = {
                'source_dir': PROJECT_ROOT / "source_output_files",
                'output_dir': PROJECT_ROOT / "agentic_output",
                'vector_db_type': self.config.get('vector_db_type', 'pinecone'),
                'index_name': self.config.get('index_name', 'claims-embeddings-agentic')
            }
            
            self.pipeline = AgenticClaimsPipeline(config=pipeline_config)
            self.logger.info("Agentic pipeline initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing pipeline: {e}")
            self.pipeline = None
    
    def _setup_routes(self):
        """Set up Flask routes"""
        
        @self.app.route('/')
        def index():
            """Main dashboard page"""
            return render_template('agentic_index.html')
        
        @self.app.route('/api/status')
        def api_status():
            """Get system status"""
            try:
                if not self.pipeline:
                    return jsonify({
                        "status": "initializing",
                        "message": "Agentic pipeline is still initializing",
                        "timestamp": datetime.now().isoformat()
                    })
                
                # Get status asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                status = loop.run_until_complete(self.pipeline.get_agent_status())
                loop.close()
                
                return jsonify(status)
                
            except Exception as e:
                self.logger.error(f"Error getting status: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/upload', methods=['POST'])
        def api_upload():
            """Upload and process files"""
            try:
                if not self.pipeline:
                    return jsonify({
                        "error": "Pipeline not initialized",
                        "timestamp": datetime.now().isoformat()
                    }), 503
                
                if 'files' not in request.files:
                    return jsonify({"error": "No files provided"}), 400
                
                files = request.files.getlist('files')
                uploaded_files = []
                
                # Save uploaded files
                upload_dir = PROJECT_ROOT / "uploads" / datetime.now().strftime("%Y%m%d_%H%M%S")
                upload_dir.mkdir(parents=True, exist_ok=True)
                
                for file in files:
                    if file.filename:
                        file_path = upload_dir / file.filename
                        file.save(file_path)
                        uploaded_files.append(str(file_path))
                
                if not uploaded_files:
                    return jsonify({"error": "No valid files uploaded"}), 400
                
                # Process files asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                if len(uploaded_files) == 1:
                    result = loop.run_until_complete(
                        self.pipeline.process_single_file(uploaded_files[0])
                    )
                else:
                    result = loop.run_until_complete(
                        self.pipeline.process_multiple_files(uploaded_files)
                    )
                
                loop.close()
                
                return jsonify({
                    "success": True,
                    "files_processed": len(uploaded_files),
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                self.logger.error(f"Error processing upload: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/search', methods=['POST'])
        def api_search():
            """Search claims data"""
            try:
                if not self.pipeline:
                    return jsonify({
                        "error": "Pipeline not initialized",
                        "timestamp": datetime.now().isoformat()
                    }), 503
                
                data = request.get_json()
                if not data or 'query' not in data:
                    return jsonify({"error": "Query is required"}), 400
                
                query = data['query']
                top_k = data.get('top_k', 10)
                
                # Perform search asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(
                    self.pipeline.search_claims_data(query, top_k)
                )
                loop.close()
                
                return jsonify(result)
                
            except Exception as e:
                self.logger.error(f"Error performing search: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/agents/policy/search', methods=['POST'])
        def api_policy_search():
            """Search for policies using policy agent"""
            try:
                if not self.pipeline or not self.pipeline.policy_agent:
                    return jsonify({
                        "error": "Policy agent not available",
                        "timestamp": datetime.now().isoformat()
                    }), 503
                
                data = request.get_json()
                if not data or 'query' not in data:
                    return jsonify({"error": "Query is required"}), 400
                
                query = data['query']
                
                # Search policies asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(
                    self.pipeline.policy_agent.search_policies(query)
                )
                loop.close()
                
                return jsonify({
                    "success": True,
                    "query": query,
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                self.logger.error(f"Error in policy search: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/agents/claims/analyze', methods=['POST'])
        def api_claims_analyze():
            """Analyze claim using claims agent"""
            try:
                if not self.pipeline or not self.pipeline.claims_agent:
                    return jsonify({
                        "error": "Claims agent not available",
                        "timestamp": datetime.now().isoformat()
                    }), 503
                
                data = request.get_json()
                if not data or 'claim_info' not in data:
                    return jsonify({"error": "Claim information is required"}), 400
                
                claim_info = data['claim_info']
                
                # Analyze claim asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(
                    self.pipeline.claims_agent.process_claim(claim_info)
                )
                loop.close()
                
                return jsonify({
                    "success": True,
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                self.logger.error(f"Error in claims analysis: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/agents/underwriting/assess', methods=['POST'])
        def api_underwriting_assess():
            """Perform underwriting assessment"""
            try:
                if not self.pipeline or not self.pipeline.underwriting_agent:
                    return jsonify({
                        "error": "Underwriting agent not available",
                        "timestamp": datetime.now().isoformat()
                    }), 503
                
                data = request.get_json()
                if not data or 'analysis_data' not in data:
                    return jsonify({"error": "Analysis data is required"}), 400
                
                analysis_data = data['analysis_data']
                
                # Perform assessment asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(
                    self.pipeline.underwriting_agent.comprehensive_underwriting_analysis(analysis_data)
                )
                loop.close()
                
                return jsonify({
                    "success": True,
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                self.logger.error(f"Error in underwriting assessment: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/workflow/process', methods=['POST'])
        def api_workflow_process():
            """Process files through the complete agentic workflow"""
            try:
                if not self.pipeline or not self.pipeline.agent_coordinator:
                    return jsonify({
                        "error": "Agent coordinator not available",
                        "timestamp": datetime.now().isoformat()
                    }), 503
                
                data = request.get_json()
                if not data or 'file_paths' not in data:
                    return jsonify({"error": "File paths are required"}), 400
                
                file_paths = data['file_paths']
                
                # Process through workflow asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(
                    self.pipeline.agent_coordinator.process_claims_workflow(file_paths)
                )
                loop.close()
                
                return jsonify({
                    "success": True,
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                self.logger.error(f"Error in workflow processing: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/files')
        def api_files():
            """Get list of available files"""
            try:
                source_dir = PROJECT_ROOT / "source_output_files"
                files = []
                
                if source_dir.exists():
                    for file_path in source_dir.iterdir():
                        if file_path.is_file():
                            files.append({
                                "name": file_path.name,
                                "path": str(file_path),
                                "size": file_path.stat().st_size,
                                "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                            })
                
                return jsonify({
                    "files": files,
                    "count": len(files),
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                self.logger.error(f"Error getting file list: {e}")
                return jsonify({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.errorhandler(404)
        def not_found(error):
            return jsonify({"error": "Endpoint not found"}), 404
        
        @self.app.errorhandler(500)
        def internal_error(error):
            return jsonify({"error": "Internal server error"}), 500
    
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Run the web application"""
        self.logger.info(f"Starting Agentic Claims Web Application on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug, threaded=True)


def main():
    """Main function"""
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Configuration
    config = {
        'vector_db_type': 'pinecone',
        'index_name': 'claims-embeddings-agentic'
    }
    
    # Create and run the web application
    app = AgenticWebApp(config=config)
    app.run(host='0.0.0.0', port=5000, debug=False)


if __name__ == "__main__":
    main()