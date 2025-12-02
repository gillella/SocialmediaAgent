"""
Procedural Memory - Instructions and Learned Rules.

Stores:
- Content templates
- Refined agent prompts
- Workflow rules
- Platform-specific strategies
"""

import uuid
from datetime import datetime
from typing import Optional

from langchain_openai import ChatOpenAI
from langgraph.store.base import BaseStore
from pydantic import BaseModel, Field

from config.settings import get_settings
from memory.store import MemoryNamespaces

settings = get_settings()


class ContentTemplate(BaseModel):
    """Reusable content template."""
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    platform: str
    content_type: str  # post, thread, announcement, etc.
    
    # Template structure
    template: str  # With {placeholders}
    required_fields: list[str] = Field(default_factory=list)
    optional_fields: list[str] = Field(default_factory=list)
    
    # Usage guidance
    best_for: list[str] = Field(default_factory=list)  # e.g., ["product launches", "tips"]
    
    # Performance tracking
    times_used: int = 0
    success_rate: float = 0.0
    avg_engagement_rate: float = 0.0
    
    # Example outputs
    examples: list[str] = Field(default_factory=list)
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    source: str = "user"  # user, system, learned


class RefinedPrompt(BaseModel):
    """User-specific refined agent prompt."""
    
    id: str
    agent: str  # Which agent uses this
    purpose: str
    
    # The prompt
    system_prompt: str
    
    # Refinement history
    version: int = 1
    previous_versions: list[dict] = Field(default_factory=list)
    last_refined: datetime = Field(default_factory=datetime.now)
    refinement_reason: Optional[str] = None
    
    # Performance
    success_rate: float = 0.0
    total_uses: int = 0
    positive_feedback_count: int = 0
    negative_feedback_count: int = 0


class WorkflowRule(BaseModel):
    """Automation workflow rule."""
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    
    # Trigger conditions
    trigger_type: str  # schedule, engagement, keyword, manual
    trigger_conditions: dict = Field(default_factory=dict)
    
    # Actions
    actions: list[dict] = Field(default_factory=list)
    
    # State
    is_active: bool = True
    times_triggered: int = 0
    last_triggered: Optional[datetime] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)


# Template Operations
async def save_template(
    store: BaseStore,
    user_id: str,
    template: ContentTemplate
) -> ContentTemplate:
    """Save a content template to procedural memory."""
    namespace = MemoryNamespaces.procedures(user_id)
    
    await store.aput(
        namespace,
        f"template_{template.id}",
        template.model_dump(),
    )
    
    return template


async def get_template(
    store: BaseStore,
    user_id: str,
    template_id: str
) -> Optional[ContentTemplate]:
    """Get a specific template by ID."""
    namespace = MemoryNamespaces.procedures(user_id)
    
    try:
        items = await store.aget(namespace, f"template_{template_id}")
        if items and len(items) > 0:
            return ContentTemplate(**items[0].value)
    except Exception:
        pass
    
    return None


async def get_best_template(
    store: BaseStore,
    user_id: str,
    platform: str,
    content_type: str = None,
    intent: str = None
) -> Optional[ContentTemplate]:
    """Get the best-performing template for a given context."""
    namespace = MemoryNamespaces.procedures(user_id)
    
    filter_dict = {"platform": platform}
    if content_type:
        filter_dict["content_type"] = content_type
    
    try:
        results = await store.asearch(
            namespace,
            filter=filter_dict,
            limit=10,
        )
        
        templates = [ContentTemplate(**r.value) for r in results if "template_" in r.key]
        
        if not templates:
            return None
        
        # Return highest success rate with minimum usage
        valid_templates = [t for t in templates if t.times_used >= 3]
        if valid_templates:
            return max(valid_templates, key=lambda t: t.success_rate)
        
        # Return most used if no sufficient data
        return max(templates, key=lambda t: t.times_used)
    except Exception:
        return None


async def update_template_performance(
    store: BaseStore,
    user_id: str,
    template_id: str,
    engagement_rate: float,
    was_successful: bool
) -> Optional[ContentTemplate]:
    """Update template performance metrics."""
    template = await get_template(store, user_id, template_id)
    if not template:
        return None
    
    # Update metrics
    template.times_used += 1
    
    # Running average for engagement rate
    old_total = template.avg_engagement_rate * (template.times_used - 1)
    template.avg_engagement_rate = (old_total + engagement_rate) / template.times_used
    
    # Update success rate
    old_successes = template.success_rate * (template.times_used - 1)
    new_successes = old_successes + (1 if was_successful else 0)
    template.success_rate = new_successes / template.times_used
    
    template.updated_at = datetime.now()
    
    await save_template(store, user_id, template)
    return template


# Prompt Refinement Operations
async def get_refined_prompt(
    store: BaseStore,
    user_id: str,
    agent: str
) -> Optional[RefinedPrompt]:
    """Get the refined prompt for an agent."""
    namespace = MemoryNamespaces.procedures(user_id)
    
    try:
        items = await store.aget(namespace, f"prompt_{agent}")
        if items and len(items) > 0:
            return RefinedPrompt(**items[0].value)
    except Exception:
        pass
    
    return None


async def save_refined_prompt(
    store: BaseStore,
    user_id: str,
    prompt: RefinedPrompt
) -> RefinedPrompt:
    """Save a refined prompt."""
    namespace = MemoryNamespaces.procedures(user_id)
    
    await store.aput(
        namespace,
        f"prompt_{prompt.agent}",
        prompt.model_dump(),
    )
    
    return prompt


async def refine_prompt_from_feedback(
    store: BaseStore,
    user_id: str,
    agent: str,
    current_prompt: str,
    feedback: str,
    conversation_context: str = ""
) -> RefinedPrompt:
    """Refine an agent's prompt based on user feedback using LLM."""
    
    llm = ChatOpenAI(
        model=settings.default_llm_model,
        temperature=0.3,
        api_key=settings.openai_api_key,
    )
    
    prompt = f"""You are improving an AI agent's system prompt based on user feedback.

Current System Prompt:
---
{current_prompt}
---

User Feedback:
{feedback}

{f"Recent Conversation Context:{chr(10)}{conversation_context}" if conversation_context else ""}

Generate an improved system prompt that:
1. Addresses the user's feedback directly
2. Maintains all existing functionality
3. Is clearer and more specific
4. Doesn't remove important instructions

Return ONLY the improved prompt text, nothing else."""

    response = await llm.ainvoke(prompt)
    refined_prompt = response.content.strip()
    
    # Get current version info
    existing = await get_refined_prompt(store, user_id, agent)
    
    if existing:
        new_version = existing.version + 1
        previous_versions = existing.previous_versions + [{
            "version": existing.version,
            "prompt": existing.system_prompt,
            "reason": existing.refinement_reason,
            "date": existing.last_refined.isoformat(),
        }]
        # Keep only last 5 versions
        previous_versions = previous_versions[-5:]
    else:
        new_version = 1
        previous_versions = []
    
    refined = RefinedPrompt(
        id=f"prompt_{agent}",
        agent=agent,
        purpose=f"Refined system prompt for {agent} agent",
        system_prompt=refined_prompt,
        version=new_version,
        previous_versions=previous_versions,
        last_refined=datetime.now(),
        refinement_reason=feedback,
        success_rate=0.0,  # Reset on refinement
        total_uses=0,
    )
    
    return await save_refined_prompt(store, user_id, refined)


async def record_prompt_usage(
    store: BaseStore,
    user_id: str,
    agent: str,
    was_successful: bool
) -> Optional[RefinedPrompt]:
    """Record usage of a refined prompt for success tracking."""
    prompt = await get_refined_prompt(store, user_id, agent)
    if not prompt:
        return None
    
    prompt.total_uses += 1
    if was_successful:
        prompt.positive_feedback_count += 1
    else:
        prompt.negative_feedback_count += 1
    
    prompt.success_rate = prompt.positive_feedback_count / prompt.total_uses
    
    return await save_refined_prompt(store, user_id, prompt)


# Default Templates
DEFAULT_TEMPLATES = [
    ContentTemplate(
        id="linkedin_announcement",
        name="LinkedIn Announcement",
        platform="linkedin",
        content_type="post",
        template="""🚀 {headline}

{main_content}

Key highlights:
{bullet_points}

{call_to_action}

{hashtags}""",
        required_fields=["headline", "main_content", "bullet_points"],
        optional_fields=["call_to_action", "hashtags"],
        best_for=["product launches", "company news", "announcements"],
        source="system",
    ),
    ContentTemplate(
        id="twitter_thread_starter",
        name="Twitter Thread Starter",
        platform="twitter",
        content_type="thread",
        template="""{hook}

🧵 Thread: {thread_title}

{first_point}""",
        required_fields=["hook", "thread_title", "first_point"],
        optional_fields=[],
        best_for=["educational content", "tips", "storytelling"],
        source="system",
    ),
    ContentTemplate(
        id="instagram_carousel_caption",
        name="Instagram Carousel Caption",
        platform="instagram",
        content_type="carousel",
        template="""{hook}

{main_message}

Swipe to see {carousel_content}! 👉

{call_to_action}

.
.
.
{hashtags}""",
        required_fields=["hook", "main_message", "carousel_content"],
        optional_fields=["call_to_action", "hashtags"],
        best_for=["tutorials", "tips", "before/after"],
        source="system",
    ),
]


async def initialize_default_templates(
    store: BaseStore,
    user_id: str
):
    """Initialize default templates for a new user."""
    for template in DEFAULT_TEMPLATES:
        existing = await get_template(store, user_id, template.id)
        if not existing:
            await save_template(store, user_id, template)

