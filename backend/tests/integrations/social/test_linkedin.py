"""
Tests for LinkedIn Platform Integration

Tests the LinkedInPlatform class and its methods.
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch
import httpx

from integrations.social.base import (
    PostContent,
    PostResult,
    AnalyticsData,
    MediaAttachment,
    MediaType,
)
from integrations.social.platforms.linkedin import LinkedInPlatform


class TestLinkedInPlatformConfig:
    """Tests for LinkedIn platform configuration."""
    
    def test_platform_name(self, linkedin_credentials):
        """Test platform name is set correctly."""
        platform = LinkedInPlatform(linkedin_credentials)
        assert platform.platform_name == "linkedin"
    
    def test_character_limit(self, linkedin_credentials):
        """Test LinkedIn character limit."""
        platform = LinkedInPlatform(linkedin_credentials)
        assert platform.max_text_length == 3000
    
    def test_supports_scheduling(self, linkedin_credentials):
        """Test LinkedIn supports scheduling."""
        platform = LinkedInPlatform(linkedin_credentials)
        assert platform.supports_scheduling is True
    
    def test_supports_documents(self, linkedin_credentials):
        """Test LinkedIn supports document uploads."""
        platform = LinkedInPlatform(linkedin_credentials)
        assert platform.supports_documents is True
    
    def test_no_threads(self, linkedin_credentials):
        """Test LinkedIn doesn't support threads."""
        platform = LinkedInPlatform(linkedin_credentials)
        assert platform.supports_threads is False


class TestLinkedInAuthentication:
    """Tests for LinkedIn authentication."""
    
    @pytest.mark.asyncio
    async def test_authenticate_success(self, linkedin_credentials):
        """Test successful LinkedIn authentication."""
        platform = LinkedInPlatform(linkedin_credentials)
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "sub": "user123",
            "name": "Test User",
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        
        # Make _get_client return a coroutine that resolves to the mock_client
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            result = await platform.authenticate()
        
        assert result is True
        assert platform._authenticated is True
        assert platform._user_id == "user123"
    
    @pytest.mark.asyncio
    async def test_authenticate_failure(self, linkedin_credentials):
        """Test failed LinkedIn authentication."""
        platform = LinkedInPlatform(linkedin_credentials)
        
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            result = await platform.authenticate()
        
        assert result is False


class TestLinkedInContentValidation:
    """Tests for LinkedIn content validation."""
    
    def test_validate_normal_content(self, mock_linkedin_platform, sample_post_content):
        """Test validation passes for normal content."""
        errors = mock_linkedin_platform.validate_content(sample_post_content)
        assert len(errors) == 0
    
    def test_validate_long_content_ok(self, mock_linkedin_platform):
        """Test LinkedIn allows longer content than Twitter."""
        content = PostContent(text="A" * 2500)  # Within 3000 limit
        
        errors = mock_linkedin_platform.validate_content(content)
        assert len(errors) == 0
    
    def test_validate_exceeds_limit(self, mock_linkedin_platform):
        """Test validation fails for content exceeding 3000 chars."""
        content = PostContent(text="A" * 3100)
        
        errors = mock_linkedin_platform.validate_content(content)
        assert len(errors) > 0


class TestLinkedInPosting:
    """Tests for LinkedIn posting functionality."""
    
    @pytest.mark.asyncio
    async def test_create_post_not_authenticated(self, linkedin_credentials):
        """Test posting fails when not authenticated."""
        platform = LinkedInPlatform(linkedin_credentials)
        platform._authenticated = False
        
        content = PostContent(text="Test post")
        result = await platform.create_post(content)
        
        assert result.success is False
        assert "authenticated" in result.error_message.lower()
    
    @pytest.mark.asyncio
    async def test_create_post_success(self, mock_linkedin_platform, sample_post_content):
        """Test successful LinkedIn post creation."""
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.headers = {"x-restli-id": "urn:li:share:123456"}
        mock_response.content = b'{}'
        mock_response.json.return_value = {}
        
        mock_linkedin_platform._http_client.post.return_value = mock_response
        
        async def mock_get_client():
            return mock_linkedin_platform._http_client
        
        with patch.object(mock_linkedin_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_linkedin_platform.create_post(sample_post_content)
        
        assert result.success is True
        assert result.platform == "linkedin"
        assert result.platform_post_id == "urn:li:share:123456"
    
    @pytest.mark.asyncio
    async def test_create_post_with_link(self, mock_linkedin_platform):
        """Test creating post with link preview."""
        content = PostContent(
            text="Check out this article!",
            link_url="https://example.com/article",
            link_preview=True,
        )
        
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.headers = {"x-restli-id": "urn:li:share:789"}
        mock_response.content = b'{}'
        mock_response.json.return_value = {}
        
        mock_linkedin_platform._http_client.post.return_value = mock_response
        
        async def mock_get_client():
            return mock_linkedin_platform._http_client
        
        with patch.object(mock_linkedin_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_linkedin_platform.create_post(content)
        
        assert result.success is True


class TestLinkedInScheduling:
    """Tests for LinkedIn scheduling."""
    
    @pytest.mark.asyncio
    async def test_schedule_post_success(self, mock_linkedin_platform, sample_post_content):
        """Test successful post scheduling."""
        scheduled_time = datetime(2024, 12, 25, 10, 0, 0)
        
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.headers = {"x-restli-id": "urn:li:scheduledShare:456"}
        
        mock_linkedin_platform._http_client.post.return_value = mock_response
        
        async def mock_get_client():
            return mock_linkedin_platform._http_client
        
        with patch.object(mock_linkedin_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_linkedin_platform.schedule_post(sample_post_content, scheduled_time)
        
        assert result.success is True
        assert result.platform_post_id == "urn:li:scheduledShare:456"
    
    @pytest.mark.asyncio
    async def test_schedule_post_not_authenticated(self, linkedin_credentials, sample_post_content):
        """Test scheduling fails when not authenticated."""
        platform = LinkedInPlatform(linkedin_credentials)
        platform._authenticated = False
        
        result = await platform.schedule_post(
            sample_post_content, 
            datetime(2024, 12, 25, 10, 0, 0)
        )
        
        assert result.success is False


class TestLinkedInDeletion:
    """Tests for LinkedIn post deletion."""
    
    @pytest.mark.asyncio
    async def test_delete_post_success(self, mock_linkedin_platform):
        """Test successful post deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 204
        
        mock_linkedin_platform._http_client.delete.return_value = mock_response
        
        async def mock_get_client():
            return mock_linkedin_platform._http_client
        
        with patch.object(mock_linkedin_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_linkedin_platform.delete_post("urn:li:share:123")
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_delete_post_failure(self, mock_linkedin_platform):
        """Test failed post deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        
        mock_linkedin_platform._http_client.delete.return_value = mock_response
        
        async def mock_get_client():
            return mock_linkedin_platform._http_client
        
        with patch.object(mock_linkedin_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_linkedin_platform.delete_post("urn:li:share:nonexistent")
        
        assert result is False


class TestLinkedInAnalytics:
    """Tests for LinkedIn analytics."""
    
    @pytest.mark.asyncio
    async def test_get_post_analytics(self, mock_linkedin_platform):
        """Test fetching post analytics."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "likesSummary": {"totalLikes": 100},
            "commentsSummary": {"totalComments": 25},
            "sharesSummary": {"totalShares": 10},
        }
        
        mock_linkedin_platform._http_client.get.return_value = mock_response
        
        async def mock_get_client():
            return mock_linkedin_platform._http_client
        
        with patch.object(mock_linkedin_platform, '_get_client', side_effect=mock_get_client):
            analytics = await mock_linkedin_platform.get_post_analytics("urn:li:share:123")
        
        assert analytics.likes == 100
        assert analytics.comments == 25
        assert analytics.shares == 10
        assert analytics.engagements == 135  # 100 + 25 + 10


class TestLinkedInContentAdaptation:
    """Tests for LinkedIn content adaptation."""
    
    def test_adapt_limits_hashtags(self, mock_linkedin_platform):
        """Test content adaptation limits hashtags to 5."""
        content = PostContent(
            text="Test post",
            hashtags=["one", "two", "three", "four", "five", "six", "seven"],
        )
        
        adapted = mock_linkedin_platform.adapt_content(content)
        
        assert len(adapted.hashtags) == 5


class TestLinkedInUserProfile:
    """Tests for LinkedIn user profile."""
    
    @pytest.mark.asyncio
    async def test_get_user_profile(self, mock_linkedin_platform):
        """Test fetching user profile."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "sub": "user123",
            "name": "John Doe",
            "email": "john@example.com",
            "picture": "https://example.com/avatar.jpg",
        }
        
        mock_linkedin_platform._http_client.get.return_value = mock_response
        
        async def mock_get_client():
            return mock_linkedin_platform._http_client
        
        with patch.object(mock_linkedin_platform, '_get_client', side_effect=mock_get_client):
            profile = await mock_linkedin_platform.get_user_profile()
        
        assert profile.platform == "linkedin"
        assert profile.display_name == "John Doe"
        assert profile.avatar_url == "https://example.com/avatar.jpg"

