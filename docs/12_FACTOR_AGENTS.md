# 🏭 12 Factor Agents Architecture

## Overview

The **12 Factor Agents** methodology, inspired by the [12 Factor App](https://12factor.net/) for cloud-native applications, provides principles for building production-ready LLM-powered software. This document outlines how AISMM implements these principles.

> "A reliable 'agent' is just well-engineered software that sprinkles an LLM only where probabilistic reasoning truly helps."

## The 12 Factors

### Factor 1: Natural Language is Just an Interface

**Principle**: Treat LLM output as structured data, not magic strings. Parse it into deterministic formats.

**AISMM Implementation**:

```python
# ❌ Bad: Treating LLM output as raw text
response = llm.invoke("Create a post")
# What do we do with this string?

# ✅ Good: Structured output with Pydantic
class PostContent(BaseModel):
    """Structured post output."""
    text: str
    platform: Literal["twitter", "linkedin", "instagram"]
    hashtags: list[str]
    tone: Literal["professional", "casual", "enthusiastic"]
    confidence_score: float

# Force structured output
structured_llm = llm.with_structured_output(PostContent)
post = structured_llm.invoke("Create a LinkedIn post about AI")
# Now we have: post.text, post.platform, post.hashtags, etc.
```

**Applied To**:
- Supervisor routing decisions → `RouteDecision` schema
- Content generation → `PostContent` schema
- Scheduling → `ScheduleRequest` schema
- Analytics queries → `AnalyticsQuery` schema

---

### Factor 2: Own Your Control Flow

**Principle**: Don't let frameworks control your agent logic. You should explicitly define each step.

**AISMM Implementation**:

```python
# ❌ Bad: Framework-controlled agent loop
agent = create_react_agent(llm, tools)  # Black box

# ✅ Good: Explicit state machine with LangGraph
workflow = StateGraph(AgentState)

# We explicitly define every node and edge
workflow.add_node("supervisor", route_to_agent)
workflow.add_node("content_agent", content_agent_node)
workflow.add_node("scheduling_agent", scheduling_agent_node)

# We control the routing logic
workflow.add_conditional_edges(
    "supervisor",
    should_continue,  # Our routing function
    {
        "content_agent": "content_agent",
        "scheduling_agent": "scheduling_agent",
        # ... explicit mapping
    }
)
```

**Benefits**:
- Full visibility into agent decisions
- Easy debugging and testing
- Predictable behavior
- No hidden "agentic loops"

---

### Factor 3: Small, Focused Agents > Large Monolithic Ones

**Principle**: Each agent should do one thing well. Compose simple agents for complex tasks.

**AISMM Implementation**:

```
┌─────────────────────────────────────────────────────────┐
│                     Supervisor                           │
│  Only job: Route to the right specialist                │
└────────────────────────┬────────────────────────────────┘
                         │
    ┌────────────────────┼────────────────────┐
    │                    │                    │
┌───▼────┐          ┌────▼───┐          ┌────▼────┐
│Content │          │Schedule│          │Analytics│
│ Agent  │          │ Agent  │          │  Agent  │
├────────┤          ├────────┤          ├─────────┤
│ONLY:   │          │ONLY:   │          │ONLY:    │
│-Write  │          │-Find   │          │-Query   │
│-Edit   │          │ times  │          │ data    │
│-Adapt  │          │-Queue  │          │-Insight │
│-Suggest│          │-Post   │          │-Visualize│
└────────┘          └────────┘          └─────────┘
```

Each agent has:
- Single responsibility
- Own prompt optimized for its task
- Limited tool set
- Clear input/output contract

---

### Factor 4: Tools are Just Functions

**Principle**: Tools should be simple, deterministic functions. The LLM decides *when* to use them, not *how* they work internally.

**AISMM Implementation**:

```python
# Tools are simple, well-documented functions
@tool
def get_optimal_posting_times(
    platform: str,
    user_id: str,
    days_ahead: int = 7
) -> list[dict]:
    """
    Get optimal posting times based on historical engagement.
    
    Args:
        platform: Social platform (twitter, linkedin, etc.)
        user_id: User identifier for personalized times
        days_ahead: How many days to look ahead
        
    Returns:
        List of recommended time slots with engagement scores
    """
    # Deterministic logic - no LLM here
    return calculate_optimal_times(platform, user_id, days_ahead)

@tool
def schedule_post(
    content: str,
    platform: str,
    scheduled_time: datetime,
    media_urls: list[str] = None
) -> dict:
    """Schedule a post for publication."""
    # Direct database/API call
    return db.create_scheduled_post(content, platform, scheduled_time, media_urls)
```

**Key Points**:
- Tools contain no LLM calls
- Clear docstrings (LLM uses these to decide)
- Type hints for validation
- Return structured data

---

### Factor 5: Unified Context Management

**Principle**: All context (state, memory, tools) should flow through a single, explicit state object.

**AISMM Implementation**:

```python
class AgentState(TypedDict):
    """Single source of truth for all agent context."""
    
    # Conversation context
    messages: Annotated[Sequence[BaseMessage], add_messages]
    
    # Task context
    current_task: Optional[str]
    task_stage: Optional[str]
    assigned_agent: Optional[str]
    
    # User context (from long-term memory)
    user_profile: Optional[dict]
    preferences: Optional[dict]
    
    # Working memory
    draft_content: Optional[dict]
    scheduled_posts: list[dict]
    analytics_cache: Optional[dict]
    
    # UI state
    ui_components: list[dict]
    pending_user_input: Optional[dict]
```

**Benefits**:
- No hidden state
- Easy to inspect/debug
- Checkpointing works automatically
- Time-travel debugging possible

---

### Factor 6: Launch/Iterate Fast with Evals

**Principle**: Start simple, measure with evaluations, iterate based on data.

**AISMM Implementation**:

```python
# Define evaluation criteria
evaluations = [
    # Content quality
    ContentRelevanceEval(),      # Is content relevant to topic?
    PlatformOptimizationEval(),  # Is it optimized for platform?
    EngagementPredictionEval(),  # Will it engage users?
    
    # Agent behavior
    TaskCompletionEval(),        # Did agent complete the task?
    ToolUsageEval(),             # Did it use tools correctly?
    LatencyEval(),               # Response time acceptable?
]

# Run evaluations in CI/CD
async def evaluate_agent():
    results = await run_evaluation_suite(
        agent=graph,
        test_cases=load_test_cases(),
        evaluators=evaluations,
    )
    
    # Fail if quality drops
    assert results.content_relevance > 0.85
    assert results.task_completion > 0.90
```

---

### Factor 7: Simple LLM Calls Beat Complex Chains

**Principle**: Prefer single, well-crafted prompts over complex chain-of-thought orchestration.

**AISMM Implementation**:

```python
# ❌ Bad: Over-engineered chain
chain = (
    analyze_topic
    | generate_outline
    | write_draft
    | review_draft
    | improve_draft
    | final_edit
)

# ✅ Good: Single powerful prompt
CONTENT_PROMPT = """You are an expert social media content creator.

Create a {platform} post about: {topic}

Requirements:
- Length: {max_length} characters max
- Tone: {tone}
- Include: {include_elements}
- Hashtags: Up to {hashtag_limit}

User's brand voice: {brand_voice}
Past high-performing posts: {examples}

Return a JSON with: text, hashtags, confidence_score"""
```

**When to Use Multiple Steps**:
- Human-in-the-loop checkpoints
- Different model requirements (cheap vs. expensive)
- Genuinely separate concerns

---

### Factor 8: Fail Gracefully with Sensible Defaults

**Principle**: Every LLM call can fail. Plan for it with retries and fallbacks.

**AISMM Implementation**:

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
)
async def generate_content_with_fallback(state: AgentState) -> dict:
    try:
        # Try primary model
        return await primary_llm.ainvoke(prompt)
    except RateLimitError:
        # Fallback to cheaper model
        return await fallback_llm.ainvoke(prompt)
    except Exception as e:
        # Return sensible default
        return {
            "text": f"[Draft] {state['current_task']}",
            "error": str(e),
            "needs_manual_review": True,
        }
```

**Fallback Strategy**:
1. Retry with exponential backoff
2. Try alternative model
3. Return partial/default result
4. Notify user of degraded service

---

### Factor 9: Build in Observability

**Principle**: Log everything. Trace every LLM call. Monitor in production.

**AISMM Implementation**:

```python
# LangSmith tracing enabled
import os
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "aismm-production"

# Structured logging
import structlog
logger = structlog.get_logger()

async def content_agent_node(state: AgentState, config: RunnableConfig) -> dict:
    logger.info(
        "content_agent_started",
        user_id=state.get("user_id"),
        task=state.get("current_task"),
        platform=state.get("target_platform"),
    )
    
    try:
        result = await generate_content(state)
        logger.info(
            "content_generated",
            content_length=len(result["text"]),
            tokens_used=result.get("token_count"),
        )
        return result
    except Exception as e:
        logger.error(
            "content_generation_failed",
            error=str(e),
            state_snapshot=state,
        )
        raise
```

**Metrics to Track**:
- Latency per agent/tool
- Token usage and cost
- Success/failure rates
- User satisfaction signals

---

### Factor 10: Keep Humans in the Loop

**Principle**: For high-stakes decisions, require human approval. Don't fully automate.

**AISMM Implementation**:

```python
from langgraph.types import interrupt

async def publish_content_node(state: AgentState) -> dict:
    """Require human approval before publishing."""
    
    # Always interrupt for publishing
    approval = interrupt({
        "type": "publish_approval",
        "content": state["draft_content"],
        "platform": state["target_platform"],
        "scheduled_time": state["scheduled_time"],
        "message": "Review and approve this post for publishing.",
        "actions": ["approve", "edit", "cancel"],
    })
    
    if approval["action"] == "approve":
        return await publish_post(state)
    elif approval["action"] == "edit":
        return {"task_stage": "editing", "draft_content": approval["edited_content"]}
    else:
        return {"task_stage": "cancelled"}
```

**HITL Checkpoints in AISMM**:
- Content approval before scheduling
- Schedule confirmation
- Bulk operations
- Sensitive automated responses
- Financial/billing actions

---

### Factor 11: LLMs are Expensive—Cache Aggressively

**Principle**: Don't call an LLM twice for the same question. Cache everything you can.

**AISMM Implementation**:

```python
from functools import lru_cache
import hashlib
import redis

redis_client = redis.from_url(settings.redis_url)

def get_cache_key(prompt: str, model: str) -> str:
    """Generate cache key from prompt and model."""
    content = f"{model}:{prompt}"
    return hashlib.sha256(content.encode()).hexdigest()

async def cached_llm_call(prompt: str, model: str, ttl: int = 3600) -> str:
    """Cache LLM responses in Redis."""
    cache_key = get_cache_key(prompt, model)
    
    # Check cache first
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Call LLM
    response = await llm.ainvoke(prompt)
    
    # Cache response
    redis_client.setex(cache_key, ttl, json.dumps(response))
    
    return response

# Cache optimal posting times (changes slowly)
@lru_cache(maxsize=1000)
def get_optimal_times_cached(platform: str, user_id: str) -> list:
    return calculate_optimal_times(platform, user_id)
```

**Caching Strategy**:
| Data Type | TTL | Cache Layer |
|-----------|-----|-------------|
| Optimal posting times | 1 hour | Redis |
| Analytics summaries | 15 min | Redis |
| Hashtag suggestions | 24 hours | Redis |
| User profiles | 1 week | Local + Redis |
| Content variations | Session | Memory |

---

### Factor 12: Own Your Prompt Templates

**Principle**: Prompts are code. Version them, test them, iterate on them.

**AISMM Implementation**:

```python
# prompts/content_creation.py
CONTENT_SYSTEM_PROMPT = """You are an expert {platform} content creator.

## Your Role
Create engaging, platform-optimized content that drives engagement.

## Guidelines
1. Hook readers in the first line
2. Use {tone} tone throughout
3. Include clear call-to-action
4. Optimize for {platform}'s algorithm

## Brand Voice
{brand_voice}

## Constraints
- Maximum {max_length} characters
- Up to {hashtag_limit} hashtags
- {platform_specific_rules}

## Examples of High-Performing Posts
{few_shot_examples}
"""

# Version prompts
PROMPT_VERSION = "2.3.1"

# A/B testing support
def get_content_prompt(variant: str = "default") -> str:
    variants = {
        "default": CONTENT_SYSTEM_PROMPT,
        "concise": CONTENT_SYSTEM_PROMPT_CONCISE,
        "detailed": CONTENT_SYSTEM_PROMPT_DETAILED,
    }
    return variants.get(variant, CONTENT_SYSTEM_PROMPT)
```

---

## Summary: 12 Factor Checklist

| Factor | Principle | AISMM Status |
|--------|-----------|--------------|
| 1 | Natural language → structured data | ✅ Pydantic schemas |
| 2 | Own your control flow | ✅ Explicit LangGraph |
| 3 | Small, focused agents | ✅ Specialist agents |
| 4 | Tools are just functions | ✅ Deterministic tools |
| 5 | Unified context management | ✅ AgentState |
| 6 | Evals-driven development | 🔄 In progress |
| 7 | Simple prompts > chains | ✅ Single prompts |
| 8 | Graceful failures | ✅ Retry + fallback |
| 9 | Observability | ✅ LangSmith |
| 10 | Human-in-the-loop | ✅ Interrupts |
| 11 | Aggressive caching | 🔄 Partial |
| 12 | Prompt as code | ✅ Versioned prompts |

---

## Factor 13 (Bonus): The 12-Factor Agent Evaluation Stack

**Principle**: Production AI requires comprehensive observability. Combine multiple evaluation tools for full coverage.

**The Stack**:

| Tool | Purpose | Key Metrics |
|------|---------|-------------|
| **Langfuse** | Telemetry & Experiments | Traces, costs, latency, prompts |
| **RAGAS** | Retrieval Scoring | Context recall, faithfulness, relevancy |
| **TruLens** | Faithfulness Detection | Groundedness, hallucination, coherence |
| **Phoenix** | Embeddings & Anomalies | Drift, clusters, outliers |

**AISMM Implementation**:

```python
from evaluation.pipeline import UnifiedEvaluationPipeline

# Initialize unified pipeline
pipeline = UnifiedEvaluationPipeline()

# Evaluate any agent interaction
result = await pipeline.evaluate(
    query="Create a LinkedIn post about AI",
    response="Here's an engaging LinkedIn post...",
    contexts=["Brand guidelines...", "Past successful posts..."],
)

# Check quality scores
print(f"Faithfulness: {result.ragas_scores['faithfulness']}")
print(f"Groundedness: {result.trulens_feedback['groundedness']}")
print(f"Overall: {result.overall_quality_score}")

# Check for alerts
if result.alerts:
    notify_team(result.alerts)
```

**Integration Points**:

```
┌─────────────────────────────────────────────────────────────┐
│                     Agent Execution                          │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ OpenTelemetry
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  Evaluation Pipeline                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │ Langfuse │ │  RAGAS   │ │ TruLens  │ │ Phoenix  │       │
│  │ (Trace)  │ │ (Score)  │ │ (Verify) │ │ (Detect) │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
│                            │                                 │
│                            ▼                                 │
│              ┌─────────────────────────┐                    │
│              │  Unified Quality Score  │                    │
│              │  Alerts & Dashboards    │                    │
│              └─────────────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

See [EVALUATION_STACK.md](EVALUATION_STACK.md) for detailed setup and configuration.

---

## Summary: 12 Factor Checklist

| Factor | Principle | AISMM Status |
|--------|-----------|--------------|
| 1 | Natural language → structured data | ✅ Pydantic schemas |
| 2 | Own your control flow | ✅ Explicit LangGraph |
| 3 | Small, focused agents | ✅ Specialist agents |
| 4 | Tools are just functions | ✅ Deterministic tools |
| 5 | Unified context management | ✅ AgentState |
| 6 | Evals-driven development | ✅ Evaluation Stack |
| 7 | Simple prompts > chains | ✅ Single prompts |
| 8 | Graceful failures | ✅ Retry + fallback |
| 9 | Observability | ✅ Langfuse + Phoenix |
| 10 | Human-in-the-loop | ✅ Interrupts |
| 11 | Aggressive caching | ✅ Redis caching |
| 12 | Prompt as code | ✅ Versioned prompts |
| 13* | Evaluation Stack | ✅ Langfuse/RAGAS/TruLens/Phoenix |

*Bonus factor for production-ready AI

---

## References

- [12 Factor Agents (HumanLayer)](https://github.com/humanlayer/12-factor-agents)
- [12 Factor App](https://12factor.net/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Dex Horthy Talk: 12 Factor Agents](https://www.youtube.com/watch?v=8kMaTybvDUw)
- [Langfuse Documentation](https://langfuse.com/docs)
- [RAGAS Documentation](https://docs.ragas.io/)
- [TruLens Documentation](https://www.trulens.org/)
- [Phoenix (Arize) Documentation](https://docs.arize.com/phoenix)

