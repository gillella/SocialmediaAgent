"""
Unified Social Media Service

Provides a unified interface for managing multiple social media platforms.
This is the main entry point for social media operations in AISMM.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Type
import structlog

from .base import (
    SocialPlatform,
    PostContent,
    PostResult,
    AnalyticsData,
    UserProfile,
    Comment,
)
from .platforms.twitter import TwitterPlatform
from .platforms.linkedin import LinkedInPlatform
from .platforms.meta import MetaPlatform

logger = structlog.get_logger()


# Platform registry
PLATFORM_CLASSES: Dict[str, Type[SocialPlatform]] = {
    "twitter": TwitterPlatform,
    "linkedin": LinkedInPlatform,
    "facebook": MetaPlatform,
    "instagram": MetaPlatform,
}


class SocialMediaService:
    """
    Unified service for managing social media operations across platforms.
    
    This service:
    - Manages multiple platform connections
    - Provides unified posting, scheduling, and analytics
    - Handles cross-platform content adaptation
    - Aggregates analytics from all platforms
    
    Usage:
        service = SocialMediaService()
        
        # Connect platforms
        await service.connect_platform("twitter", {
            "api_key": "...",
            "api_secret": "...",
            ...
        })
        
        # Post to multiple platforms
        results = await service.post_to_platforms(
            content=PostContent(text="Hello world!", hashtags=["ai", "tech"]),
            platforms=["twitter", "linkedin"]
        )
        
        # Get aggregated analytics
        analytics = await service.get_aggregated_analytics(
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 31)
        )
    """
    
    def __init__(self):
        self._platforms: Dict[str, SocialPlatform] = {}
        self.logger = logger.bind(service="social_media")
    
    # ===========================================
    # Platform Management
    # ===========================================
    
    async def connect_platform(
        self, 
        platform_name: str, 
        credentials: Dict[str, str]
    ) -> bool:
        """
        Connect to a social media platform.
        
        Args:
            platform_name: Name of the platform (twitter, linkedin, facebook, instagram)
            credentials: Platform-specific API credentials
            
        Returns:
            True if connection successful
        """
        if platform_name not in PLATFORM_CLASSES:
            self.logger.error(
                "unknown_platform",
                platform=platform_name,
                available=list(PLATFORM_CLASSES.keys()),
            )
            return False
        
        try:
            # Create platform instance
            platform_class = PLATFORM_CLASSES[platform_name]
            
            if platform_name in ["facebook", "instagram"]:
                platform = platform_class(credentials, target_platform=platform_name)
            else:
                platform = platform_class(credentials)
            
            # Authenticate
            if await platform.authenticate():
                self._platforms[platform_name] = platform
                self.logger.info(
                    "platform_connected",
                    platform=platform_name,
                )
                return True
            
            self.logger.error("platform_auth_failed", platform=platform_name)
            return False
            
        except Exception as e:
            self.logger.error(
                "platform_connection_error",
                platform=platform_name,
                error=str(e),
            )
            return False
    
    def disconnect_platform(self, platform_name: str) -> bool:
        """Disconnect from a platform."""
        if platform_name in self._platforms:
            del self._platforms[platform_name]
            self.logger.info("platform_disconnected", platform=platform_name)
            return True
        return False
    
    def get_connected_platforms(self) -> List[str]:
        """Get list of connected platform names."""
        return list(self._platforms.keys())
    
    def is_connected(self, platform_name: str) -> bool:
        """Check if a platform is connected."""
        return platform_name in self._platforms
    
    async def get_platform_profiles(self) -> Dict[str, UserProfile]:
        """Get profiles for all connected platforms."""
        profiles = {}
        
        for name, platform in self._platforms.items():
            try:
                profile = await platform.get_user_profile()
                profiles[name] = profile
            except Exception as e:
                self.logger.error(
                    "profile_fetch_error",
                    platform=name,
                    error=str(e),
                )
        
        return profiles
    
    # ===========================================
    # Posting Operations
    # ===========================================
    
    async def post_to_platforms(
        self,
        content: PostContent,
        platforms: Optional[List[str]] = None,
    ) -> Dict[str, PostResult]:
        """
        Post content to multiple platforms.
        
        Args:
            content: The content to post
            platforms: List of platforms to post to (None = all connected)
            
        Returns:
            Dictionary of platform name -> PostResult
        """
        target_platforms = platforms or self.get_connected_platforms()
        results: Dict[str, PostResult] = {}
        
        # Create tasks for parallel posting
        async def post_to_platform(name: str) -> tuple[str, PostResult]:
            platform = self._platforms.get(name)
            if not platform:
                return name, PostResult(
                    success=False,
                    platform=name,
                    error_message=f"Platform {name} not connected",
                )
            
            # Adapt content for the platform
            adapted_content = platform.adapt_content(content)
            
            # Validate before posting
            errors = platform.validate_content(adapted_content)
            if errors:
                return name, PostResult(
                    success=False,
                    platform=name,
                    error_message="; ".join(errors),
                )
            
            # Post
            result = await platform.create_post(adapted_content)
            return name, result
        
        # Run posts in parallel
        tasks = [post_to_platform(name) for name in target_platforms]
        post_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in post_results:
            if isinstance(result, Exception):
                self.logger.error("post_exception", error=str(result))
            else:
                name, post_result = result
                results[name] = post_result
        
        # Log summary
        successful = sum(1 for r in results.values() if r.success)
        self.logger.info(
            "multi_platform_post_complete",
            total=len(results),
            successful=successful,
            failed=len(results) - successful,
        )
        
        return results
    
    async def schedule_post(
        self,
        content: PostContent,
        scheduled_time: datetime,
        platforms: Optional[List[str]] = None,
    ) -> Dict[str, PostResult]:
        """
        Schedule content for future posting.
        
        Args:
            content: The content to post
            scheduled_time: When to publish
            platforms: Target platforms (None = all connected)
            
        Returns:
            Dictionary of platform name -> PostResult
        """
        target_platforms = platforms or self.get_connected_platforms()
        results: Dict[str, PostResult] = {}
        
        for name in target_platforms:
            platform = self._platforms.get(name)
            if not platform:
                results[name] = PostResult(
                    success=False,
                    platform=name,
                    error_message=f"Platform {name} not connected",
                )
                continue
            
            # Check if platform supports scheduling
            if not platform.supports_scheduling:
                results[name] = PostResult(
                    success=False,
                    platform=name,
                    error_message=f"{name} does not support native scheduling. Use AISMM scheduler.",
                )
                continue
            
            adapted_content = platform.adapt_content(content)
            result = await platform.schedule_post(adapted_content, scheduled_time)
            results[name] = result
        
        return results
    
    async def delete_post(
        self,
        platform_name: str,
        post_id: str,
    ) -> bool:
        """Delete a post from a platform."""
        platform = self._platforms.get(platform_name)
        if not platform:
            return False
        
        return await platform.delete_post(post_id)
    
    # ===========================================
    # Analytics Operations
    # ===========================================
    
    async def get_post_analytics(
        self,
        platform_name: str,
        post_id: str,
    ) -> AnalyticsData:
        """Get analytics for a specific post."""
        platform = self._platforms.get(platform_name)
        if not platform:
            return AnalyticsData()
        
        return await platform.get_post_analytics(post_id)
    
    async def get_aggregated_analytics(
        self,
        start_date: datetime,
        end_date: datetime,
        platforms: Optional[List[str]] = None,
    ) -> Dict[str, AnalyticsData]:
        """
        Get aggregated analytics across platforms.
        
        Args:
            start_date: Start of analytics period
            end_date: End of analytics period
            platforms: Platforms to include (None = all connected)
            
        Returns:
            Dictionary of platform name -> AnalyticsData
        """
        target_platforms = platforms or self.get_connected_platforms()
        results: Dict[str, AnalyticsData] = {}
        
        async def get_analytics(name: str) -> tuple[str, AnalyticsData]:
            platform = self._platforms.get(name)
            if not platform:
                return name, AnalyticsData()
            
            return name, await platform.get_account_analytics(start_date, end_date)
        
        tasks = [get_analytics(name) for name in target_platforms]
        analytics_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in analytics_results:
            if isinstance(result, Exception):
                self.logger.error("analytics_exception", error=str(result))
            else:
                name, analytics = result
                results[name] = analytics
        
        return results
    
    def get_total_analytics(
        self,
        platform_analytics: Dict[str, AnalyticsData]
    ) -> AnalyticsData:
        """
        Calculate totals across all platforms.
        
        Args:
            platform_analytics: Analytics data per platform
            
        Returns:
            Aggregated AnalyticsData
        """
        total = AnalyticsData()
        
        for analytics in platform_analytics.values():
            total.impressions += analytics.impressions
            total.reach += analytics.reach
            total.engagements += analytics.engagements
            total.likes += analytics.likes
            total.comments += analytics.comments
            total.shares += analytics.shares
            total.saves += analytics.saves
            total.clicks += analytics.clicks
            total.video_views += analytics.video_views
        
        # Calculate engagement rate
        if total.impressions > 0:
            total.engagement_rate = (total.engagements / total.impressions) * 100
        
        return total
    
    # ===========================================
    # Engagement Operations
    # ===========================================
    
    async def get_comments(
        self,
        platform_name: str,
        post_id: str,
        limit: int = 50,
    ) -> List[Comment]:
        """Get comments on a post."""
        platform = self._platforms.get(platform_name)
        if not platform:
            return []
        
        return await platform.get_comments(post_id, limit)
    
    async def reply_to_comment(
        self,
        platform_name: str,
        post_id: str,
        comment_id: str,
        text: str,
    ) -> PostResult:
        """Reply to a comment."""
        platform = self._platforms.get(platform_name)
        if not platform:
            return PostResult(
                success=False,
                platform=platform_name,
                error_message="Platform not connected",
            )
        
        return await platform.reply_to_comment(post_id, comment_id, text)
    
    async def get_all_recent_comments(
        self,
        limit_per_platform: int = 20,
    ) -> Dict[str, List[Comment]]:
        """
        Get recent comments across all connected platforms.
        
        Note: This requires tracking published posts to query their comments.
        In production, this would query a database of published posts.
        """
        # This is a placeholder - actual implementation would:
        # 1. Query database for recent posts
        # 2. Fetch comments for each post
        # 3. Aggregate and sort by date
        return {}
    
    # ===========================================
    # Content Utilities
    # ===========================================
    
    def adapt_content_for_platform(
        self,
        content: PostContent,
        platform_name: str,
    ) -> PostContent:
        """
        Adapt content for a specific platform.
        
        Args:
            content: Original content
            platform_name: Target platform
            
        Returns:
            Adapted content
        """
        platform = self._platforms.get(platform_name)
        if platform:
            return platform.adapt_content(content)
        return content
    
    def validate_content_for_platforms(
        self,
        content: PostContent,
        platforms: Optional[List[str]] = None,
    ) -> Dict[str, List[str]]:
        """
        Validate content against platform requirements.
        
        Args:
            content: Content to validate
            platforms: Platforms to validate against
            
        Returns:
            Dictionary of platform name -> list of validation errors
        """
        target_platforms = platforms or self.get_connected_platforms()
        validation_results: Dict[str, List[str]] = {}
        
        for name in target_platforms:
            platform = self._platforms.get(name)
            if platform:
                errors = platform.validate_content(content)
                if errors:
                    validation_results[name] = errors
        
        return validation_results
    
    def get_platform_limits(self) -> Dict[str, Dict[str, Any]]:
        """Get limits for all connected platforms."""
        limits = {}
        
        for name, platform in self._platforms.items():
            limits[name] = {
                "max_text_length": platform.max_text_length,
                "max_hashtags": platform.max_hashtags,
                "max_media_items": platform.max_media_items,
                "supports_scheduling": platform.supports_scheduling,
                "supports_threads": platform.supports_threads,
                "supports_stories": platform.supports_stories,
                "supports_reels": platform.supports_reels,
                "supports_polls": platform.supports_polls,
                "supports_documents": platform.supports_documents,
            }
        
        return limits


# ===========================================
# Agent Tools (for LangGraph integration)
# ===========================================

# Create a singleton service instance for agent tools
_service_instance: Optional[SocialMediaService] = None


def get_social_media_service() -> SocialMediaService:
    """Get or create the social media service singleton."""
    global _service_instance
    if _service_instance is None:
        _service_instance = SocialMediaService()
    return _service_instance


# These functions can be used as LangGraph tools

async def tool_post_content(
    text: str,
    platforms: List[str],
    hashtags: Optional[List[str]] = None,
    link_url: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Post content to social media platforms.
    
    Args:
        text: The post text
        platforms: List of platforms to post to (twitter, linkedin, instagram, facebook)
        hashtags: Optional list of hashtags
        link_url: Optional link to include
        
    Returns:
        Dictionary with results per platform
    """
    service = get_social_media_service()
    
    content = PostContent(
        text=text,
        hashtags=hashtags or [],
        link_url=link_url,
    )
    
    results = await service.post_to_platforms(content, platforms)
    
    return {
        name: {
            "success": result.success,
            "post_id": result.platform_post_id,
            "url": result.platform_url,
            "error": result.error_message,
        }
        for name, result in results.items()
    }


async def tool_get_analytics(
    platform: str,
    post_id: Optional[str] = None,
    days: int = 7,
) -> Dict[str, Any]:
    """
    Get analytics for a platform or specific post.
    
    Args:
        platform: Platform name
        post_id: Optional specific post ID
        days: Number of days for account analytics (default 7)
        
    Returns:
        Analytics data
    """
    service = get_social_media_service()
    
    if post_id:
        analytics = await service.get_post_analytics(platform, post_id)
    else:
        end_date = datetime.utcnow()
        start_date = datetime.utcnow() - timedelta(days=days)
        platform_analytics = await service.get_aggregated_analytics(
            start_date, end_date, [platform]
        )
        analytics = platform_analytics.get(platform, AnalyticsData())
    
    return {
        "impressions": analytics.impressions,
        "reach": analytics.reach,
        "engagements": analytics.engagements,
        "likes": analytics.likes,
        "comments": analytics.comments,
        "shares": analytics.shares,
        "engagement_rate": analytics.engagement_rate,
    }


async def tool_validate_content(
    text: str,
    platforms: List[str],
    hashtags: Optional[List[str]] = None,
) -> Dict[str, List[str]]:
    """
    Validate content before posting.
    
    Args:
        text: Post text
        platforms: Platforms to validate against
        hashtags: Optional hashtags
        
    Returns:
        Dictionary of platform -> validation errors (empty if valid)
    """
    service = get_social_media_service()
    
    content = PostContent(
        text=text,
        hashtags=hashtags or [],
    )
    
    return service.validate_content_for_platforms(content, platforms)


# Import for timedelta in tools
from datetime import timedelta

