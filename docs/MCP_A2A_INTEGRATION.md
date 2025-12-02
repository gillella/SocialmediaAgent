# MCP & A2A Integration Architecture

## Overview

This document outlines the integration of **Model Context Protocol (MCP)** and **Agent-to-Agent (A2A)** protocols into the AI Social Media Manager, enabling interoperability with external tools and collaborative agent ecosystems.

---

## Model Context Protocol (MCP)

### What is MCP?

MCP is an open protocol (developed by Anthropic) that standardizes how AI models and agents connect to external tools, APIs, and data sources. It provides:

- **Structured Tool Discovery**: Tools expose their capabilities in a model-agnostic format
- **Standardized Invocation**: Consistent way to pass inputs and receive outputs
- **Transport Flexibility**: Supports stdio, SSE, and Streamable HTTP

### LangGraph MCP Integration

LangGraph Server natively implements MCP at the `/mcp` endpoint, automatically exposing our agents as MCP tools.

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Architecture                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐     ┌──────────────────────────────┐  │
│  │   MCP Clients    │     │    External MCP Servers       │  │
│  │ (Claude, Cursor) │────▶│  - Social Media APIs          │  │
│  │                  │     │  - Analytics Services          │  │
│  └────────┬─────────┘     │  - Content Generation          │  │
│           │               └──────────────────────────────┘  │
│           │                              ▲                   │
│           ▼                              │                   │
│  ┌────────────────────────────────────────────────────┐     │
│  │              LangGraph Server                       │     │
│  │  ┌─────────────────────────────────────────────┐   │     │
│  │  │  /mcp Endpoint (Streamable HTTP)            │   │     │
│  │  │  - Exposes AISMM agents as MCP tools        │   │     │
│  │  │  - Handles authentication via OAuth 2.0     │   │     │
│  │  └─────────────────────────────────────────────┘   │     │
│  │                                                     │     │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │     │
│  │  │ Content  │  │Scheduling│  │    Analytics     │  │     │
│  │  │  Agent   │  │  Agent   │  │      Agent       │  │     │
│  │  └──────────┘  └──────────┘  └──────────────────┘  │     │
│  └────────────────────────────────────────────────────┘     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Configuration

Update `langgraph.json` to expose agents via MCP:

```json
{
  "dependencies": ["."],
  "graphs": {
    "content_agent": {
      "path": "./agents/content_agent.py:agent",
      "name": "Content Creation Agent",
      "description": "AI-powered content creation for social media posts"
    },
    "scheduling_agent": {
      "path": "./agents/scheduling_agent.py:agent", 
      "name": "Scheduling Agent",
      "description": "Smart scheduling and automation for social media"
    },
    "analytics_agent": {
      "path": "./agents/analytics_agent.py:agent",
      "name": "Analytics Agent",
      "description": "Performance analytics and insights"
    },
    "supervisor": {
      "path": "./graphs/main_graph.py:workflow",
      "name": "Social Media Manager",
      "description": "Orchestrates all social media management tasks"
    }
  },
  "env": ".env"
}
```

### Using External MCP Tools

Connect to external MCP servers for additional capabilities:

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

# MCP Server configurations
MCP_SERVERS = {
    # Social Media APIs via MCP
    "twitter": {
        "url": "http://mcp-twitter-server:8000/sse",
        "transport": "sse",
    },
    "linkedin": {
        "url": "http://mcp-linkedin-server:8000/sse",
        "transport": "sse",
    },
    # Analytics services
    "analytics": {
        "command": "python",
        "args": ["/path/to/analytics_mcp_server.py"],
        "transport": "stdio",
    },
    # Image generation
    "image_gen": {
        "url": "http://mcp-image-server:8000/sse",
        "transport": "sse",
    }
}

async with MultiServerMCPClient(MCP_SERVERS) as client:
    tools = client.get_tools()
    agent = create_react_agent(model, tools)
```

---

## Agent-to-Agent (A2A) Protocol

### What is A2A?

A2A (developed by Google) enables direct communication between AI agents using JSON-RPC 2.0. Key features:

- **Agent Discovery**: Agents advertise capabilities via Agent Cards
- **Task Delegation**: Standardized task management and monitoring
- **Collaboration**: Multi-agent workflows across different systems

### A2A Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    A2A Architecture                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │               Agent Registry                         │    │
│  │  ┌──────────────────────────────────────────────┐   │    │
│  │  │           Agent Cards Directory               │   │    │
│  │  │  - Agent capabilities                         │   │    │
│  │  │  - Contact endpoints                          │   │    │
│  │  │  - Authentication requirements                │   │    │
│  │  └──────────────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────────────┘    │
│                           │                                  │
│           ┌───────────────┼───────────────┐                 │
│           ▼               ▼               ▼                 │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │   Content    │ │  External    │ │  Third-party │        │
│  │    Agent     │◀─▶│   Agent     │◀─▶│    Agent    │        │
│  │   (AISMM)    │ │ (Partner)    │ │  (Ecosystem) │        │
│  └──────────────┘ └──────────────┘ └──────────────┘        │
│         │                 │                 │               │
│         └─────────────────┴─────────────────┘               │
│                           │                                  │
│                    JSON-RPC 2.0                             │
│                    Task Management                          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Agent Card Definition

```json
{
  "name": "aismm-content-agent",
  "version": "1.0.0",
  "description": "AI-powered content creation for social media",
  "url": "https://api.aismm.example/a2a",
  "capabilities": [
    "content-generation",
    "content-optimization",
    "hashtag-suggestion",
    "multi-platform-adaptation"
  ],
  "authentication": {
    "type": "oauth2",
    "flows": ["client_credentials"]
  },
  "endpoints": {
    "tasks": "/a2a/tasks",
    "status": "/a2a/status",
    "results": "/a2a/results"
  }
}
```

### A2A Task Flow

```python
# A2A Task Request
{
    "jsonrpc": "2.0",
    "method": "tasks/create",
    "params": {
        "task_type": "content-generation",
        "input": {
            "topic": "Product launch announcement",
            "platforms": ["twitter", "linkedin"],
            "tone": "professional"
        },
        "callback_url": "https://requester.example/callback"
    },
    "id": "task-12345"
}

# A2A Task Response
{
    "jsonrpc": "2.0",
    "result": {
        "task_id": "task-12345",
        "status": "accepted",
        "estimated_completion": "2024-01-15T10:00:00Z"
    },
    "id": "task-12345"
}
```

---

## MCP + A2A: Unified Integration

### Combined Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                  Unified MCP + A2A Architecture                   │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                    AISMM Platform                            │ │
│  │                                                               │ │
│  │  ┌─────────────────┐     ┌─────────────────────────────┐    │ │
│  │  │   MCP Server    │     │      A2A Server              │    │ │
│  │  │  /mcp endpoint  │     │  /a2a/... endpoints          │    │ │
│  │  │                 │     │                               │    │ │
│  │  │  Exposes tools  │     │  Agent discovery & tasks     │    │ │
│  │  │  for LLM use    │     │  Agent collaboration          │    │ │
│  │  └────────┬────────┘     └──────────┬──────────────────┘    │ │
│  │           │                          │                       │ │
│  │           └──────────┬───────────────┘                       │ │
│  │                      ▼                                        │ │
│  │  ┌──────────────────────────────────────────────────────┐   │ │
│  │  │              Agent Orchestrator                       │   │ │
│  │  │                                                        │   │ │
│  │  │  ┌─────────┐  ┌──────────┐  ┌────────────────────┐   │   │ │
│  │  │  │Content  │  │Scheduling│  │    Analytics       │   │   │ │
│  │  │  │ Agent   │  │  Agent   │  │      Agent         │   │   │ │
│  │  │  └─────────┘  └──────────┘  └────────────────────┘   │   │ │
│  │  │                                                        │   │ │
│  │  └──────────────────────────────────────────────────────┘   │ │
│  │                                                               │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│                    External Integrations                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │   External  │  │  Partner    │  │    Third-party          │  │
│  │  MCP Tools  │  │   Agents    │  │    Services             │  │
│  │  (Twitter,  │  │   (A2A)     │  │    (APIs)               │  │
│  │  LinkedIn)  │  │             │  │                         │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

### Implementation Priority

1. **Phase 1**: Implement MCP server endpoint (native LangGraph support)
2. **Phase 2**: Add MCP client for external tool integration
3. **Phase 3**: Implement A2A server for agent discovery
4. **Phase 4**: Add A2A client for cross-agent collaboration

---

## Security Considerations

### Authentication

| Protocol | Method | Implementation |
|----------|--------|----------------|
| MCP | OAuth 2.0 | Bearer tokens via LangGraph auth |
| A2A | OAuth 2.0 | Client credentials flow |
| Both | API Keys | For development/testing |

### Best Practices

1. **Rate Limiting**: Implement request throttling
2. **Input Validation**: Sanitize all external inputs
3. **Audit Logging**: Track all protocol interactions
4. **Encryption**: TLS 1.3 for all communications
5. **Scope Control**: Limit tool/agent permissions

---

## Next Steps

1. Update `pyproject.toml` with MCP dependencies
2. Create MCP tool definitions for social media APIs
3. Implement A2A server endpoints
4. Add authentication middleware
5. Create integration tests

