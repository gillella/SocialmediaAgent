"""
Shared state definitions for all agents.

Implements the 12 Factor Agents principle of Unified Context Management:
All context (state, memory, tools) flows through a single, explicit state object.
"""

from datetime import datetime
from typing import Annotated, Any, Literal, Optional, Sequence

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class UIComponent(BaseModel):
    """Specification for a dynamically rendered UI component."""

    id: str = Field(description="Unique identifier for this component instance")
    component: str = Field(description="Component type name (e.g., 'ContentEditor', 'Calendar')")
    props: dict[str, Any] = Field(default_factory=dict, description="Component props")
    persistent: bool = Field(default=False, description="Whether component persists after action")
    priority: int = Field(default=0, description="Display order priority")


class DraftContent(BaseModel):
    """Draft content being created/edited."""

    text: str = Field(description="Main content text")
    platform: str = Field(description="Target platform")
    media_urls: list[str] = Field(default_factory=list, description="Attached media URLs")
    hashtags: list[str] = Field(default_factory=list, description="Hashtags to include")
    mentions: list[str] = Field(default_factory=list, description="User mentions")
    link: Optional[str] = Field(default=None, description="Link to include")
    template_id: Optional[str] = Field(default=None, description="Template used")


class ScheduledPost(BaseModel):
    """A post scheduled for publishing."""

    id: str
    content: DraftContent
    scheduled_time: datetime
    status: Literal["pending", "published", "failed", "cancelled"] = "pending"
    platforms: list[str] = Field(default_factory=list)


class MemoryContext(BaseModel):
    """Context loaded from long-term memory."""
    
    # User profile (semantic memory)
    user_profile: Optional[dict] = None
    
    # Brand voice (semantic memory)
    brand_voice: Optional[dict] = None
    
    # Similar past content (episodic memory)
    similar_content: list[dict] = Field(default_factory=list)
    
    # Top performers for few-shot (episodic memory)
    few_shot_examples: list[dict] = Field(default_factory=list)
    
    # Custom/refined prompt (procedural memory)
    custom_prompt: Optional[str] = None
    
    # Best template for task (procedural memory)
    recommended_template: Optional[dict] = None
    
    # Engagement patterns (episodic memory)
    engagement_patterns: list[dict] = Field(default_factory=list)


class AgentState(TypedDict):
    """
    Main state for the social media management agent system.
    
    This state follows the 12 Factor Agents principle of unified context management:
    - All context flows through this single state object
    - State is explicit and inspectable
    - Supports checkpointing and time-travel debugging
    
    Categories:
    - Conversation: Message history and task context
    - User Context: Identity and permissions
    - Memory Context: Loaded from long-term memory store
    - Working Memory: Current task data
    - UI State: Dynamic component specifications
    """

    # ═══════════════════════════════════════════════════════════════
    # CONVERSATION STATE (Short-term memory via checkpointer)
    # ═══════════════════════════════════════════════════════════════
    
    # Conversation history with automatic message accumulation
    messages: Annotated[Sequence[BaseMessage], add_messages]
    
    # Current task tracking
    current_task: Optional[str]
    task_stage: Optional[Literal[
        "started", 
        "routing", 
        "processing", 
        "awaiting_input",
        "generating",
        "reviewing",
        "scheduling", 
        "completed",
        "failed"
    ]]
    assigned_agent: Optional[str]

    # ═══════════════════════════════════════════════════════════════
    # USER CONTEXT
    # ═══════════════════════════════════════════════════════════════
    
    user_id: Optional[str]
    team_id: Optional[str]
    connected_platforms: list[str]
    
    # ═══════════════════════════════════════════════════════════════
    # MEMORY CONTEXT (Loaded from long-term memory store)
    # ═══════════════════════════════════════════════════════════════
    
    # Semantic memory (facts, preferences)
    user_profile: Optional[dict]
    brand_voice: Optional[dict]
    
    # Episodic memory (past experiences)
    similar_content: list[dict]
    few_shot_examples: list[dict]
    engagement_patterns: list[dict]
    
    # Procedural memory (learned rules)
    custom_prompt: Optional[str]
    recommended_template: Optional[dict]

    # ═══════════════════════════════════════════════════════════════
    # WORKING MEMORY (Current task data)
    # ═══════════════════════════════════════════════════════════════
    
    # Content creation
    draft_content: Optional[dict]
    content_suggestions: list[dict]

    # Scheduling
    scheduled_posts: list[dict]
    optimal_times: list[dict]

    # Analytics
    analytics_data: Optional[dict]
    insights: list[dict]

    # Inbox
    inbox_messages: list[dict]
    priority_queue: list[str]

    # Automation
    active_automations: list[dict]
    triggered_rules: list[str]

    # ═══════════════════════════════════════════════════════════════
    # UI STATE (AG-UI components)
    # ═══════════════════════════════════════════════════════════════
    
    ui_components: list[dict]
    pending_user_input: Optional[dict]

    # ═══════════════════════════════════════════════════════════════
    # CONTROL FLAGS
    # ═══════════════════════════════════════════════════════════════
    
    requires_approval: bool
    last_error: Optional[str]


def create_initial_state(
    user_id: str,
    team_id: str,
    platforms: list[str]
) -> AgentState:
    """Create an initial state for a new conversation."""
    return AgentState(
        # Conversation
        messages=[],
        current_task=None,
        task_stage=None,
        assigned_agent=None,
        
        # User context
        user_id=user_id,
        team_id=team_id,
        connected_platforms=platforms,
        
        # Memory context (loaded separately)
        user_profile=None,
        brand_voice=None,
        similar_content=[],
        few_shot_examples=[],
        engagement_patterns=[],
        custom_prompt=None,
        recommended_template=None,
        
        # Working memory
        draft_content=None,
        content_suggestions=[],
        scheduled_posts=[],
        optimal_times=[],
        analytics_data=None,
        insights=[],
        inbox_messages=[],
        priority_queue=[],
        active_automations=[],
        triggered_rules=[],
        
        # UI state
        ui_components=[],
        pending_user_input=None,
        
        # Control flags
        requires_approval=False,
        last_error=None,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# MEMORY HOOKS FOR AGENT INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════════

async def load_memory_context(state: AgentState, store) -> dict:
    """
    Pre-model hook: Load relevant memories before agent processing.
    
    This implements the memory-augmented agent pattern where long-term
    memories are injected into the agent's context at runtime.
    """
    from memory import (
        get_user_profile,
        get_brand_voice,
        recall_similar_content,
        recall_top_performers,
        get_refined_prompt,
        get_best_template,
        learn_engagement_patterns,
    )
    
    user_id = state.get("user_id")
    if not user_id:
        return {}
    
    current_task = state.get("current_task", "")
    assigned_agent = state.get("assigned_agent", "content")
    platforms = state.get("connected_platforms", ["linkedin"])
    primary_platform = platforms[0] if platforms else "linkedin"
    
    memory_context = {}
    
    try:
        # Load semantic memory
        profile = await get_user_profile(store, user_id)
        memory_context["user_profile"] = profile.model_dump()
        
        brand = await get_brand_voice(store, user_id)
        memory_context["brand_voice"] = brand.model_dump()
        
        # Load episodic memory
        if current_task:
            similar = await recall_similar_content(
                store, user_id, current_task, limit=3, platform=primary_platform
            )
            memory_context["similar_content"] = [c.model_dump() for c in similar]
        
        top_content = await recall_top_performers(
            store, user_id, platform=primary_platform, limit=5
        )
        memory_context["few_shot_examples"] = [c.model_dump() for c in top_content]
        
        patterns = await learn_engagement_patterns(store, user_id, platform=primary_platform)
        memory_context["engagement_patterns"] = [p.model_dump() for p in patterns]
        
        # Load procedural memory
        refined_prompt = await get_refined_prompt(store, user_id, assigned_agent)
        if refined_prompt:
            memory_context["custom_prompt"] = refined_prompt.system_prompt
        
        best_template = await get_best_template(store, user_id, primary_platform)
        if best_template:
            memory_context["recommended_template"] = best_template.model_dump()
        
    except Exception as e:
        # Don't fail if memory loading fails - continue with defaults
        print(f"Warning: Memory loading failed: {e}")
    
    return memory_context


async def save_memory_from_interaction(state: AgentState, store) -> None:
    """
    Post-interaction hook: Save learned information to long-term memory.
    
    This runs after agent interactions to:
    - Store created content to episodic memory
    - Update user preferences in semantic memory
    - Track template/prompt usage for procedural memory
    """
    from memory import (
        remember_content,
        ContentMemory,
        update_user_profile,
        record_prompt_usage,
    )
    
    user_id = state.get("user_id")
    if not user_id:
        return
    
    try:
        # Save created content to episodic memory
        if state.get("draft_content") and state.get("task_stage") in ["completed", "scheduling"]:
            draft = state["draft_content"]
            content = ContentMemory(
                text=draft.get("text", ""),
                platform=draft.get("platform", "linkedin"),
                content_type=draft.get("content_type", "post"),
                hashtags=draft.get("hashtags", []),
                topic=state.get("current_task"),
                intent=draft.get("intent"),
                agent_used=state.get("assigned_agent"),
            )
            await remember_content(store, user_id, content)
        
        # Track prompt usage
        if state.get("assigned_agent") and state.get("task_stage") == "completed":
            was_successful = state.get("last_error") is None
            await record_prompt_usage(
                store, user_id, state["assigned_agent"], was_successful
            )
        
    except Exception as e:
        print(f"Warning: Memory saving failed: {e}")
