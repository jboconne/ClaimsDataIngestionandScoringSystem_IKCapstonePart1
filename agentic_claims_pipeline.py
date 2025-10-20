#!/usr/bin/env python3
"""
Agentic Claims Processing Pipeline

Enhanced version of the claims processing system that integrates
agentic AI capabilities using LangChain, LangGraph, and MCP servers.
"""

import os
import sys
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import existing modules
from lib.file_text_extractor import FileTextExtractor
from lib.embeddings_generator import ClaimsEmbeddingsGenerator
from lib.vector_database import VectorDatabaseManager
from lib.search_api import ClaimsSearchAPI

# Import new agentic modules
from agents.policy_agent import PolicyRetrievalAgent
from agents.claims_agent import ClaimsProcessingAgent
from agents.underwriting_agent import UnderwritingAgent
from agents.graph_coordinator import AgentCoordinator
from mcp_servers.mcp_client import MCPClient


class AgenticClaimsPipeline:
    """Enhanced claims processing pipeline with agentic AI capabilities"""
    
    def __init__(self, 
                 config: Optional[Dict[str, Any]] = None,
                 llm=None):
        """
        Initialize the agentic claims processing pipeline
        
        Args:
            config: Configuration dictionary
            llm: Language model for AI processing (optional)
        """
        self.config = config or {}
        self.llm = llm
        self.logger = logging.getLogger(__name__)
        
        # Set up directories
        self.source_dir = Path(self.config.get('source_dir', PROJECT_ROOT / "source_output_files"))
        self.output_dir = Path(self.config.get('output_dir', PROJECT_ROOT / "agentic_output"))
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize existing components
        self._initialize_existing_components()
        
        # Initialize MCP client
        self._initialize_mcp_client()
        
        # Initialize agentic components
        self._initialize_agents()
        
        self.logger.info("Agentic Claims Pipeline initialized successfully")
    
    def _initialize_existing_components(self):
        """Initialize existing claims processing components"""
        try:
            # Text extraction
            self.text_extractor = FileTextExtractor()
            
            # Embeddings and vector search
            self.embeddings_generator = ClaimsEmbeddingsGenerator()
            
            # Vector database
            vector_db_type = self.config.get('vector_db_type', 'pinecone')
            self.vector_db = VectorDatabaseManager(db_type=vector_db_type)
            
            # Search API
            index_name = self.config.get('index_name', 'claims-embeddings-agentic')
            self.search_api = ClaimsSearchAPI(
                embeddings_generator=self.embeddings_generator,
                vector_db=self.vector_db,
                index_name=index_name
            )
            
            self.logger.info("Existing components initialized")
            
        except Exception as e:
            self.logger.error(f"Error initializing existing components: {e}")
            raise
    
    def _initialize_mcp_client(self):
        """Initialize MCP client for external data access"""
        try:
            policy_server_url = self.config.get('policy_server_url', 'http://localhost:8001')
            claims_server_url = self.config.get('claims_server_url', 'http://localhost:8002')
            underwriting_server_url = self.config.get('underwriting_server_url', 'http://localhost:8003')
            
            self.mcp_client = MCPClient(
                policy_server_url=policy_server_url,
                claims_server_url=claims_server_url,
                underwriting_server_url=underwriting_server_url
            )
            
            self.logger.info("MCP client initialized")
            
        except Exception as e:
            self.logger.error(f"Error initializing MCP client: {e}")
            # Continue without MCP if servers aren't available
            self.mcp_client = None
    
    def _initialize_agents(self):
        """Initialize the agentic AI agents"""
        try:
            if self.mcp_client:
                # Policy retrieval agent
                self.policy_agent = PolicyRetrievalAgent(
                    mcp_client=self.mcp_client,
                    llm=self.llm
                )
                
                # Claims processing agent
                self.claims_agent = ClaimsProcessingAgent(
                    text_extractor=self.text_extractor,
                    mcp_client=self.mcp_client,
                    policy_agent=self.policy_agent,
                    llm=self.llm
                )
                
                # Underwriting agent
                self.underwriting_agent = UnderwritingAgent(
                    mcp_client=self.mcp_client,
                    llm=self.llm
                )
                
                # Agent coordinator using LangGraph
                self.agent_coordinator = AgentCoordinator(
                    policy_agent=self.policy_agent,
                    claims_agent=self.claims_agent,
                    underwriting_agent=self.underwriting_agent,
                    text_extractor=self.text_extractor,
                    llm=self.llm
                )
                
                self.logger.info("All agents initialized successfully")
            else:
                self.logger.warning("MCP client not available - agents will operate with limited functionality")
                self.policy_agent = None
                self.claims_agent = None
                self.underwriting_agent = None
                self.agent_coordinator = None
            
        except Exception as e:
            self.logger.error(f"Error initializing agents: {e}")
            raise
    
    async def process_single_file(self, file_path: str, request_id: str = None) -> Dict[str, Any]:
        """
        Process a single file through the agentic pipeline
        
        Args:
            file_path: Path to the file to process
            request_id: Optional request ID for tracking
            
        Returns:
            Formatted processing results
        """
        start_time = datetime.now()
        
        try:
            self.logger.info(f"Processing file: {file_path}")
            
            from lib.result_formatters import ResultFormatter, ResultStatus, ProcessingStep
            
            if not self.agent_coordinator:
                # Fallback to basic processing if agents not available
                basic_result = await self._basic_file_processing(file_path)
                processing_time = (datetime.now() - start_time).total_seconds() * 1000
                
                return ResultFormatter.format_agent_result(
                    agent_type="BasicProcessor",
                    processing_step=ProcessingStep.CLAIMS_PROCESSING,
                    input_data={"file_path": file_path},
                    output_data=basic_result,
                    status=ResultStatus.SUCCESS if "error" not in basic_result else ResultStatus.ERROR,
                    processing_time_ms=processing_time,
                    metadata={"request_id": request_id}
                ).to_dict()
            
            # Use the agentic workflow
            result = await self.agent_coordinator.process_claims_workflow([file_path])
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Extract recommendations and warnings from result
            recommendations = []
            warnings = []
            confidence_score = None
            
            if isinstance(result, dict):
                if "final_recommendation" in result:
                    recommendations.append(result["final_recommendation"])
                if "errors" in result and result["errors"]:
                    warnings.extend(result["errors"])
                if "processing_summary" in result and "confidence" in result["processing_summary"]:
                    confidence_score = result["processing_summary"]["confidence"]
            
            formatted_result = ResultFormatter.format_agent_result(
                agent_type="AgenticWorkflowCoordinator",
                processing_step=ProcessingStep.WORKFLOW_COORDINATION,
                input_data={"file_path": file_path},
                output_data=result,
                status=ResultStatus.SUCCESS if not warnings else ResultStatus.WARNING,
                confidence_score=confidence_score,
                recommendations=recommendations,
                warnings=warnings,
                processing_time_ms=processing_time,
                metadata={"request_id": request_id}
            )
            
            return formatted_result.to_dict()
            
        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {e}")
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            from lib.result_formatters import ResultFormatter, ResultStatus, ProcessingStep
            error_result = ResultFormatter.format_agent_result(
                agent_type="AgenticWorkflowCoordinator",
                processing_step=ProcessingStep.CLAIMS_PROCESSING,
                input_data={"file_path": file_path},
                output_data={},
                status=ResultStatus.ERROR,
                processing_time_ms=processing_time,
                error=e,
                metadata={"request_id": request_id}
            )
            return error_result.to_dict()
    
    async def process_multiple_files(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """
        Process multiple files through the agentic pipeline
        
        Args:
            file_paths: List of file paths to process
            
        Returns:
            List of processing results
        """
        try:
            self.logger.info(f"Processing {len(file_paths)} files")
            
            if not self.agent_coordinator:
                # Fallback to basic processing
                results = []
                for file_path in file_paths:
                    result = await self._basic_file_processing(file_path)
                    results.append(result)
                return results
            
            # Use the agentic workflow for batch processing
            result = await self.agent_coordinator.process_claims_workflow(file_paths)
            
            return [result]  # Single workflow result for all files
            
        except Exception as e:
            self.logger.error(f"Error processing multiple files: {e}")
            return [{
                "error": str(e),
                "file_paths": file_paths,
                "timestamp": datetime.now().isoformat()
            }]
    
    async def _basic_file_processing(self, file_path: str) -> Dict[str, Any]:
        """
        Basic file processing when agents are not available
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Basic processing results
        """
        try:
            # Extract text using existing functionality
            extracted_text = self.text_extractor.extract_text_from_file(file_path)
            
            # Generate embeddings
            if extracted_text:
                chunks = self.embeddings_generator.chunk_text(extracted_text)
                embeddings = self.embeddings_generator.generate_embeddings([chunk.text for chunk in chunks])
                
                # Store in vector database
                if self.vector_db:
                    # This would need to be implemented based on the existing vector DB interface
                    pass
            
            return {
                "file_path": file_path,
                "extracted_text": extracted_text[:1000] + "..." if len(extracted_text) > 1000 else extracted_text,
                "processing_mode": "basic",
                "timestamp": datetime.now().isoformat(),
                "chunks_generated": len(chunks) if extracted_text else 0
            }
            
        except Exception as e:
            self.logger.error(f"Error in basic processing: {e}")
            return {
                "error": str(e),
                "file_path": file_path,
                "processing_mode": "basic",
                "timestamp": datetime.now().isoformat()
            }
    
    async def search_claims_data(self, query: str, top_k: int = 10, request_id: str = None) -> Dict[str, Any]:
        """
        Search through processed claims data
        
        Args:
            query: Search query
            top_k: Number of top results to return
            request_id: Optional request ID for tracking
            
        Returns:
            Formatted search results
        """
        start_time = datetime.now()
        
        try:
            if not self.search_api:
                from lib.result_formatters import ResultFormatter, ResultStatus, ErrorInfo
                error_result = ResultFormatter.format_search_result(
                    query=query,
                    search_type="vector",
                    results=[],
                    search_time_ms=0.0,
                    status=ResultStatus.ERROR,
                    error=Exception("Search API not available"),
                    metadata={"request_id": request_id}
                )
                return error_result.to_dict()
            
            # Use existing search functionality
            from lib.search_api import SearchQuery
            from lib.result_formatters import ResultFormatter, ResultStatus
            
            search_query = SearchQuery(
                query_text=query,
                search_type="vector",
                top_k=top_k
            )
            search_response = self.search_api.search(search_query)
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Format results for better presentation
            formatted_results = []
            if hasattr(search_response, 'results'):
                for result in search_response.results:
                    formatted_result = {
                        "chunk_id": result.chunk_id,
                        "content": result.content[:500] + "..." if len(result.content) > 500 else result.content,
                        "source_file": result.source_file,
                        "score": round(result.score, 4),
                        "metadata": result.metadata
                    }
                    formatted_results.append(formatted_result)
            
            # Create formatted response
            formatted_response = ResultFormatter.format_search_result(
                query=query,
                search_type="vector",
                results=formatted_results,
                search_time_ms=processing_time,
                status=ResultStatus.SUCCESS,
                filters={"top_k": top_k},
                metadata={"request_id": request_id}
            )
            
            return formatted_response.to_dict()
            
        except Exception as e:
            self.logger.error(f"Error searching claims data: {e}")
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            from lib.result_formatters import ResultFormatter, ResultStatus
            error_result = ResultFormatter.format_search_result(
                query=query,
                search_type="vector",
                results=[],
                search_time_ms=processing_time,
                status=ResultStatus.ERROR,
                error=e,
                metadata={"request_id": request_id}
            )
            return error_result.to_dict()
    
    async def get_agent_status(self) -> Dict[str, Any]:
        """
        Get status of all agents and MCP servers
        
        Returns:
            Status information
        """
        try:
            status = {
                "timestamp": datetime.now().isoformat(),
                "agents_available": self.agent_coordinator is not None,
                "mcp_client_available": self.mcp_client is not None
            }
            
            if self.mcp_client:
                # Check MCP server health
                health_status = await self.mcp_client.health_check()
                status["mcp_servers"] = health_status
                
                # Get available tools
                available_tools = await self.mcp_client.get_available_tools()
                status["available_tools"] = available_tools
            
            return status
            
        except Exception as e:
            self.logger.error(f"Error getting agent status: {e}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def close(self):
        """Close all connections and cleanup"""
        try:
            if self.mcp_client:
                await self.mcp_client.close()
            
            self.logger.info("Agentic Claims Pipeline closed successfully")
            
        except Exception as e:
            self.logger.error(f"Error closing pipeline: {e}")
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()


async def main():
    """Main function for testing the agentic pipeline"""
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    
    # Configuration
    config = {
        'source_dir': PROJECT_ROOT / "source_output_files",
        'output_dir': PROJECT_ROOT / "agentic_output",
        'vector_db_type': 'pinecone',
        'index_name': 'claims-embeddings-agentic'
    }
    
    # Initialize and test the pipeline
    async with AgenticClaimsPipeline(config=config) as pipeline:
        
        # Get agent status
        status = await pipeline.get_agent_status()
        logger.info(f"Agent Status: {status}")
        
        # Test file processing if files exist
        source_files = list(pipeline.source_dir.glob("*.txt"))
        if source_files:
            test_file = str(source_files[0])
            logger.info(f"Testing with file: {test_file}")
            
            result = await pipeline.process_single_file(test_file)
            logger.info(f"Processing result: {result}")
        else:
            logger.info("No source files found for testing")
        
        # Test search functionality
        search_result = await pipeline.search_claims_data("property damage")
        logger.info(f"Search result: {search_result}")


if __name__ == "__main__":
    asyncio.run(main())