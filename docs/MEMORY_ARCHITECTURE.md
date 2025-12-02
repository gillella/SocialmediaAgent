# 🧠 Memory Architecture

## Overview

AISMM implements a multi-layered memory system inspired by human cognition, enabling agents to handle complex, long-running social media management tasks effectively.

## Memory Types

```
┌─────────────────────────────────────────────────────────────────┐
│                     AISMM Memory System                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │               SHORT-TERM MEMORY                           │   │
│  │              (Thread-Scoped State)                        │   │
│  │  ┌─────────────────────────────────────────────────────┐ │   │
│  │  │ • Current conversation messages                      │ │   │
│  │  │ • Working draft content                              │ │   │
│  │  │ • Active UI components                               │ │   │
│  │  │ • Pending user inputs                                │ │   │
│  │  │ • Task stage and context                             │ │   │
│  │  └─────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │               LONG-TERM MEMORY                            │   │
│  │            (Cross-Thread, Persistent)                     │   │
│  │                                                           │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────┐ │   │
│  │  │  SEMANTIC   │ │  EPISODIC   │ │    PROCEDURAL       │ │   │
│  │  │   Memory    │ │   Memory    │ │     Memory          │ │   │
│  │  ├─────────────┤ ├─────────────┤ ├─────────────────────┤ │   │
│  │  │• User prefs │ │• Past posts │ │• Brand voice rules  │ │   │
│  │  │• Brand facts│ │• Engagement │ │• Platform templates │ │   │
│  │  │• Audience   │ │  patterns   │ │• Learned strategies │ │   │
│  │  │  insights   │ │• Successful │ │• Custom workflows   │ │   │
│  │  │• Content    │ │  campaigns  │ │• Refined prompts    │ │   │
│  │  │  themes     │ │• Failures   │ │                     │ │   │
│  │  └─────────────┘ └─────────────┘ └─────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Short-Term Memory (Conversation State)

Short-term memory maintains context within a single conversation thread.

### Implementation

```python
from typing import Annotated, Optional, Sequence
from langgraph.graph.message import add_messages
from langgraph.checkpoint.postgres import PostgresSaver

class ShortTermState(TypedDict):
    """Thread-scoped state for current conversation."""
    
    # Conversation history (auto-managed with reducer)
    messages: Annotated[Sequence[BaseMessage], add_messages]
    
    # Current task context
    current_task: Optional[str]
    task_stage: Literal["started", "processing", "awaiting_input", "completed"]
    assigned_agent: Optional[str]
    
    # Working memory (temporary, task-specific data)
    draft_content: Optional[dict]
    pending_schedule: Optional[dict]
    analytics_query: Optional[dict]
    
    # UI state
    active_ui_components: list[dict]
    pending_user_input: Optional[dict]

# Persistence with PostgreSQL
checkpointer = PostgresSaver.from_conn_string(DATABASE_URL)

graph = create_social_media_graph().compile(
    checkpointer=checkpointer,
)
```

### Message Management

Long conversations can exceed context limits. We implement smart message management:

```python
from langgraph.graph import MessagesState
from langchain_core.messages import trim_messages, RemoveMessage

def manage_message_history(state: ShortTermState) -> ShortTermState:
    """Trim or summarize old messages to stay within context limits."""
    
    messages = state["messages"]
    
    # Strategy 1: Trim to last N messages
    if len(messages) > 20:
        trimmed = trim_messages(
            messages,
            max_tokens=4000,
            strategy="last",
            token_counter=token_counter,
            include_system=True,  # Keep system prompt
        )
        return {"messages": trimmed}
    
    return state

def summarize_old_messages(state: ShortTermState) -> ShortTermState:
    """Summarize older messages instead of removing them."""
    
    if len(state["messages"]) > 30:
        old_messages = state["messages"][:-10]  # Keep last 10
        
        summary = llm.invoke(f"""
        Summarize this conversation history in 2-3 sentences,
        focusing on key decisions, content created, and user preferences:
        
        {format_messages(old_messages)}
        """)
        
        # Replace old messages with summary
        summary_message = SystemMessage(
            content=f"Previous conversation summary: {summary}"
        )
        
        return {
            "messages": [summary_message] + state["messages"][-10:]
        }
    
    return state
```

---

## Long-Term Memory

Long-term memory persists across conversations using LangGraph's Store.

### Memory Store Setup

```python
from langgraph.store.postgres import PostgresStore
from langgraph.store.base import BaseStore

# Production store with PostgreSQL
store = PostgresStore.from_conn_string(
    DATABASE_URL,
    index={
        "embed": embeddings.embed_documents,  # For semantic search
        "dims": 1536,  # OpenAI embedding dimensions
    }
)

# Memory namespaces
NAMESPACES = {
    "user_profile": ("users", "{user_id}", "profile"),
    "brand_voice": ("users", "{user_id}", "brand"),
    "content_history": ("users", "{user_id}", "content"),
    "analytics": ("users", "{user_id}", "analytics"),
    "procedures": ("users", "{user_id}", "procedures"),
}
```

---

## Semantic Memory (Facts & Knowledge)

Stores facts about users, their brand, audience, and content preferences.

### User Profile Memory

```python
class UserProfile(BaseModel):
    """Semantic memory: User's profile and preferences."""
    
    # Basic info
    name: str
    timezone: str
    language: str
    
    # Social media presence
    connected_platforms: list[str]
    primary_platform: str
    follower_counts: dict[str, int]
    
    # Content preferences
    preferred_tone: Literal["professional", "casual", "playful", "authoritative"]
    content_themes: list[str]
    hashtag_preferences: list[str]
    emoji_usage: Literal["heavy", "moderate", "minimal", "none"]
    
    # Posting preferences
    preferred_posting_times: dict[str, list[str]]  # platform -> times
    post_frequency: dict[str, int]  # platform -> posts per week
    
    # Learned preferences
    likes: list[str]  # Things user explicitly liked
    dislikes: list[str]  # Things user explicitly disliked


async def get_user_profile(store: BaseStore, user_id: str) -> UserProfile:
    """Retrieve user profile from semantic memory."""
    namespace = ("users", user_id, "profile")
    
    items = await store.aget(namespace, "profile")
    if items:
        return UserProfile(**items[0].value)
    
    # Return default profile
    return UserProfile(
        name="User",
        timezone="UTC",
        language="en",
        connected_platforms=[],
        primary_platform="linkedin",
        follower_counts={},
        preferred_tone="professional",
        content_themes=[],
        hashtag_preferences=[],
        emoji_usage="moderate",
        preferred_posting_times={},
        post_frequency={},
        likes=[],
        dislikes=[],
    )


async def update_user_profile(
    store: BaseStore,
    user_id: str,
    updates: dict
) -> UserProfile:
    """Update user profile with new information."""
    namespace = ("users", user_id, "profile")
    
    # Get current profile
    current = await get_user_profile(store, user_id)
    
    # Merge updates
    updated_data = current.model_dump()
    updated_data.update(updates)
    
    # Save
    await store.aput(namespace, "profile", updated_data)
    
    return UserProfile(**updated_data)
```

### Brand Voice Memory

```python
class BrandVoice(BaseModel):
    """Semantic memory: Brand voice and style guidelines."""
    
    # Core identity
    brand_name: str
    industry: str
    mission_statement: Optional[str]
    
    # Voice characteristics
    tone_words: list[str]  # e.g., ["innovative", "friendly", "expert"]
    avoid_words: list[str]  # Words to never use
    
    # Style guidelines
    sentence_length: Literal["short", "medium", "long", "varied"]
    formality_level: int  # 1-10 scale
    humor_level: int  # 1-10 scale
    
    # Platform-specific adaptations
    platform_variations: dict[str, dict]  # platform -> style overrides
    
    # Examples
    example_posts: list[dict]  # High-quality example content
    anti_examples: list[dict]  # Content to avoid


async def learn_brand_voice(
    store: BaseStore,
    user_id: str,
    content_samples: list[str]
) -> BrandVoice:
    """Learn brand voice from content samples using LLM."""
    
    analysis = await llm.ainvoke(f"""
    Analyze these content samples and extract the brand voice:
    
    Samples:
    {chr(10).join(content_samples)}
    
    Extract:
    1. Tone words (3-5 adjectives describing the voice)
    2. Common phrases or patterns
    3. Formality level (1-10)
    4. Humor level (1-10)
    5. Typical sentence length
    6. Words/phrases to avoid
    
    Return as JSON matching BrandVoice schema.
    """)
    
    brand_voice = BrandVoice(**json.loads(analysis.content))
    
    # Save to memory
    namespace = ("users", user_id, "brand")
    await store.aput(namespace, "voice", brand_voice.model_dump())
    
    return brand_voice
```

---

## Episodic Memory (Experiences)

Stores records of past actions, successes, and failures.

### Content History

```python
class ContentMemory(BaseModel):
    """Episodic memory: Record of past content."""
    
    id: str
    created_at: datetime
    
    # Content
    text: str
    platform: str
    content_type: str  # post, thread, story, etc.
    hashtags: list[str]
    
    # Context
    topic: str
    intent: str  # educate, entertain, promote, etc.
    
    # Performance (updated after publishing)
    published_at: Optional[datetime]
    impressions: Optional[int]
    engagements: Optional[int]
    engagement_rate: Optional[float]
    
    # Learning signals
    user_feedback: Optional[str]  # explicit feedback
    performance_tier: Optional[Literal["top", "average", "poor"]]


async def remember_content(
    store: BaseStore,
    user_id: str,
    content: ContentMemory
):
    """Store content in episodic memory."""
    namespace = ("users", user_id, "content")
    
    await store.aput(
        namespace,
        content.id,
        content.model_dump(),
    )


async def recall_similar_content(
    store: BaseStore,
    user_id: str,
    query: str,
    limit: int = 5,
    performance_filter: str = None
) -> list[ContentMemory]:
    """Recall similar past content using semantic search."""
    namespace = ("users", user_id, "content")
    
    filter_dict = {}
    if performance_filter:
        filter_dict["performance_tier"] = performance_filter
    
    results = await store.asearch(
        namespace,
        query=query,
        filter=filter_dict if filter_dict else None,
        limit=limit,
    )
    
    return [ContentMemory(**r.value) for r in results]


async def recall_top_performers(
    store: BaseStore,
    user_id: str,
    platform: str = None,
    limit: int = 10
) -> list[ContentMemory]:
    """Recall top-performing content for few-shot examples."""
    namespace = ("users", user_id, "content")
    
    filter_dict = {"performance_tier": "top"}
    if platform:
        filter_dict["platform"] = platform
    
    results = await store.asearch(
        namespace,
        filter=filter_dict,
        limit=limit,
    )
    
    return [ContentMemory(**r.value) for r in results]
```

### Learning from Experience

```python
async def update_content_performance(
    store: BaseStore,
    user_id: str,
    content_id: str,
    metrics: dict
):
    """Update content with performance metrics and classify."""
    namespace = ("users", user_id, "content")
    
    # Get existing content
    items = await store.aget(namespace, content_id)
    if not items:
        return
    
    content = items[0].value
    
    # Calculate engagement rate
    engagement_rate = (
        metrics.get("engagements", 0) / metrics.get("impressions", 1)
    ) * 100
    
    # Classify performance (relative to user's history)
    avg_rate = await get_average_engagement_rate(store, user_id)
    
    if engagement_rate > avg_rate * 1.5:
        performance_tier = "top"
    elif engagement_rate < avg_rate * 0.5:
        performance_tier = "poor"
    else:
        performance_tier = "average"
    
    # Update content
    content.update({
        "impressions": metrics.get("impressions"),
        "engagements": metrics.get("engagements"),
        "engagement_rate": engagement_rate,
        "performance_tier": performance_tier,
    })
    
    await store.aput(namespace, content_id, content)
```

---

## Procedural Memory (Instructions & Rules)

Stores learned rules, templates, and refined prompts.

### Platform Templates

```python
class PlatformTemplate(BaseModel):
    """Procedural memory: Learned content templates."""
    
    id: str
    platform: str
    content_type: str
    
    # Template structure
    template: str  # With {placeholders}
    required_fields: list[str]
    optional_fields: list[str]
    
    # Performance data
    times_used: int
    success_rate: float
    
    # Example outputs
    examples: list[str]


async def get_best_template(
    store: BaseStore,
    user_id: str,
    platform: str,
    content_type: str
) -> Optional[PlatformTemplate]:
    """Get the best-performing template for a task."""
    namespace = ("users", user_id, "procedures")
    
    results = await store.asearch(
        namespace,
        filter={
            "platform": platform,
            "content_type": content_type,
        },
    )
    
    if not results:
        return None
    
    # Return highest success rate
    templates = [PlatformTemplate(**r.value) for r in results]
    return max(templates, key=lambda t: t.success_rate)
```

### Refined Prompts (Self-Improvement)

```python
class RefinedPrompt(BaseModel):
    """Procedural memory: User-specific refined prompts."""
    
    id: str
    agent: str  # Which agent uses this
    purpose: str
    
    # The prompt
    system_prompt: str
    
    # Refinement history
    version: int
    last_refined: datetime
    refinement_reason: Optional[str]
    
    # Performance
    success_rate: float
    total_uses: int


async def refine_prompt_from_feedback(
    store: BaseStore,
    user_id: str,
    agent: str,
    current_prompt: str,
    feedback: str,
    conversation_context: list[BaseMessage]
) -> str:
    """Refine an agent's prompt based on user feedback."""
    
    refined = await llm.ainvoke(f"""
    You are improving an AI agent's system prompt based on user feedback.
    
    Current prompt:
    {current_prompt}
    
    User feedback:
    {feedback}
    
    Recent conversation:
    {format_messages(conversation_context[-10:])}
    
    Generate an improved prompt that:
    1. Addresses the user's feedback
    2. Maintains the core functionality
    3. Is clearer and more specific
    
    Return only the improved prompt text.
    """)
    
    # Save refined prompt
    namespace = ("users", user_id, "procedures")
    prompt_id = f"prompt_{agent}"
    
    # Get current version
    current = await store.aget(namespace, prompt_id)
    version = current[0].value.get("version", 0) + 1 if current else 1
    
    await store.aput(
        namespace,
        prompt_id,
        RefinedPrompt(
            id=prompt_id,
            agent=agent,
            purpose=f"System prompt for {agent}",
            system_prompt=refined.content,
            version=version,
            last_refined=datetime.now(),
            refinement_reason=feedback,
            success_rate=0.0,  # Reset on refinement
            total_uses=0,
        ).model_dump()
    )
    
    return refined.content
```

---

## Memory Integration in Agents

### Pre-Model Hook for Memory Loading

```python
from langgraph.prebuilt import create_react_agent

async def load_memories(state: AgentState, store: BaseStore) -> dict:
    """Load relevant memories before calling the model."""
    user_id = state.get("user_id")
    
    if not user_id:
        return {}
    
    # Load user profile
    profile = await get_user_profile(store, user_id)
    
    # Load brand voice
    brand = await store.aget(("users", user_id, "brand"), "voice")
    brand_voice = brand[0].value if brand else {}
    
    # Load relevant past content (episodic memory)
    current_task = state.get("current_task", "")
    similar_content = await recall_similar_content(
        store, user_id, current_task, limit=3
    )
    
    # Load top performers for few-shot
    top_content = await recall_top_performers(
        store, user_id, limit=5
    )
    
    # Load refined prompts
    agent = state.get("assigned_agent", "content")
    refined = await store.aget(("users", user_id, "procedures"), f"prompt_{agent}")
    
    return {
        "user_profile": profile.model_dump(),
        "brand_voice": brand_voice,
        "similar_content": [c.model_dump() for c in similar_content],
        "few_shot_examples": [c.model_dump() for c in top_content],
        "custom_prompt": refined[0].value.get("system_prompt") if refined else None,
    }


# Use in agent
agent = create_react_agent(
    model=llm,
    tools=tools,
    pre_model_hook=load_memories,  # Inject memories
)
```

### Background Memory Writer

```python
from langgraph.func import entrypoint, task

@entrypoint()
async def memory_writer(state: dict, store: BaseStore):
    """Background process to write memories from conversations."""
    
    user_id = state["user_id"]
    messages = state["messages"]
    
    # Extract facts to remember
    facts = await extract_facts_from_conversation(messages)
    
    # Update semantic memory
    for fact in facts:
        if fact["type"] == "preference":
            await update_user_profile(store, user_id, {fact["key"]: fact["value"]})
        elif fact["type"] == "brand":
            await update_brand_voice(store, user_id, fact)
    
    # Store any created content to episodic memory
    if state.get("draft_content"):
        await remember_content(
            store,
            user_id,
            ContentMemory(
                id=str(uuid.uuid4()),
                created_at=datetime.now(),
                **state["draft_content"]
            )
        )
    
    return {"memories_updated": True}


async def extract_facts_from_conversation(
    messages: list[BaseMessage]
) -> list[dict]:
    """Use LLM to extract memorable facts from conversation."""
    
    extraction = await llm.ainvoke(f"""
    Extract facts to remember from this conversation:
    
    {format_messages(messages)}
    
    Look for:
    1. User preferences (tone, style, timing preferences)
    2. Brand information
    3. Content patterns they like/dislike
    4. Explicit feedback
    
    Return as JSON array:
    [
      {{"type": "preference", "key": "...", "value": "..."}},
      {{"type": "brand", "key": "...", "value": "..."}},
      ...
    ]
    """)
    
    return json.loads(extraction.content)
```

---

## Memory Namespacing Strategy

```python
# Namespace hierarchy for multi-tenant support
NAMESPACE_SCHEMA = {
    # User-level memories
    "users/{user_id}/profile": "User profile and preferences",
    "users/{user_id}/brand": "Brand voice and guidelines",
    "users/{user_id}/content": "Content history",
    "users/{user_id}/procedures": "Learned prompts and templates",
    
    # Team-level memories
    "teams/{team_id}/brand": "Team brand guidelines",
    "teams/{team_id}/templates": "Shared content templates",
    "teams/{team_id}/procedures": "Team workflows",
    
    # Client workspaces (for agencies)
    "clients/{client_id}/brand": "Client brand voice",
    "clients/{client_id}/content": "Client content history",
    
    # Global (platform) memories
    "global/templates": "Built-in templates",
    "global/best_practices": "Platform best practices",
}
```

---

## Summary

| Memory Type | Scope | Storage | Use Case |
|-------------|-------|---------|----------|
| **Short-Term** | Thread | Checkpointer | Current conversation |
| **Semantic** | User/Cross-thread | Store | Facts, preferences |
| **Episodic** | User/Cross-thread | Store | Past content, performance |
| **Procedural** | User/Cross-thread | Store | Templates, refined prompts |

This multi-layered memory architecture enables AISMM agents to:
- Maintain conversation context (short-term)
- Personalize content to user preferences (semantic)
- Learn from past successes and failures (episodic)
- Continuously improve their prompts and approaches (procedural)

