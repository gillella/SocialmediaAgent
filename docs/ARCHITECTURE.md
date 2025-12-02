# 🏗️ System Architecture

## Overview

AISMM (AI Social Media Manager) is built on a **multi-agent architecture** using LangGraph, with a **Generative UI** approach that dynamically renders UI components based on the conversation context and task at hand. The system follows **12-Factor Agent** principles and includes comprehensive **observability** through the evaluation stack.

---

## Core Architectural Principles

### 1. Agent-Centric Design
The system is organized around specialized agents, each responsible for a domain:

```
                    ┌─────────────────────────┐
                    │    User Query/Task      │
                    └───────────┬─────────────┘
                                │
                    ┌───────────▼─────────────┐
                    │   Supervisor Agent      │
                    │  (Route & Orchestrate)  │
                    └───────────┬─────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
┌───────▼───────┐       ┌───────▼───────┐       ┌───────▼───────┐
│Content Agent  │       │Schedule Agent │       │Analytics Agent│
│- Write posts  │       │- Plan timing  │       │- Generate     │
│- Edit content │       │- Manage queue │       │  insights     │
│- Adapt format │       │- Auto-post    │       │- Visualize    │
└───────────────┘       └───────────────┘       └───────────────┘
        │                       │                       │
        └───────────────────────┼───────────────────────┘
                                │
                    ┌───────────▼─────────────┐
                    │    Memory System        │
                    │ Semantic | Episodic |   │
                    │      Procedural         │
                    └─────────────────────────┘
```

### 2. Generative UI (AG-UI) Pattern

Instead of static UI pages, components are **generated dynamically** based on the agent's current task:

```typescript
// Agent emits UI component specification
{
  "type": "ui_component",
  "component": "ContentEditor",
  "props": {
    "platform": "linkedin",
    "initialContent": "...",
    "suggestions": ["..."],
    "maxLength": 3000
  }
}

// Frontend renders the appropriate component
<ContentEditor 
  platform="linkedin"
  initialContent="..."
  suggestions={[...]}
  maxLength={3000}
/>
```

### 3. Streaming-First Communication

All agent-to-frontend communication uses **streaming** for real-time updates:

```
┌─────────────────────────────────────────────────────────────┐
│                    Streaming Protocol                        │
├─────────────────────────────────────────────────────────────┤
│  1. Agent Progress   → Real-time task status updates        │
│  2. LLM Tokens       → Character-by-character text stream   │
│  3. Custom Events    → UI component instructions            │
│  4. Tool Calls       → Tool execution status                │
└─────────────────────────────────────────────────────────────┘
```

### 4. Protocol Integration (MCP & A2A)

```
┌──────────────────────────────────────────────────────────────────┐
│                     Protocol Architecture                         │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────────────┐     ┌────────────────────────────┐  │
│  │      MCP Server        │     │        A2A Server           │  │
│  │    /mcp endpoint       │     │   /a2a/* endpoints          │  │
│  │                        │     │                              │  │
│  │  • Exposes AISMM       │     │  • Agent discovery           │  │
│  │    agents as tools     │     │  • Task delegation           │  │
│  │  • Claude, Cursor      │     │  • Multi-agent collab        │  │
│  │    can use our agents  │     │  • JSON-RPC 2.0              │  │
│  └────────────────────────┘     └────────────────────────────┘  │
│                │                              │                   │
│                └──────────────┬───────────────┘                  │
│                               │                                   │
│  ┌────────────────────────────▼────────────────────────────────┐ │
│  │                   MCP Client                                 │ │
│  │  Connect to external MCP servers:                           │ │
│  │  • Twitter API server                                        │ │
│  │  • LinkedIn API server                                       │ │
│  │  • Image generation server                                   │ │
│  │  • Analytics services                                        │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

### 5. Observability & Evaluation

```
┌──────────────────────────────────────────────────────────────────┐
│                  12-Factor Agent Evaluation Stack                 │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                   OpenTelemetry Layer                        │ │
│  │         All traces flow through OTEL instrumentation        │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                              │                                    │
│        ┌─────────────────────┼─────────────────────┐             │
│        │                     │                     │             │
│  ┌─────▼─────┐         ┌─────▼─────┐         ┌─────▼─────┐      │
│  │ Langfuse  │         │   RAGAS   │         │  TruLens  │      │
│  │           │         │           │         │           │      │
│  │ • Tracing │         │ • Context │         │ • Ground- │      │
│  │ • Prompts │         │   Recall  │         │   edness  │      │
│  │ • Costs   │         │ • Faith-  │         │ • Hallu-  │      │
│  │ • A/B     │         │   fulness │         │   cination│      │
│  │   Tests   │         │ • Relevancy│        │ • Feedback│      │
│  └───────────┘         └───────────┘         └───────────┘      │
│        │                     │                     │             │
│        └─────────────────────┼─────────────────────┘             │
│                              │                                    │
│                    ┌─────────▼─────────┐                         │
│                    │  Phoenix (Arize)  │                         │
│                    │                   │                         │
│                    │ • Embeddings Viz  │                         │
│                    │ • Anomaly Detect  │                         │
│                    │ • Drift Monitor   │                         │
│                    └───────────────────┘                         │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## Agent State Schema

All agents share a unified state schema following 12-Factor principles:

```python
from typing import TypedDict, Annotated, List, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """Unified agent state - single source of truth."""
    
    # ===========================================
    # Core Conversation (Short-term Memory)
    # ===========================================
    messages: Annotated[List[BaseMessage], add_messages]
    
    # ===========================================
    # Task Context
    # ===========================================
    current_task: Optional[str]
    task_stage: Optional[str]
    assigned_agent: Optional[str]
    
    # ===========================================
    # Long-term Memory Integration
    # ===========================================
    
    # Semantic Memory - Facts & Knowledge
    user_profile: dict  # User preferences, brand voice, etc.
    
    # Episodic Memory - Past Experiences
    agent_experiences: List[dict]  # Few-shot examples, past tasks
    
    # Procedural Memory - Instructions
    agent_instructions: str  # Current system prompt/rules
    
    # ===========================================
    # UI State (AG-UI)
    # ===========================================
    ui_components: List[dict]  # Active UI components
    pending_user_input: Optional[dict]  # Awaiting user action
    
    # ===========================================
    # Domain-Specific Data
    # ===========================================
    draft_content: Optional[dict]
    scheduled_posts: List[dict]
    analytics_data: Optional[dict]
```

---

## Memory Architecture

### Memory Types

| Type | Scope | Purpose | Storage |
|------|-------|---------|---------|
| **Short-term** | Thread | Conversation context | LangGraph Checkpointer |
| **Semantic** | Cross-thread | Facts, user profiles | LangGraph Store |
| **Episodic** | Cross-thread | Past experiences, few-shot | LangGraph Store |
| **Procedural** | Cross-thread | Agent instructions | LangGraph Store |

### Memory Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        Memory System                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  User Request → Agent                                            │
│       │                                                          │
│       ├─── 1. Load Short-term (thread messages)                  │
│       │         ↓                                                │
│       ├─── 2. Retrieve Semantic (user profile, knowledge)       │
│       │         ↓                                                │
│       ├─── 3. Recall Episodic (similar past tasks)              │
│       │         ↓                                                │
│       └─── 4. Apply Procedural (current instructions)           │
│                 ↓                                                │
│           Agent Execution                                        │
│                 │                                                │
│       ┌─────────┴─────────┐                                     │
│       ▼                   ▼                                     │
│  Update Memory       Update Memory                              │
│  (Hot Path)          (Background)                               │
│  - Checkpointer      - Store semantic                           │
│  - Immediate         - Log episodic                             │
│                      - Refine procedural                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Architecture

### Post Creation Flow

```
┌─────────────────────────────────────────────────────────────┐
│                        User Request                          │
│         "Create a LinkedIn post about our new feature"       │
└───────────────────────────────────────────────────────────┬─┘
                                                            │
┌───────────────────────────────────────────────────────────▼─┐
│                     Supervisor Agent                         │
│  Intent: content_creation                                    │
│  Platform: linkedin                                          │
│  Action: route_to_content_agent                              │
└───────────────────────────────────────────────────────────┬─┘
                                                            │
┌───────────────────────────────────────────────────────────▼─┐
│                      Content Agent                           │
│  1. Load user profile (semantic memory)                      │
│  2. Recall similar tasks (episodic memory)                   │
│  3. Apply brand voice (procedural memory)                    │
│  4. Generate initial draft                                   │
│  5. Emit UI components                                       │
│  6. Wait for approval (human-in-the-loop)                   │
└───────────────────────────────────────────────────────────┬─┘
                                                            │
                    ┌───────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Receives                         │
├─────────────────────────────────────────────────────────────┤
│  Stream Event 1: { type: "text", content: "I'll help..." }  │
│  Stream Event 2: { type: "ui", component: "ContentEditor"}  │
│  Stream Event 3: { type: "ui", component: "PostPreview" }   │
└─────────────────────────────────────────────────────────────┘
```

### Human-in-the-Loop Pattern

```python
from langgraph.types import interrupt

async def content_creation_node(state: AgentState):
    # Generate initial content
    draft = await generate_content(state)
    
    # Emit UI component and wait for user input
    user_response = interrupt({
        "type": "content_review",
        "component": "ContentEditor",
        "props": {
            "content": draft,
            "platform": state["platform"],
            "editable": True
        },
        "message": "Please review and edit the content."
    })
    
    # Process user response
    if user_response["action"] == "approve":
        return {"draft_content": user_response["content"]}
    else:
        return {"messages": [HumanMessage(content=user_response["feedback"])]}
```

---

## Docker Infrastructure

### Service Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     Docker Compose Stack                          │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                    Core Services                             │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │ │
│  │  │ Frontend │  │ Backend  │  │ Postgres │  │  Redis   │   │ │
│  │  │  :3000   │  │  :2024   │  │  :5432   │  │  :6379   │   │ │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                  Evaluation Stack                            │ │
│  │  ┌──────────────────────┐  ┌────────────────────────────┐  │ │
│  │  │  Langfuse  :3001     │  │   Phoenix (Arize)  :6006   │  │ │
│  │  └──────────────────────┘  └────────────────────────────┘  │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                  MCP Servers (Optional)                      │ │
│  │  ┌───────────────────┐  ┌────────────────────────────────┐ │ │
│  │  │ mcp-twitter :8001 │  │   mcp-linkedin :8002          │ │ │
│  │  └───────────────────┘  └────────────────────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                   Dev Tools (Optional)                       │ │
│  │  ┌───────────────────┐  ┌────────────────────────────────┐ │ │
│  │  │  pgAdmin  :5050   │  │  Redis Commander :8081         │ │ │
│  │  └───────────────────┘  └────────────────────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│                    Network: aismm-network                        │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

### Container Specifications

| Service | Image | Ports | Purpose |
|---------|-------|-------|---------|
| `frontend` | Custom (Next.js) | 3000 | Web application |
| `backend` | Custom (LangGraph) | 2024 | Agent server |
| `postgres` | postgres:16-alpine | 5432 | Primary database |
| `redis` | redis:7-alpine | 6379 | Cache & queues |
| `langfuse` | langfuse/langfuse | 3001 | Observability |
| `phoenix` | arizephoenix/phoenix | 6006 | Embeddings viz |

---

## Security Architecture

### Authentication Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │────▶│  Auth API   │────▶│  Database   │
│             │     │  (NextAuth) │     │             │
└─────────────┘     └─────────────┘     └─────────────┘
       │                   │
       │                   │ JWT Token
       │                   ▼
       │            ┌─────────────┐
       └───────────▶│  LangGraph  │
         Authenticated│  Server    │
         Request      └─────────────┘
```

### Protocol Security

| Protocol | Authentication | Method |
|----------|---------------|--------|
| MCP | OAuth 2.0 | Bearer tokens |
| A2A | OAuth 2.0 | Client credentials |
| API | JWT | NextAuth session |

---

## Monitoring & Observability

### Metrics Pipeline

```python
# All metrics flow through unified pipeline
METRICS_CONFIG = {
    # Agent Performance
    "agent.latency": {"unit": "ms", "alert_threshold": 5000},
    "agent.token_usage": {"unit": "tokens", "track_cost": True},
    "agent.error_rate": {"unit": "percent", "alert_threshold": 5},
    
    # Quality Metrics (from Evaluation Stack)
    "eval.faithfulness": {"source": "ragas", "alert_threshold": 0.7},
    "eval.groundedness": {"source": "trulens", "alert_threshold": 0.8},
    "eval.hallucination_rate": {"source": "trulens", "alert_threshold": 0.05},
    
    # Business Metrics
    "posts.scheduled": {"unit": "count"},
    "posts.published": {"unit": "count"},
    "engagement.total": {"unit": "count"},
}
```

### Dashboard Access

| Dashboard | URL | Purpose |
|-----------|-----|---------|
| Langfuse | http://localhost:3001 | Traces, costs, experiments |
| Phoenix | http://localhost:6006 | Embeddings, anomalies |
| LangSmith | https://smith.langchain.com | Deep debugging (optional) |

---

## Performance Considerations

### Caching Strategy

```python
CACHE_CONFIG = {
    # Social API responses (rate limit protection)
    "social_api": {"ttl": 300, "backend": "redis"},
    
    # LLM responses (cost reduction)
    "llm_cache": {"ttl": 3600, "backend": "redis"},
    
    # Analytics data
    "analytics": {"ttl": 900, "backend": "redis"},
    
    # Content suggestions
    "suggestions": {"ttl": 86400, "backend": "redis"},
}
```

### Rate Limiting

```python
RATE_LIMITS = {
    "twitter": {"posts_per_day": 50, "api_calls_per_15min": 450},
    "linkedin": {"posts_per_day": 25, "api_calls_per_day": 100},
    "instagram": {"posts_per_day": 25, "api_calls_per_hour": 200},
}
```

---

## References

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [12 Factor Agents](https://github.com/humanlayer/12-factor-agents)
- [Langfuse](https://langfuse.com/docs)
- [Phoenix (Arize)](https://docs.arize.com/phoenix)
