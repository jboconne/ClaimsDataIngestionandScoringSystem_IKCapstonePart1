# LLM Assisted Claims Submission Agentic AI Program

## Overview

The Claims Processing System integrates advanced **Agentic AI** capabilities using **LangChain**, **LangGraph**, and **MCP (Model Context Protocol)** servers to provide intelligent, autonomous claims processing with access to fictitious property & casualty (P&C) policy data sources.

## 🚀 New Agentic Features

### Multi-Agent Architecture
- **Policy Retrieval Agent**: Searches and retrieves relevant policy information
- **Claims Processing Agent**: Analyzes claims with fraud detection and loss estimation
- **Underwriting Agent**: Provides risk assessment and settlement recommendations
- **Agent Coordinator**: Orchestrates workflows using LangGraph state machines

### MCP Integration
- **Policy MCP Server**: Provides access to fictitious P&C policy database
- **Claims MCP Server**: Offers loss estimation and fraud analysis services
- **Underwriting MCP Server**: Delivers risk assessment and settlement analysis

### Intelligent Workflows
- **LangGraph Coordination**: State-based workflow management
- **Autonomous Processing**: Agents work together to process claims end-to-end
- **Context Preservation**: Maintains state across agent interactions
- **Error Handling**: Graceful degradation and error recovery

## 📁 Enhanced Project Structure

```
LLM_Assisted_Claims_Submission_Agentic_AI_Program/
├── agents/                              # NEW: Agentic AI agents
│   ├── __init__.py
│   ├── policy_agent.py                 # Policy retrieval agent
│   ├── claims_agent.py                 # Claims processing agent
│   ├── underwriting_agent.py           # Underwriting analysis agent
│   └── graph_coordinator.py            # LangGraph workflow coordinator
├── mcp_servers/                        # NEW: MCP servers for external data
│   ├── __init__.py
│   ├── mcp_client.py                   # MCP client interface
│   ├── policy_server.py                # Policy data MCP server
│   ├── claims_server.py                # Claims analysis MCP server
│   └── underwriting_server.py          # Underwriting MCP server
├── policy_data/                        # NEW: Fictitious policy data
├── lib/                                # Original core library modules
│   ├── file_text_extractor.py
│   ├── embeddings_generator.py
│   ├── vector_database.py
│   └── search_api.py
├── templates/                          # Enhanced web interface
│   ├── index.html                      # Original interface
│   └── agentic_index.html              # NEW: Enhanced agentic interface
├── agentic_claims_pipeline.py          # NEW: Main agentic pipeline
├── agentic_web_app.py                  # NEW: Enhanced web application
├── run_mcp_servers.py                  # NEW: MCP servers launcher
├── requirements.txt                    # Updated with agentic dependencies
└── README_AGENTIC.md                   # This documentation
```

## 🛠️ Installation & Setup

### 1. Prerequisites

All original prerequisites plus:
- **Python 3.8+** with asyncio support
- **FastAPI** and **Uvicorn** for MCP servers
- **LangChain** and **LangGraph** for agentic workflows

### 2. Install Dependencies

```bash
# Install all dependencies including new agentic ones
pip install -r requirements.txt
```

### 3. Environment Setup

Set up environment variables for various services:

```bash
# Vector Database (existing)
export VECTOR_DB_TYPE=pinecone
export PINECONE_API_KEY=your_api_key_here

# MCP Server URLs (optional - defaults to localhost)
export POLICY_SERVER_URL=http://localhost:8001
export CLAIMS_SERVER_URL=http://localhost:8002
export UNDERWRITING_SERVER_URL=http://localhost:8003

# Language Model APIs (optional)
export OPENAI_API_KEY=your_openai_key_here
export ANTHROPIC_API_KEY=your_anthropic_key_here
```

## 🚀 Quick Start Guide

### 1. Start MCP Servers

First, launch all MCP servers that provide external data access:

```bash
# Start all MCP servers (runs on ports 8001, 8002, 8003)
python run_mcp_servers.py
```

This will start:
- **Policy Server** on `http://localhost:8001`
- **Claims Server** on `http://localhost:8002`  
- **Underwriting Server** on `http://localhost:8003`

### 2. Start the Enhanced Web Application

```bash
# Start the agentic web interface
python agentic_web_app.py
```

Navigate to `http://localhost:5000` to access the enhanced interface.

### 3. Test the Agentic Pipeline

```bash
# Test the pipeline programmatically
python agentic_claims_pipeline.py
```

## 🔧 Usage Examples

### Web Interface Usage

1. **System Status**: Check if all agents and MCP servers are running
2. **File Processing**: Upload claims documents for agentic processing
3. **AI Agents**: Interact directly with individual agents
4. **Workflow**: Execute complete agentic workflows

### Programmatic Usage

```python
import asyncio
from agentic_claims_pipeline import AgenticClaimsPipeline

async def main():
    config = {
        'vector_db_type': 'pinecone',
        'index_name': 'claims-agentic'
    }
    
    async with AgenticClaimsPipeline(config=config) as pipeline:
        # Process a single file
        result = await pipeline.process_single_file("path/to/claim.pdf")
        
        # Search claims data
        search_result = await pipeline.search_claims_data("property damage")
        
        # Get agent status
        status = await pipeline.get_agent_status()

asyncio.run(main())
```

### Individual Agent Usage

```python
from agents.policy_agent import PolicyRetrievalAgent
from mcp_servers.mcp_client import MCPClient

# Initialize MCP client and agent
mcp_client = MCPClient()
policy_agent = PolicyRetrievalAgent(mcp_client)

# Search for policies
policies = await policy_agent.search_policies("Acme Manufacturing")

# Get policy details
details = await policy_agent.get_policy_details("CPP-123456789")
```

## 🤖 Agent Capabilities

### Policy Retrieval Agent
- **Policy Search**: Find policies by company name, policy number, or other criteria
- **Policy Details**: Retrieve comprehensive policy information
- **Coverage Analysis**: Analyze coverage in context of specific claims
- **Policy Comparison**: Compare multiple policies for the same insured

### Claims Processing Agent  
- **Document Extraction**: Extract claim information from uploaded documents
- **Fraud Detection**: Analyze claims for potential fraud indicators
- **Loss Estimation**: Estimate claim values using industry benchmarks
- **Policy Correlation**: Link claims to relevant policies automatically

### Underwriting Agent
- **Risk Assessment**: Evaluate risk factors for policies and claims
- **Settlement Analysis**: Recommend settlement strategies and amounts
- **Policy Review**: Review coverage applicability and exclusions
- **Renewal Evaluation**: Assess policies for renewal considerations

### Agent Coordinator (LangGraph)
- **Workflow Orchestration**: Manages complex multi-step processing
- **State Management**: Maintains context across agent interactions
- **Error Recovery**: Handles failures and provides fallback options
- **Parallel Processing**: Coordinates multiple agents simultaneously

## 🔌 MCP Server APIs

### Policy Server (Port 8001)
```bash
# Health check
GET http://localhost:8001/health

# Search policies
POST http://localhost:8001/search
{
  "tool": "policy_search",
  "parameters": {"query": "Acme Corp", "limit": 10}
}

# Get policy details
POST http://localhost:8001/details
{
  "tool": "policy_details", 
  "parameters": {"policy_number": "CPP-123456789"}
}
```

### Claims Server (Port 8002)
```bash
# Estimate loss
POST http://localhost:8002/estimate
{
  "tool": "loss_estimation",
  "parameters": {"claim_details": "Fire damage to warehouse"}
}

# Analyze fraud
POST http://localhost:8002/fraud
{
  "tool": "fraud_analysis",
  "parameters": {"claim_data": "Claim details..."}
}
```

### Underwriting Server (Port 8003)
```bash
# Risk assessment
POST http://localhost:8003/risk
{
  "tool": "risk_assessment",
  "parameters": {"data": "Risk assessment data..."}
}

# Settlement analysis
POST http://localhost:8003/settlement
{
  "tool": "settlement_analysis", 
  "parameters": {"data": "Settlement data..."}
}
```

## 📊 Workflow Examples

### Complete Claims Processing Workflow

The system automatically orchestrates the following workflow:

1. **Extract Claims** → Extract text and structured data from uploaded documents
2. **Retrieve Policies** → Find and analyze relevant policies  
3. **Process Claims** → Perform fraud detection and loss estimation
4. **Underwriting Analysis** → Risk assessment and settlement recommendations
5. **Final Review** → Generate comprehensive recommendations

### Example Workflow Output

```json
{
  "workflow_id": "workflow_20241211_143052",
  "final_recommendation": "✅ Standard processing completed - proceed with normal claim handling",
  "processing_summary": {
    "files_processed": 1,
    "policies_found": 2,
    "errors_encountered": 0,
    "processing_duration": "45.23 seconds"
  },
  "claims_assessment": {
    "fraud_analysis": "LOW risk detected",
    "estimated_loss": "$25,750.00",
    "recommended_reserves": "$30,000.00"
  },
  "underwriting_analysis": {
    "risk_score": 45,
    "settlement_recommendation": "$24,000 - $28,000",
    "renewal_impact": "Minimal premium impact expected"
  }
}
```

## ⚙️ Configuration

### Pipeline Configuration
```python
config = {
    'source_dir': 'path/to/source/files',
    'output_dir': 'path/to/output', 
    'vector_db_type': 'pinecone',  # or 'weaviate'
    'index_name': 'claims-embeddings-agentic',
    'policy_server_url': 'http://localhost:8001',
    'claims_server_url': 'http://localhost:8002',
    'underwriting_server_url': 'http://localhost:8003'
}
```

### MCP Server Configuration
- **Policy Server**: Manages 50 fictitious P&C policies
- **Claims Server**: Provides industry-standard loss estimation
- **Underwriting Server**: Delivers risk scoring and settlement analysis

## 🔍 Testing & Validation

### Unit Testing
```bash
# Run tests for agents
python -m pytest tests/test_agents.py

# Run tests for MCP servers  
python -m pytest tests/test_mcp_servers.py

# Run integration tests
python -m pytest tests/test_integration.py
```

### Manual Testing
1. Start MCP servers: `python run_mcp_servers.py`
2. Start web app: `python agentic_web_app.py`
3. Upload test files through the web interface

4. Verify agent interactions and results

## 🚨 Troubleshooting

### Common Issues

1. **MCP Servers Not Starting**
   - Check if ports 8001-8003 are available
   - Verify Python dependencies are installed
   - Review server logs for specific errors

2. **Agents Not Available**
   - Ensure MCP servers are running
   - Check network connectivity
   - Verify MCP client configuration

3. **Web Interface Issues**
   - Check if Flask app is running on port 5000
   - Clear browser cache
   - Review browser console for JavaScript errors

4. **Workflow Failures**
   - Verify all agents are initialized
   - Check agent status via `/api/status` endpoint
   - Review processing logs for errors

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Run with debug output
python agentic_web_app.py --debug
```

## 🔄 Comparison with Base System

| Feature | Base System | Agentic System |
|---------|-------------|----------------|
| Processing | Sequential | Agent-coordinated |
| Intelligence | Rule-based | AI-powered decisions |
| Data Sources | Local files | MCP servers + local |
| Workflow | Linear | Graph-based (LangGraph) |
| Policy Integration | Manual lookup | Automated retrieval |
| Fraud Detection | Basic patterns | AI analysis |
| Settlement | Manual calculation | Intelligent recommendations |
| Scalability | Limited | Multi-agent parallel |

## 📈 Performance Considerations

- **Agent Coordination**: LangGraph provides efficient state management
- **Parallel Processing**: Multiple agents can work simultaneously  
- **Caching**: MCP responses are cached for performance
- **Async Operations**: All agent interactions are asynchronous
- **Resource Usage**: Monitor memory usage with multiple agents

## 🔒 Security & Privacy

- **Data Isolation**: Each MCP server operates independently
- **API Security**: All MCP endpoints use structured request/response
- **Privacy**: Fictitious data only - no real PII processed
- **Access Control**: Agents operate with defined permissions
- **Audit Trail**: All agent actions are logged

## 🛣️ Future Enhancements

1. **Additional Agents**: Regulatory compliance, document verification
2. **Enhanced MCP**: Integration with real P&C data sources
3. **ML Models**: Custom models for claims-specific tasks
4. **Real-time Processing**: Streaming workflows for large volumes
5. **Mobile Interface**: Mobile-optimized agent interactions

## 📄 License & Usage

This enhanced agentic system builds upon the original claims processing system and is provided for educational and demonstration purposes. Ensure compliance with all applicable regulations when processing insurance data.

---

**Note**: This system uses fictitious data and should not be used for actual insurance claims processing without proper validation and compliance review.