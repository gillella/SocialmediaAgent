"""
Semantic Memory - Facts and Knowledge Storage.

Stores:
- User profiles and preferences
- Brand voice guidelines
- Audience insights
- Content themes
"""

from datetime import datetime
from typing import Literal, Optional

from langchain_openai import ChatOpenAI
from langgraph.store.base import BaseStore
from pydantic import BaseModel, Field

from config.settings import get_settings
from memory.store import MemoryNamespaces

settings = get_settings()


class UserProfile(BaseModel):
    """User profile schema for semantic memory."""
    
    # Basic info
    name: str = "User"
    timezone: str = "UTC"
    language: str = "en"
    
    # Social media presence
    connected_platforms: list[str] = Field(default_factory=list)
    primary_platform: str = "linkedin"
    follower_counts: dict[str, int] = Field(default_factory=dict)
    
    # Content preferences
    preferred_tone: Literal["professional", "casual", "playful", "authoritative"] = "professional"
    content_themes: list[str] = Field(default_factory=list)
    hashtag_preferences: list[str] = Field(default_factory=list)
    emoji_usage: Literal["heavy", "moderate", "minimal", "none"] = "moderate"
    
    # Posting preferences
    preferred_posting_times: dict[str, list[str]] = Field(default_factory=dict)
    post_frequency: dict[str, int] = Field(default_factory=dict)
    
    # Learned preferences
    likes: list[str] = Field(default_factory=list)
    dislikes: list[str] = Field(default_factory=list)
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class BrandVoice(BaseModel):
    """Brand voice schema for semantic memory."""
    
    # Core identity
    brand_name: str = ""
    industry: str = ""
    mission_statement: Optional[str] = None
    tagline: Optional[str] = None
    
    # Voice characteristics
    tone_words: list[str] = Field(default_factory=list)  # e.g., ["innovative", "friendly"]
    avoid_words: list[str] = Field(default_factory=list)  # Words to never use
    
    # Style guidelines
    sentence_length: Literal["short", "medium", "long", "varied"] = "varied"
    formality_level: int = Field(default=5, ge=1, le=10)  # 1-10 scale
    humor_level: int = Field(default=3, ge=1, le=10)  # 1-10 scale
    
    # Platform-specific adaptations
    platform_variations: dict[str, dict] = Field(default_factory=dict)
    
    # Examples
    example_posts: list[dict] = Field(default_factory=list)
    anti_examples: list[dict] = Field(default_factory=list)
    
    # Metadata
    updated_at: datetime = Field(default_factory=datetime.now)


async def get_user_profile(store: BaseStore, user_id: str) -> UserProfile:
    """Retrieve user profile from semantic memory."""
    namespace = MemoryNamespaces.user_profile(user_id)
    
    try:
        items = await store.aget(namespace, "profile")
        if items and len(items) > 0:
            return UserProfile(**items[0].value)
    except Exception:
        pass
    
    return UserProfile()


async def update_user_profile(
    store: BaseStore,
    user_id: str,
    updates: dict
) -> UserProfile:
    """Update user profile with new information."""
    namespace = MemoryNamespaces.user_profile(user_id)
    
    # Get current profile
    current = await get_user_profile(store, user_id)
    
    # Merge updates
    updated_data = current.model_dump()
    
    # Handle list fields specially - append instead of replace
    list_fields = ["content_themes", "hashtag_preferences", "likes", "dislikes"]
    for field in list_fields:
        if field in updates and isinstance(updates[field], list):
            existing = updated_data.get(field, [])
            new_items = [item for item in updates[field] if item not in existing]
            updated_data[field] = existing + new_items
            del updates[field]
    
    # Update other fields
    updated_data.update(updates)
    updated_data["updated_at"] = datetime.now()
    
    # Save
    await store.aput(namespace, "profile", updated_data)
    
    return UserProfile(**updated_data)


async def get_brand_voice(store: BaseStore, user_id: str) -> BrandVoice:
    """Retrieve brand voice from semantic memory."""
    namespace = MemoryNamespaces.brand_voice(user_id)
    
    try:
        items = await store.aget(namespace, "voice")
        if items and len(items) > 0:
            return BrandVoice(**items[0].value)
    except Exception:
        pass
    
    return BrandVoice()


async def update_brand_voice(
    store: BaseStore,
    user_id: str,
    updates: dict
) -> BrandVoice:
    """Update brand voice guidelines."""
    namespace = MemoryNamespaces.brand_voice(user_id)
    
    current = await get_brand_voice(store, user_id)
    updated_data = current.model_dump()
    updated_data.update(updates)
    updated_data["updated_at"] = datetime.now()
    
    await store.aput(namespace, "voice", updated_data)
    
    return BrandVoice(**updated_data)


async def learn_brand_voice_from_samples(
    store: BaseStore,
    user_id: str,
    content_samples: list[str]
) -> BrandVoice:
    """Analyze content samples to learn brand voice using LLM."""
    
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.3,
        api_key=settings.openai_api_key,
    )
    
    prompt = f"""Analyze these content samples and extract the brand voice characteristics.

Content Samples:
{chr(10).join([f"- {sample}" for sample in content_samples[:10]])}

Extract:
1. Tone words (3-5 adjectives describing the voice)
2. Words/phrases to avoid
3. Formality level (1-10, where 1=very casual, 10=very formal)
4. Humor level (1-10, where 1=no humor, 10=very humorous)
5. Typical sentence length preference (short/medium/long/varied)
6. Any industry or brand identity signals

Return as JSON:
{{
    "tone_words": ["word1", "word2", ...],
    "avoid_words": ["word1", "word2", ...],
    "formality_level": 5,
    "humor_level": 3,
    "sentence_length": "varied",
    "industry": "detected industry",
    "example_posts": []
}}"""

    response = await llm.ainvoke(prompt)
    
    try:
        import json
        analysis = json.loads(response.content)
        
        # Add the sample posts as examples
        analysis["example_posts"] = [{"text": s, "source": "user_sample"} for s in content_samples[:5]]
        
        return await update_brand_voice(store, user_id, analysis)
    except Exception:
        return await get_brand_voice(store, user_id)

