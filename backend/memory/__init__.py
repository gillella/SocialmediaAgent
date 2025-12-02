"""
Memory Module for AISMM.

Provides multi-layered memory system:
- Short-term: Thread-scoped conversation state
- Semantic: Facts, preferences, brand voice
- Episodic: Past content and experiences
- Procedural: Templates, refined prompts, workflows
"""

from memory.store import (
    get_store,
    create_memory_store,
    MemoryNamespaces,
)
from memory.semantic import (
    UserProfile,
    BrandVoice,
    get_user_profile,
    update_user_profile,
    get_brand_voice,
    update_brand_voice,
    learn_brand_voice_from_samples,
)
from memory.episodic import (
    ContentMemory,
    EngagementPattern,
    remember_content,
    recall_content_by_id,
    recall_similar_content,
    recall_top_performers,
    recall_recent_content,
    update_content_performance,
    get_average_engagement_rate,
    learn_engagement_patterns,
)
from memory.procedural import (
    ContentTemplate,
    RefinedPrompt,
    WorkflowRule,
    save_template,
    get_template,
    get_best_template,
    update_template_performance,
    get_refined_prompt,
    save_refined_prompt,
    refine_prompt_from_feedback,
    record_prompt_usage,
    initialize_default_templates,
)

__all__ = [
    # Store
    "get_store",
    "create_memory_store",
    "MemoryNamespaces",
    
    # Semantic
    "UserProfile",
    "BrandVoice",
    "get_user_profile",
    "update_user_profile",
    "get_brand_voice",
    "update_brand_voice",
    "learn_brand_voice_from_samples",
    
    # Episodic
    "ContentMemory",
    "EngagementPattern",
    "remember_content",
    "recall_content_by_id",
    "recall_similar_content",
    "recall_top_performers",
    "recall_recent_content",
    "update_content_performance",
    "get_average_engagement_rate",
    "learn_engagement_patterns",
    
    # Procedural
    "ContentTemplate",
    "RefinedPrompt",
    "WorkflowRule",
    "save_template",
    "get_template",
    "get_best_template",
    "update_template_performance",
    "get_refined_prompt",
    "save_refined_prompt",
    "refine_prompt_from_feedback",
    "record_prompt_usage",
    "initialize_default_templates",
]

