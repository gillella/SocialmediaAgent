"""
Tests for Unified Social Media Service

Tests the SocialMediaService class that coordinates all platforms.
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

from integrations.social.base import (
    PostContent,
    PostResult,
    AnalyticsData,
    UserProfile,
)
from integrations.social.service import (
    SocialMediaService,
    get_social_media_service,
    tool_post_content,
    tool_get_analytics,
    tool_validate_content,
)


class TestServiceInitialization:
    """Tests for service initialization."""
    
    def test_create_service(self):
        """Test creating a new service instance."""
        service = SocialMediaService()
        
        assert service.get_connected_platforms() == []
    
    def test_singleton_service(self):
        """Test getting singleton service."""
        service1 = get_social_media_service()
        service2 = get_social_media_service()
        
        assert service1 is service2


class TestPlatformConnection:
    """Tests for platform connection management."""
    
    @pytest.mark.asyncio
    async def test_connect_unknown_platform(self):
        """Test connecting unknown platform fails."""
        service = SocialMediaService()
        
        result = await service.connect_platform("unknown_platform", {})
        
        assert result is False
        assert "unknown_platform" not in service.get_connected_platforms()
    
    @pytest.mark.asyncio
    async def test_connect_twitter(self, twitter_credentials):
        """Test connecting Twitter platform."""
        service = SocialMediaService()
        
        with patch('integrations.social.platforms.twitter.TwitterPlatform.authenticate', 
                   new_callable=AsyncMock, return_value=True):
            result = await service.connect_platform("twitter", twitter_credentials)
        
        assert result is True
        assert "twitter" in service.get_connected_platforms()
    
    @pytest.mark.asyncio
    async def test_connect_linkedin(self, linkedin_credentials):
        """Test connecting LinkedIn platform."""
        service = SocialMediaService()
        
        with patch('integrations.social.platforms.linkedin.LinkedInPlatform.authenticate',
                   new_callable=AsyncMock, return_value=True):
            result = await service.connect_platform("linkedin", linkedin_credentials)
        
        assert result is True
        assert "linkedin" in service.get_connected_platforms()
    
    @pytest.mark.asyncio
    async def test_connect_instagram(self, meta_credentials):
        """Test connecting Instagram platform."""
        service = SocialMediaService()
        
        with patch('integrations.social.platforms.meta.MetaPlatform.authenticate',
                   new_callable=AsyncMock, return_value=True):
            result = await service.connect_platform("instagram", meta_credentials)
        
        assert result is True
        assert "instagram" in service.get_connected_platforms()
    
    def test_disconnect_platform(self):
        """Test disconnecting a platform."""
        service = SocialMediaService()
        service._platforms["test"] = MagicMock()
        
        result = service.disconnect_platform("test")
        
        assert result is True
        assert "test" not in service.get_connected_platforms()
    
    def test_disconnect_nonexistent_platform(self):
        """Test disconnecting non-existent platform."""
        service = SocialMediaService()
        
        result = service.disconnect_platform("nonexistent")
        
        assert result is False
    
    def test_is_connected(self):
        """Test checking platform connection status."""
        service = SocialMediaService()
        service._platforms["twitter"] = MagicMock()
        
        assert service.is_connected("twitter") is True
        assert service.is_connected("linkedin") is False


class TestMultiPlatformPosting:
    """Tests for posting to multiple platforms."""
    
    @pytest.mark.asyncio
    async def test_post_to_multiple_platforms(self):
        """Test posting to multiple platforms simultaneously."""
        service = SocialMediaService()
        
        # Create mock platforms with proper MagicMock for sync methods
        mock_twitter = MagicMock()
        mock_twitter.adapt_content.return_value = PostContent(text="Test")
        mock_twitter.validate_content.return_value = []
        mock_twitter.create_post = AsyncMock(return_value=PostResult(
            success=True,
            platform="twitter",
            platform_post_id="tw_123",
        ))
        
        mock_linkedin = MagicMock()
        mock_linkedin.adapt_content.return_value = PostContent(text="Test")
        mock_linkedin.validate_content.return_value = []
        mock_linkedin.create_post = AsyncMock(return_value=PostResult(
            success=True,
            platform="linkedin",
            platform_post_id="li_456",
        ))
        
        service._platforms = {
            "twitter": mock_twitter,
            "linkedin": mock_linkedin,
        }
        
        content = PostContent(text="Hello from AISMM!")
        results = await service.post_to_platforms(content, ["twitter", "linkedin"])
        
        assert len(results) == 2
        assert results["twitter"].success is True
        assert results["linkedin"].success is True
        assert results["twitter"].platform_post_id == "tw_123"
        assert results["linkedin"].platform_post_id == "li_456"
    
    @pytest.mark.asyncio
    async def test_post_to_all_connected(self):
        """Test posting to all connected platforms when none specified."""
        service = SocialMediaService()
        
        mock_platform = MagicMock()
        mock_platform.adapt_content.return_value = PostContent(text="Test")
        mock_platform.validate_content.return_value = []
        mock_platform.create_post = AsyncMock(return_value=PostResult(
            success=True,
            platform="twitter",
            platform_post_id="123",
        ))
        
        service._platforms = {"twitter": mock_platform}
        
        content = PostContent(text="Test post")
        results = await service.post_to_platforms(content)  # No platforms specified
        
        assert len(results) == 1
        assert "twitter" in results
    
    @pytest.mark.asyncio
    async def test_post_to_unconnected_platform(self):
        """Test posting to unconnected platform returns error."""
        service = SocialMediaService()
        
        content = PostContent(text="Test")
        results = await service.post_to_platforms(content, ["twitter"])
        
        assert results["twitter"].success is False
        assert "not connected" in results["twitter"].error_message.lower()
    
    @pytest.mark.asyncio
    async def test_partial_failure(self):
        """Test handling when some platforms fail."""
        service = SocialMediaService()
        
        mock_twitter = MagicMock()
        mock_twitter.adapt_content.return_value = PostContent(text="Test")
        mock_twitter.validate_content.return_value = []
        mock_twitter.create_post = AsyncMock(return_value=PostResult(
            success=True,
            platform="twitter",
            platform_post_id="tw_123",
        ))
        
        mock_linkedin = MagicMock()
        mock_linkedin.adapt_content.return_value = PostContent(text="Test")
        mock_linkedin.validate_content.return_value = []
        mock_linkedin.create_post = AsyncMock(return_value=PostResult(
            success=False,
            platform="linkedin",
            error_message="Rate limit exceeded",
        ))
        
        service._platforms = {
            "twitter": mock_twitter,
            "linkedin": mock_linkedin,
        }
        
        content = PostContent(text="Test")
        results = await service.post_to_platforms(content)
        
        assert results["twitter"].success is True
        assert results["linkedin"].success is False


class TestScheduling:
    """Tests for scheduling posts."""
    
    @pytest.mark.asyncio
    async def test_schedule_post(self):
        """Test scheduling a post."""
        service = SocialMediaService()
        
        mock_platform = AsyncMock()
        mock_platform.supports_scheduling = True
        mock_platform.adapt_content.return_value = PostContent(text="Test")
        mock_platform.schedule_post.return_value = PostResult(
            success=True,
            platform="linkedin",
            platform_post_id="scheduled_123",
        )
        
        service._platforms = {"linkedin": mock_platform}
        
        content = PostContent(text="Scheduled post")
        scheduled_time = datetime.utcnow() + timedelta(days=1)
        
        results = await service.schedule_post(content, scheduled_time, ["linkedin"])
        
        assert results["linkedin"].success is True
    
    @pytest.mark.asyncio
    async def test_schedule_unsupported_platform(self):
        """Test scheduling on platform that doesn't support it."""
        service = SocialMediaService()
        
        mock_platform = AsyncMock()
        mock_platform.supports_scheduling = False
        
        service._platforms = {"twitter": mock_platform}
        
        content = PostContent(text="Test")
        scheduled_time = datetime.utcnow() + timedelta(days=1)
        
        results = await service.schedule_post(content, scheduled_time, ["twitter"])
        
        assert results["twitter"].success is False
        assert "does not support" in results["twitter"].error_message.lower()


class TestAggregatedAnalytics:
    """Tests for aggregated analytics."""
    
    @pytest.mark.asyncio
    async def test_get_aggregated_analytics(self, date_range):
        """Test getting analytics from multiple platforms."""
        start_date, end_date = date_range
        service = SocialMediaService()
        
        mock_twitter = AsyncMock()
        mock_twitter.get_account_analytics.return_value = AnalyticsData(
            impressions=10000,
            likes=500,
            comments=50,
            shares=100,
        )
        
        mock_linkedin = AsyncMock()
        mock_linkedin.get_account_analytics.return_value = AnalyticsData(
            impressions=5000,
            likes=200,
            comments=30,
            shares=50,
        )
        
        service._platforms = {
            "twitter": mock_twitter,
            "linkedin": mock_linkedin,
        }
        
        results = await service.get_aggregated_analytics(start_date, end_date)
        
        assert len(results) == 2
        assert results["twitter"].impressions == 10000
        assert results["linkedin"].impressions == 5000
    
    def test_get_total_analytics(self):
        """Test calculating total analytics across platforms."""
        service = SocialMediaService()
        
        platform_analytics = {
            "twitter": AnalyticsData(
                impressions=10000,
                engagements=500,
                likes=300,
                comments=100,
                shares=100,
            ),
            "linkedin": AnalyticsData(
                impressions=5000,
                engagements=200,
                likes=100,
                comments=50,
                shares=50,
            ),
        }
        
        total = service.get_total_analytics(platform_analytics)
        
        assert total.impressions == 15000
        assert total.engagements == 700
        assert total.likes == 400
        assert total.comments == 150
        assert total.shares == 150
        assert total.engagement_rate == pytest.approx(700 / 15000 * 100, rel=0.01)


class TestContentValidation:
    """Tests for content validation."""
    
    def test_validate_content_all_valid(self):
        """Test validation passes when content is valid for all platforms."""
        service = SocialMediaService()
        
        mock_twitter = MagicMock()
        mock_twitter.validate_content.return_value = []
        
        mock_linkedin = MagicMock()
        mock_linkedin.validate_content.return_value = []
        
        service._platforms = {
            "twitter": mock_twitter,
            "linkedin": mock_linkedin,
        }
        
        content = PostContent(text="Short valid text")
        errors = service.validate_content_for_platforms(content)
        
        assert len(errors) == 0
    
    def test_validate_content_with_errors(self):
        """Test validation returns errors for invalid content."""
        service = SocialMediaService()
        
        mock_twitter = MagicMock()
        mock_twitter.validate_content.return_value = ["Text too long"]
        
        mock_linkedin = MagicMock()
        mock_linkedin.validate_content.return_value = []
        
        service._platforms = {
            "twitter": mock_twitter,
            "linkedin": mock_linkedin,
        }
        
        content = PostContent(text="A" * 300)  # Too long for Twitter
        errors = service.validate_content_for_platforms(content)
        
        assert "twitter" in errors
        assert len(errors["twitter"]) > 0


class TestPlatformLimits:
    """Tests for getting platform limits."""
    
    def test_get_platform_limits(self):
        """Test getting limits for all platforms."""
        service = SocialMediaService()
        
        mock_twitter = MagicMock()
        mock_twitter.max_text_length = 280
        mock_twitter.max_hashtags = 30
        mock_twitter.max_media_items = 4
        mock_twitter.supports_scheduling = False
        mock_twitter.supports_threads = True
        mock_twitter.supports_stories = False
        mock_twitter.supports_reels = False
        mock_twitter.supports_polls = True
        mock_twitter.supports_documents = False
        
        service._platforms = {"twitter": mock_twitter}
        
        limits = service.get_platform_limits()
        
        assert "twitter" in limits
        assert limits["twitter"]["max_text_length"] == 280
        assert limits["twitter"]["supports_threads"] is True


class TestAgentTools:
    """Tests for LangGraph agent tool functions."""
    
    @pytest.mark.asyncio
    async def test_tool_post_content(self):
        """Test the tool_post_content function."""
        with patch('integrations.social.service.get_social_media_service') as mock_get_service:
            mock_service = MagicMock()
            mock_service.post_to_platforms = AsyncMock(return_value={
                "twitter": PostResult(
                    success=True,
                    platform="twitter",
                    platform_post_id="123",
                    platform_url="https://twitter.com/i/status/123",
                )
            })
            mock_get_service.return_value = mock_service
            
            result = await tool_post_content(
                text="Hello!",
                platforms=["twitter"],
                hashtags=["AI"],
            )
            
            assert "twitter" in result
            assert result["twitter"]["success"] is True
            assert result["twitter"]["post_id"] == "123"
    
    @pytest.mark.asyncio
    async def test_tool_validate_content(self):
        """Test the tool_validate_content function."""
        with patch('integrations.social.service.get_social_media_service') as mock_get_service:
            mock_service = MagicMock()
            mock_service.validate_content_for_platforms.return_value = {}
            mock_get_service.return_value = mock_service
            
            result = await tool_validate_content(
                text="Hello!",
                platforms=["twitter"],
            )
            
            assert result == {}


class TestProfileManagement:
    """Tests for profile management."""
    
    @pytest.mark.asyncio
    async def test_get_platform_profiles(self):
        """Test getting profiles for all platforms."""
        service = SocialMediaService()
        
        mock_twitter = AsyncMock()
        mock_twitter.get_user_profile.return_value = UserProfile(
            platform="twitter",
            platform_user_id="123",
            username="testuser",
            follower_count=1000,
        )
        
        service._platforms = {"twitter": mock_twitter}
        
        profiles = await service.get_platform_profiles()
        
        assert "twitter" in profiles
        assert profiles["twitter"].username == "testuser"
        assert profiles["twitter"].follower_count == 1000

