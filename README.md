# 🚀 AI Social Media Manager (AISMM)

An **AI-first, agent-centric social media management platform** inspired by FeedHive, powered by **LangGraph agents**, **AG-UI (Generative UI) components**, and production-grade observability with the **12-Factor Agent Evaluation Stack**.

## 🎯 Vision

Transform social media management from traditional UI-driven workflows to **AI-guided, conversational experiences** where users interact with intelligent agents that dynamically generate the right UI components to accomplish tasks.

## ✨ Key Differentiators

| Traditional Tools | AISMM (AI-First Approach) |
|-------------------|---------------------------|
| Fixed UI for all tasks | Dynamic UI generated based on task context |
| Users navigate menus | AI guides users through conversations |
| Manual content creation | AI-assisted content with human-in-the-loop |
| Static scheduling | Intelligent scheduling with AI optimization |
| Dashboard-centric | Agent-centric with generative interfaces |
| Siloed tools | MCP/A2A protocol integration for extensibility |
| Basic logging | Full observability with evaluation stack |

---

## 🏗️ Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                              AISMM Platform                                   │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│   ┌────────────────────────────────────────────────────────────────────────┐ │
│   │                    Frontend (Next.js + AG-UI)                           │ │
│   │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────────┐ │ │
│   │  │ Chat Panel  │  │ Dynamic UI  │  │  Generative Components          │ │ │
│   │  │(useStream)  │  │ Workspace   │  │  (ContentEditor, Calendar...)   │ │ │
│   │  └─────────────┘  └─────────────┘  └─────────────────────────────────┘ │ │
│   └──────────────────────────────┬─────────────────────────────────────────┘ │
│                                  │ WebSocket/SSE Streaming                    │
│   ┌──────────────────────────────┴─────────────────────────────────────────┐ │
│   │                      LangGraph Agent Server                             │ │
│   │  ┌───────────────────────────────────────────────────────────────────┐ │ │
│   │  │                    Multi-Agent Supervisor                          │ │ │
│   │  │  ┌──────────┐  ┌──────────────┐  ┌────────────────────────────┐  │ │ │
│   │  │  │ Content  │  │  Scheduling  │  │       Analytics            │  │ │ │
│   │  │  │  Agent   │  │    Agent     │  │        Agent               │  │ │ │
│   │  │  └──────────┘  └──────────────┘  └────────────────────────────┘  │ │ │
│   │  │                                                                    │ │ │
│   │  │  ┌──────────────────────────────────────────────────────────────┐ │ │ │
│   │  │  │  Memory System: Semantic | Episodic | Procedural             │ │ │ │
│   │  │  └──────────────────────────────────────────────────────────────┘ │ │ │
│   │  └───────────────────────────────────────────────────────────────────┘ │ │
│   │                                                                         │ │
│   │  ┌──────────────────┐  ┌───────────────────────────────────────────┐  │ │
│   │  │   MCP Server     │  │            A2A Server                      │  │ │
│   │  │   /mcp endpoint  │  │     Agent Discovery & Collaboration       │  │ │
│   │  └──────────────────┘  └───────────────────────────────────────────┘  │ │
│   └────────────────────────────────────────────────────────────────────────┘ │
│                                                                               │
│   ┌────────────────────────────────────────────────────────────────────────┐ │
│   │                  12-Factor Agent Evaluation Stack                       │ │
│   │  ┌──────────┐  ┌─────────┐  ┌──────────┐  ┌──────────────────────┐   │ │
│   │  │ Langfuse │  │  RAGAS  │  │ TruLens  │  │  Phoenix (Arize)     │   │ │
│   │  │ Telemetry│  │Retrieval│  │Faithfulness│ │Embeddings Viz       │   │ │
│   │  └──────────┘  └─────────┘  └──────────┘  └──────────────────────┘   │ │
│   └────────────────────────────────────────────────────────────────────────┘ │
│                                                                               │
│   ┌────────────────────────────────────────────────────────────────────────┐ │
│   │                      External Integrations                              │ │
│   │  ┌────────┐ ┌────────┐ ┌──────────┐ ┌────────┐ ┌──────────────────┐  │ │
│   │  │Twitter │ │LinkedIn│ │Instagram │ │Facebook│ │  MCP Tool Servers │  │ │
│   │  └────────┘ └────────┘ └──────────┘ └────────┘ └──────────────────┘  │ │
│   └────────────────────────────────────────────────────────────────────────┘ │
│                                                                               │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 🎨 Core Features

### 1. AI-Powered Content Creation
- **Conversational Content Generation**: Chat with AI to create posts
- **Dynamic Content Editor**: UI components appear as needed (AG-UI)
- **Multi-platform Adaptation**: Auto-adjust content for each platform
- **Image Generation Integration**: Create visuals with AI
- **Content Recycling**: AI identifies top performers for repurposing

### 2. Intelligent Scheduling
- **AI-Optimized Timing**: Smart posting time suggestions
- **Visual Calendar**: Dynamic calendar component generation
- **Bulk Scheduling**: AI-assisted batch post creation
- **Time Zone Intelligence**: Auto-adjust for global audiences

### 3. Social Inbox (Unified Engagement)
- **AI-Prioritized Messages**: Important messages surface first
- **Smart Reply Suggestions**: AI-generated response options
- **Sentiment Analysis**: Real-time mood detection
- **Automated Responses**: AI handles routine queries

### 4. Analytics & Insights
- **Conversational Analytics**: Ask questions, get visualizations
- **Dynamic Dashboards**: Charts generated on-demand
- **Performance Predictions**: AI forecasting
- **Competitor Analysis**: Automated benchmarking

### 5. MCP & A2A Integration
- **MCP Server**: Expose agents as tools for external systems
- **MCP Client**: Connect to external tool servers
- **A2A Protocol**: Agent-to-agent collaboration
- **Extensibility**: Easy integration with third-party agents

### 6. Production Observability
- **Langfuse**: Full tracing, prompt management, cost tracking
- **RAGAS**: Automated retrieval quality scoring
- **TruLens**: Hallucination and faithfulness detection
- **Phoenix**: Embeddings visualization and anomaly detection

---

## 🛠️ Technology Stack

### Backend
| Technology | Purpose |
|------------|---------|
| **Python 3.11+** | Core runtime |
| **LangGraph** | Agent orchestration framework |
| **LangChain** | LLM integrations & tools |
| **FastAPI** | API layer |
| **PostgreSQL 16** | Primary database |
| **Redis 7** | Caching & queues |
| **langchain-mcp-adapters** | MCP protocol support |

### Frontend
| Technology | Purpose |
|------------|---------|
| **Next.js 14+** | React framework |
| **TypeScript** | Type safety |
| **@langchain/langgraph-sdk** | LangGraph streaming |
| **Tailwind CSS** | Styling |
| **Framer Motion** | Animations |
| **Radix UI** | Accessible components |

### AI/LLM
| Technology | Purpose |
|------------|---------|
| **Claude 3.5 Sonnet** | Primary LLM |
| **GPT-4o** | Alternative/evaluation |
| **DALL-E 3** | Image generation |

### Evaluation Stack
| Tool | Purpose |
|------|---------|
| **Langfuse** | Telemetry, tracing, experiments |
| **RAGAS** | Retrieval quality metrics |
| **TruLens** | Faithfulness & hallucination |
| **Phoenix (Arize)** | Embeddings & anomaly detection |

### Infrastructure
| Technology | Purpose |
|------------|---------|
| **Docker** | Containerization |
| **Docker Compose** | Service orchestration |
| **LangGraph Platform** | Agent deployment |

---

## 📁 Project Structure

```
SocialmediaAgent/
├── backend/                    # LangGraph agents & API
│   ├── agents/                 # Individual agent definitions
│   │   ├── content_agent.py    # Content creation agent
│   │   ├── scheduling_agent.py # Scheduling & calendar agent
│   │   ├── analytics_agent.py  # Analytics & insights agent
│   │   ├── supervisor.py       # Multi-agent supervisor
│   │   └── state.py            # Shared agent state
│   ├── memory/                 # Memory system
│   │   ├── store.py            # Base memory store
│   │   ├── semantic.py         # Semantic memory (facts)
│   │   ├── episodic.py         # Episodic memory (experiences)
│   │   └── procedural.py       # Procedural memory (instructions)
│   ├── evaluation/             # Evaluation pipeline
│   │   ├── langfuse_tracer.py  # Langfuse integration
│   │   ├── ragas_eval.py       # RAGAS metrics
│   │   ├── trulens_eval.py     # TruLens feedback
│   │   └── pipeline.py         # Unified evaluation
│   ├── tools/                  # Agent tools
│   ├── graphs/                 # LangGraph definitions
│   │   └── main_graph.py       # Primary agent graph
│   ├── config/                 # Configuration
│   ├── Dockerfile              # Backend container
│   ├── langgraph.json          # LangGraph configuration
│   └── pyproject.toml          # Python dependencies
├── frontend/                   # Next.js application
│   ├── app/                    # App router pages
│   │   ├── page.tsx            # Home/Dashboard
│   │   └── chat/               # Main AI chat interface
│   ├── components/             # React components
│   │   ├── agui/               # AG-UI dynamic components
│   │   │   ├── ContentEditor.tsx
│   │   │   ├── PostPreview.tsx
│   │   │   ├── Calendar.tsx
│   │   │   ├── EngagementChart.tsx
│   │   │   └── MetricsCard.tsx
│   │   ├── chat/               # Chat interface components
│   │   └── DynamicUIRenderer.tsx
│   ├── hooks/                  # Custom React hooks
│   │   └── useAgentStream.ts   # LangGraph streaming hook
│   ├── Dockerfile              # Frontend container
│   └── package.json            # Node.js dependencies
├── mcp-servers/                # MCP server implementations
│   ├── twitter/                # Twitter MCP server
│   └── linkedin/               # LinkedIn MCP server
├── docs/                       # Documentation
│   ├── ARCHITECTURE.md         # System architecture
│   ├── AGENTS.md               # Agent documentation
│   ├── AGUI_COMPONENTS.md      # UI component guide
│   ├── 12_FACTOR_AGENTS.md     # 12 Factor methodology
│   ├── MEMORY_ARCHITECTURE.md  # Memory system design
│   ├── MCP_A2A_INTEGRATION.md  # Protocol integration
│   └── EVALUATION_STACK.md     # Observability setup
├── docker/                     # Docker configurations
│   └── init-db.sql             # Database initialization
├── .env.example                # Environment template
├── docker-compose.yml          # Full stack orchestration
└── README.md                   # This file
```

---

## 🐳 Docker Setup

### Prerequisites
- Docker 24+
- Docker Compose v2+

### Quick Start with Docker

```bash
# 1. Clone and enter project
cd /Users/aravindgillella/dev/active/SocialmediaAgent

# 2. Copy environment template
cp .env.example .env
# Edit .env with your API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.)

# 3. Start all services
docker compose up -d

# 4. View logs
docker compose logs -f

# 5. Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:2024
# Langfuse: http://localhost:3001
# Phoenix: http://localhost:6006
```

### Service Overview

| Service | Port | Purpose |
|---------|------|---------|
| `frontend` | 3000 | Next.js web application |
| `backend` | 2024 | LangGraph API server |
| `postgres` | 5432 | PostgreSQL database |
| `redis` | 6379 | Redis cache |
| `langfuse` | 3001 | Observability dashboard |
| `phoenix` | 6006 | Embeddings & tracing |

### Docker Profiles

```bash
# Start core services only
docker compose up -d postgres redis backend frontend

# Start with evaluation stack
docker compose up -d

# Start with MCP servers
docker compose --profile mcp up -d

# Start with dev tools (pgAdmin, Redis Commander)
docker compose --profile dev up -d

# Start everything
docker compose --profile mcp --profile dev up -d
```

### Development Mode

```bash
# Start infrastructure only (for local development)
docker compose up -d postgres redis phoenix langfuse

# Run backend locally
cd backend
pip install -e ".[dev]"
langgraph dev

# Run frontend locally  
cd frontend
npm install
npm run dev
```

---

## 🚀 Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker (for databases)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Start LangGraph development server
langgraph dev
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

---

## 🎮 Usage Examples

### Creating a Post (Conversational)
```
User: "I need to create a LinkedIn post about our new product launch"

AI: [Generates ContentEditor UI component]
    "I'll help you create that post. I've opened the content editor 
     for LinkedIn. Here's a draft based on typical product launches..."
    
    [Dynamic UI shows]:
    - Rich text editor with LinkedIn formatting
    - Character counter (3000 limit)
    - Preview card
    - AI suggestions panel
```

### Checking Analytics
```
User: "How did my posts perform last week?"

AI: [Generates AnalyticsChart + MetricsCard UI]
    "Here's your performance summary..."
    
    [Dynamic UI shows]:
    - Engagement trend chart
    - Top performing posts
    - AI-generated recommendations
```

---

## 📊 Development Roadmap

### Phase 1: Foundation ✅
- [x] Project structure setup
- [x] Architecture documentation
- [x] LangGraph agent setup
- [x] Core UI component library
- [x] Memory system implementation
- [x] 12 Factor Agents principles
- [x] Docker setup

### Phase 2: Integrations (Current)
- [x] MCP/A2A protocol integration
- [x] Evaluation stack (Langfuse, RAGAS, TruLens, Phoenix)
- [ ] Social media API integrations
- [ ] Authentication system
- [ ] Database schema and migrations

### Phase 3: Advanced Features
- [ ] Social inbox with AI prioritization
- [ ] Automation workflows
- [ ] Advanced analytics with predictions
- [ ] Team collaboration features

### Phase 4: Polish & Scale
- [ ] Performance optimization
- [ ] White-label support
- [ ] Enterprise features
- [ ] Mobile app

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture deep-dive |
| [AGENTS.md](docs/AGENTS.md) | Agent documentation |
| [AGUI_COMPONENTS.md](docs/AGUI_COMPONENTS.md) | UI component guide |
| [12_FACTOR_AGENTS.md](docs/12_FACTOR_AGENTS.md) | Design principles |
| [MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md) | Memory system |
| [MCP_A2A_INTEGRATION.md](docs/MCP_A2A_INTEGRATION.md) | Protocol integration |
| [EVALUATION_STACK.md](docs/EVALUATION_STACK.md) | Observability setup |

---

## 🤝 Contributing

See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines.

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🔗 Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Langfuse Documentation](https://langfuse.com/docs)
- [Phoenix (Arize) Documentation](https://docs.arize.com/phoenix)
- [RAGAS Documentation](https://docs.ragas.io/)
- [TruLens Documentation](https://www.trulens.org/)
- [FeedHive](https://www.feedhive.com/) - Inspiration
