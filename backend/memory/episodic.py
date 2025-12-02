"""
Episodic Memory - Experiences and Past Actions.

Stores:
- Past content created
- Engagement history
- Successful campaigns
- Failures and lessons learned
"""

import uuid
from datetime import datetime
from typing import Literal, Optional

from langgraph.store.base import BaseStore
from pydantic import BaseModel, Field

from memory.store import MemoryNamespaces


class ContentMemory(BaseModel):
    """Schema for content episodic memory."""
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.now)
    
    # Content details
    text: str
    platform: str
    content_type: str = "post"  # post, thread, story, reel, etc.
    hashtags: list[str] = Field(default_factory=list)
    media_urls: list[str] = Field(default_factory=list)
    
    # Context
    topic: Optional[str] = None
    intent: Optional[str] = None  # educate, entertain, promote, engage
    campaign_id: Optional[str] = None
    
    # Performance (updated after publishing)
    published_at: Optional[datetime] = None
    impressions: Optional[int] = None
    engagements: Optional[int] = None
    clicks: Optional[int] = None
    shares: Optional[int] = None
    engagement_rate: Optional[float] = None
    
    # Learning signals
    user_feedback: Optional[str] = None
    performance_tier: Optional[Literal["top", "above_average", "average", "below_average", "poor"]] = None
    
    # Agent metadata
    agent_used: Optional[str] = None
    generation_params: Optional[dict] = None


class EngagementPattern(BaseModel):
    """Pattern learned from engagement data."""
    
    pattern_type: str  # timing, content_type, topic, etc.
    pattern_value: str
    success_rate: float
    sample_size: int
    confidence: float
    last_updated: datetime = Field(default_factory=datetime.now)


async def remember_content(
    store: BaseStore,
    user_id: str,
    content: ContentMemory
) -> ContentMemory:
    """Store content in episodic memory."""
    namespace = MemoryNamespaces.content_history(user_id)
    
    await store.aput(
        namespace,
        content.id,
        content.model_dump(),
    )
    
    return content


async def recall_content_by_id(
    store: BaseStore,
    user_id: str,
    content_id: str
) -> Optional[ContentMemory]:
    """Retrieve specific content by ID."""
    namespace = MemoryNamespaces.content_history(user_id)
    
    try:
        items = await store.aget(namespace, content_id)
        if items and len(items) > 0:
            return ContentMemory(**items[0].value)
    except Exception:
        pass
    
    return None


async def recall_similar_content(
    store: BaseStore,
    user_id: str,
    query: str,
    limit: int = 5,
    platform: str = None,
    performance_filter: str = None
) -> list[ContentMemory]:
    """Recall similar past content using semantic search."""
    namespace = MemoryNamespaces.content_history(user_id)
    
    filter_dict = {}
    if platform:
        filter_dict["platform"] = platform
    if performance_filter:
        filter_dict["performance_tier"] = performance_filter
    
    try:
        results = await store.asearch(
            namespace,
            query=query,
            filter=filter_dict if filter_dict else None,
            limit=limit,
        )
        
        return [ContentMemory(**r.value) for r in results]
    except Exception:
        return []


async def recall_top_performers(
    store: BaseStore,
    user_id: str,
    platform: str = None,
    limit: int = 5
) -> list[ContentMemory]:
    """Recall top-performing content for few-shot examples."""
    namespace = MemoryNamespaces.content_history(user_id)
    
    filter_dict = {"performance_tier": "top"}
    if platform:
        filter_dict["platform"] = platform
    
    try:
        results = await store.asearch(
            namespace,
            filter=filter_dict,
            limit=limit,
        )
        
        return [ContentMemory(**r.value) for r in results]
    except Exception:
        return []


async def recall_recent_content(
    store: BaseStore,
    user_id: str,
    limit: int = 10,
    platform: str = None
) -> list[ContentMemory]:
    """Recall recently created content."""
    namespace = MemoryNamespaces.content_history(user_id)
    
    filter_dict = {}
    if platform:
        filter_dict["platform"] = platform
    
    try:
        results = await store.asearch(
            namespace,
            filter=filter_dict if filter_dict else None,
            limit=limit,
        )
        
        # Sort by created_at descending
        memories = [ContentMemory(**r.value) for r in results]
        memories.sort(key=lambda x: x.created_at, reverse=True)
        
        return memories[:limit]
    except Exception:
        return []


async def update_content_performance(
    store: BaseStore,
    user_id: str,
    content_id: str,
    metrics: dict
) -> Optional[ContentMemory]:
    """Update content with performance metrics and classify."""
    namespace = MemoryNamespaces.content_history(user_id)
    
    # Get existing content
    content = await recall_content_by_id(store, user_id, content_id)
    if not content:
        return None
    
    # Calculate engagement rate
    impressions = metrics.get("impressions", 0)
    engagements = metrics.get("engagements", 0)
    
    engagement_rate = (engagements / impressions * 100) if impressions > 0 else 0
    
    # Get average engagement rate for comparison
    avg_rate = await get_average_engagement_rate(store, user_id, content.platform)
    
    # Classify performance
    if engagement_rate > avg_rate * 1.5:
        performance_tier = "top"
    elif engagement_rate > avg_rate * 1.2:
        performance_tier = "above_average"
    elif engagement_rate > avg_rate * 0.8:
        performance_tier = "average"
    elif engagement_rate > avg_rate * 0.5:
        performance_tier = "below_average"
    else:
        performance_tier = "poor"
    
    # Update content
    updated_data = content.model_dump()
    updated_data.update({
        "impressions": metrics.get("impressions"),
        "engagements": metrics.get("engagements"),
        "clicks": metrics.get("clicks"),
        "shares": metrics.get("shares"),
        "engagement_rate": engagement_rate,
        "performance_tier": performance_tier,
        "published_at": metrics.get("published_at", datetime.now()),
    })
    
    await store.aput(namespace, content_id, updated_data)
    
    return ContentMemory(**updated_data)


async def get_average_engagement_rate(
    store: BaseStore,
    user_id: str,
    platform: str = None
) -> float:
    """Calculate average engagement rate from history."""
    recent = await recall_recent_content(store, user_id, limit=50, platform=platform)
    
    rates = [c.engagement_rate for c in recent if c.engagement_rate is not None]
    
    if not rates:
        # Default baseline rates by platform
        defaults = {
            "twitter": 2.0,
            "linkedin": 3.5,
            "instagram": 4.0,
            "facebook": 1.5,
            "tiktok": 5.0,
        }
        return defaults.get(platform, 2.5)
    
    return sum(rates) / len(rates)


async def learn_engagement_patterns(
    store: BaseStore,
    user_id: str,
    platform: str = None
) -> list[EngagementPattern]:
    """Analyze content history to learn engagement patterns."""
    recent = await recall_recent_content(store, user_id, limit=100, platform=platform)
    
    if len(recent) < 10:
        return []
    
    patterns = []
    
    # Analyze by content type
    content_types = {}
    for c in recent:
        ct = c.content_type
        if ct not in content_types:
            content_types[ct] = {"rates": [], "count": 0}
        if c.engagement_rate is not None:
            content_types[ct]["rates"].append(c.engagement_rate)
            content_types[ct]["count"] += 1
    
    avg_overall = await get_average_engagement_rate(store, user_id, platform)
    
    for ct, data in content_types.items():
        if data["rates"]:
            avg_rate = sum(data["rates"]) / len(data["rates"])
            success_rate = avg_rate / avg_overall if avg_overall > 0 else 1.0
            
            patterns.append(EngagementPattern(
                pattern_type="content_type",
                pattern_value=ct,
                success_rate=success_rate,
                sample_size=data["count"],
                confidence=min(data["count"] / 20, 1.0),  # Max confidence at 20 samples
            ))
    
    return patterns

