# 🤖 Agent Documentation

## Overview

The AI Social Media Manager uses a **multi-agent architecture** with a supervisor pattern. Each agent specializes in a specific domain of social media management.

## Agent Hierarchy

```
┌─────────────────────────────────────────┐
│           Supervisor Agent              │
│  - Routes requests to specialist agents │
│  - Orchestrates multi-step workflows    │
│  - Manages context and handoffs         │
└─────────────────────────────────────────┘
                    │
    ┌───────────────┼───────────────┐
    │               │               │
    ▼               ▼               ▼
┌─────────┐   ┌─────────┐   ┌─────────┐
│ Content │   │Schedule │   │Analytics│
│  Agent  │   │  Agent  │   │  Agent  │
└─────────┘   └─────────┘   └─────────┘
    │               │               │
    ▼               ▼               ▼
┌─────────┐   ┌─────────┐   ┌─────────┐
│  Inbox  │   │Automate │   │ Collab  │
│  Agent  │   │  Agent  │   │  Agent  │
└─────────┘   └─────────┘   └─────────┘
```

## Supervisor Agent

**Purpose**: Routes incoming requests to the appropriate specialist agent.

**Capabilities**:
- Intent classification
- Task routing
- Multi-agent orchestration
- Context management

**Routing Logic**:
```python
# Simplified routing decision
if intent in ["create", "write", "post", "edit"]:
    return "content_agent"
elif intent in ["schedule", "when", "calendar"]:
    return "scheduling_agent"
elif intent in ["analytics", "performance", "stats"]:
    return "analytics_agent"
# ... etc
```

## Content Agent

**Purpose**: Handles all content creation and editing tasks.

**Capabilities**:
- Generate social media posts
- Adapt content for different platforms
- Suggest hashtags and improvements
- Handle content variations by tone

**UI Components Emitted**:
- `ContentEditor` - Rich text editor with AI assistance
- `PostPreview` - Platform-specific post preview
- `HashtagSuggester` - AI-powered hashtag recommendations

**Example Flow**:
```
User: "Create a LinkedIn post about our product launch"

Content Agent:
1. Analyze request context
2. Fetch brand guidelines (if available)
3. Generate initial draft
4. Emit ContentEditor with draft
5. Emit PostPreview showing how it will look
6. Suggest hashtags
7. Wait for user approval (interrupt)
8. Return approved content
```

**Tools Available**:
- `generate_content`: Create initial post content
- `adapt_for_platform`: Modify content for different platforms
- `suggest_hashtags`: Generate relevant hashtags
- `generate_variations`: Create tone variations

## Scheduling Agent

**Purpose**: Manages when posts are published.

**Capabilities**:
- Find optimal posting times
- Schedule posts for future publication
- Manage content queue
- Reschedule or cancel posts

**UI Components Emitted**:
- `Calendar` - Interactive scheduling calendar
- `TimeSlotPicker` - Quick time selection
- `QueueManager` - View and manage scheduled posts

**Optimal Time Algorithm**:
```python
# Factors considered:
1. Platform-specific peak engagement times
2. User's historical performance data
3. Target audience timezone distribution
4. Competitor posting patterns
5. Content type (e.g., videos perform better at certain times)
```

**Tools Available**:
- `get_optimal_times`: Calculate best posting times
- `schedule_post`: Schedule content for publication
- `reschedule_post`: Change post timing
- `cancel_post`: Remove scheduled post

## Analytics Agent

**Purpose**: Provides insights and performance analysis.

**Capabilities**:
- Generate performance reports
- Create visualizations
- Identify trends and patterns
- Provide AI-powered recommendations

**UI Components Emitted**:
- `EngagementChart` - Time series visualization
- `MetricsCard` - Key metric summaries
- `PerformanceTable` - Post-level breakdown

**Metrics Tracked**:
- Impressions
- Engagements (likes, comments, shares)
- Click-through rate
- Follower growth
- Best performing content types
- Optimal posting times

**AI Insights Generation**:
```python
# Insight types generated:
1. Trend analysis (up/down compared to previous period)
2. Peak performance detection
3. Content type recommendations
4. Timing optimization suggestions
5. Audience growth opportunities
```

## Inbox Agent (Coming Soon)

**Purpose**: Manages social media conversations.

**Capabilities**:
- Unified inbox across platforms
- AI-prioritized message queue
- Smart reply suggestions
- Sentiment analysis

**UI Components**:
- `InboxOverview` - Unified message list
- `InboxThread` - Conversation view
- `MessageComposer` - Reply composition

## Automation Agent (Coming Soon)

**Purpose**: Handles workflow automation.

**Capabilities**:
- Content recycling rules
- Conditional posting
- Engagement triggers
- Follow-up automation

## Collaboration Agent (Coming Soon)

**Purpose**: Manages team workflows.

**Capabilities**:
- Approval workflows
- Task assignment
- Permission management
- Client workspaces

## Human-in-the-Loop (HITL)

All agents support human-in-the-loop workflows using LangGraph's `interrupt` function.

**Common HITL Points**:

1. **Content Approval**
```python
user_response = interrupt({
    "type": "content_review",
    "message": "Review and approve the content",
    "actions": ["approve", "edit", "regenerate"]
})
```

2. **Schedule Confirmation**
```python
user_response = interrupt({
    "type": "schedule_confirmation",
    "message": "Confirm scheduling for this time",
    "actions": ["confirm", "change_time", "cancel"]
})
```

3. **Sensitive Action Approval**
```python
user_response = interrupt({
    "type": "action_approval",
    "message": "This will publish to all platforms. Confirm?",
    "actions": ["confirm", "cancel"]
})
```

## State Management

All agents share a common state schema:

```python
class AgentState(TypedDict):
    # Conversation
    messages: Annotated[List[BaseMessage], add_messages]
    
    # Task context
    current_task: Optional[str]
    task_stage: Optional[str]
    assigned_agent: Optional[str]
    
    # User context
    user_id: Optional[str]
    team_id: Optional[str]
    connected_platforms: list[str]
    
    # UI state
    ui_components: list[dict]
    pending_user_input: Optional[dict]
    
    # Domain data
    draft_content: Optional[dict]
    scheduled_posts: list[dict]
    analytics_data: Optional[dict]
    inbox_messages: list[dict]
```

## Adding New Agents

To add a new agent:

1. Create the agent file in `backend/agents/`:
```python
# backend/agents/new_agent.py
async def new_agent_node(state: AgentState, config: RunnableConfig) -> dict:
    # Agent implementation
    pass
```

2. Register in the graph (`backend/graphs/main_graph.py`):
```python
workflow.add_node("new_agent", new_agent_node)
```

3. Update supervisor routing (`backend/agents/supervisor.py`):
```python
# Add to RouteDecision Literal type
# Add routing logic
```

4. Create any needed UI components in `frontend/components/agui/`

## Testing Agents

```python
# Test individual agents
from agents.content_agent import content_agent_node

state = {
    "messages": [HumanMessage(content="Create a Twitter post")],
    "connected_platforms": ["twitter"],
}

result = await content_agent_node(state, config)
```

## Monitoring

All agent executions are traced in LangSmith for:
- Performance analysis
- Error debugging
- Cost tracking
- Quality evaluation

