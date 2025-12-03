"""
Tests for Meta Platform Integration (Facebook & Instagram)

Tests the MetaPlatform class and its methods.
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

from integrations.social.base import (
    PostContent,
    PostResult,
    AnalyticsData,
    MediaAttachment,
    MediaType,
)
from integrations.social.platforms.meta import MetaPlatform


class TestMetaPlatformConfig:
    """Tests for Meta platform configuration."""
    
    def test_instagram_platform_name(self, meta_credentials):
        """Test Instagram platform name."""
        platform = MetaPlatform(meta_credentials, target_platform="instagram")
        assert platform.platform_name == "instagram"
    
    def test_facebook_platform_name(self, meta_credentials):
        """Test Facebook platform name."""
        platform = MetaPlatform(meta_credentials, target_platform="facebook")
        assert platform.platform_name == "facebook"
    
    def test_instagram_character_limit(self, meta_credentials):
        """Test Instagram character limit (2200)."""
        platform = MetaPlatform(meta_credentials, target_platform="instagram")
        assert platform.max_text_length == 2200
    
    def test_facebook_character_limit(self, meta_credentials):
        """Test Facebook character limit (63206)."""
        platform = MetaPlatform(meta_credentials, target_platform="facebook")
        assert platform.max_text_length == 63206
    
    def test_supports_stories(self, meta_credentials):
        """Test Meta supports stories."""
        platform = MetaPlatform(meta_credentials)
        assert platform.supports_stories is True
    
    def test_supports_reels(self, meta_credentials):
        """Test Meta supports reels."""
        platform = MetaPlatform(meta_credentials)
        assert platform.supports_reels is True
    
    def test_carousel_limit(self, meta_credentials):
        """Test carousel media limit."""
        platform = MetaPlatform(meta_credentials)
        assert platform.max_media_items == 10


class TestMetaAuthentication:
    """Tests for Meta authentication."""
    
    @pytest.mark.asyncio
    async def test_authenticate_success(self, meta_credentials):
        """Test successful Meta authentication."""
        platform = MetaPlatform(meta_credentials)
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": {"is_valid": True, "app_id": "123456"}
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            result = await platform.authenticate()
        
        assert result is True
        assert platform._authenticated is True
    
    @pytest.mark.asyncio
    async def test_authenticate_invalid_token(self, meta_credentials):
        """Test authentication with invalid token."""
        platform = MetaPlatform(meta_credentials)
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": {"is_valid": False}
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            result = await platform.authenticate()
        
        assert result is False


class TestInstagramPosting:
    """Tests for Instagram posting functionality."""
    
    @pytest.mark.asyncio
    async def test_instagram_requires_media(self, mock_meta_platform):
        """Test Instagram posts require media."""
        content = PostContent(text="Just text, no image")
        
        result = await mock_meta_platform.create_post(content)
        
        assert result.success is False
        assert "require" in result.error_message.lower()
        assert "image" in result.error_message.lower() or "video" in result.error_message.lower()
    
    @pytest.mark.asyncio
    async def test_instagram_post_with_image(self, mock_meta_platform, sample_post_with_media):
        """Test Instagram post with image."""
        # Mock container creation
        container_response = MagicMock()
        container_response.status_code = 200
        container_response.json.return_value = {"id": "container_123"}
        
        # Mock publish
        publish_response = MagicMock()
        publish_response.status_code = 200
        publish_response.json.return_value = {"id": "post_456"}
        
        mock_meta_platform._http_client.post.side_effect = [
            container_response,
            publish_response,
        ]
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_meta_platform.create_post(sample_post_with_media)
        
        assert result.success is True
        assert result.platform == "instagram"
        assert result.platform_post_id == "post_456"
    
    @pytest.mark.asyncio
    async def test_instagram_carousel(self, mock_meta_platform):
        """Test Instagram carousel post."""
        content = PostContent(
            text="Check out these photos!",
            media=[
                MediaAttachment(url="https://example.com/img1.jpg", media_type=MediaType.IMAGE),
                MediaAttachment(url="https://example.com/img2.jpg", media_type=MediaType.IMAGE),
                MediaAttachment(url="https://example.com/img3.jpg", media_type=MediaType.IMAGE),
            ],
        )
        
        # Mock child creation (3 times) + container + publish
        child_response = MagicMock()
        child_response.status_code = 200
        child_response.json.return_value = {"id": "child_id"}
        
        container_response = MagicMock()
        container_response.status_code = 200
        container_response.json.return_value = {"id": "carousel_container"}
        
        publish_response = MagicMock()
        publish_response.status_code = 200
        publish_response.json.return_value = {"id": "carousel_post_789"}
        
        mock_meta_platform._http_client.post.side_effect = [
            child_response, child_response, child_response,  # 3 children
            container_response,
            publish_response,
        ]
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_meta_platform.create_post(content)
        
        assert result.success is True


class TestFacebookPosting:
    """Tests for Facebook posting functionality."""
    
    @pytest.mark.asyncio
    async def test_facebook_text_post(self, meta_credentials):
        """Test Facebook text-only post."""
        platform = MetaPlatform(meta_credentials, target_platform="facebook")
        platform._authenticated = True
        
        mock_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": "page_post_123"}
        mock_client.post.return_value = mock_response
        
        platform._http_client = mock_client
        
        content = PostContent(text="Hello Facebook!")
        
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            result = await platform.create_post(content)
        
        assert result.success is True
        assert result.platform == "facebook"
    
    @pytest.mark.asyncio
    async def test_facebook_post_with_link(self, meta_credentials):
        """Test Facebook post with link."""
        platform = MetaPlatform(meta_credentials, target_platform="facebook")
        platform._authenticated = True
        
        mock_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": "link_post_456"}
        mock_client.post.return_value = mock_response
        
        platform._http_client = mock_client
        
        content = PostContent(
            text="Check this out!",
            link_url="https://example.com/article",
        )
        
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            result = await platform.create_post(content)
        
        assert result.success is True


class TestMetaScheduling:
    """Tests for Meta scheduling."""
    
    @pytest.mark.asyncio
    async def test_facebook_schedule_success(self, meta_credentials):
        """Test Facebook scheduled post."""
        platform = MetaPlatform(meta_credentials, target_platform="facebook")
        platform._authenticated = True
        
        mock_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": "scheduled_post_123"}
        mock_client.post.return_value = mock_response
        
        platform._http_client = mock_client
        
        content = PostContent(text="Scheduled post!")
        scheduled_time = datetime(2024, 12, 25, 10, 0, 0)
        
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            result = await platform.schedule_post(content, scheduled_time)
        
        assert result.success is True
    
    @pytest.mark.asyncio
    async def test_instagram_schedule_not_supported(self, mock_meta_platform, sample_post_with_media):
        """Test Instagram scheduling returns use AISMM scheduler message."""
        scheduled_time = datetime(2024, 12, 25, 10, 0, 0)
        
        result = await mock_meta_platform.schedule_post(sample_post_with_media, scheduled_time)
        
        assert result.success is False
        assert "scheduler" in result.error_message.lower()


class TestMetaDeletion:
    """Tests for Meta post deletion."""
    
    @pytest.mark.asyncio
    async def test_delete_post_success(self, mock_meta_platform):
        """Test successful post deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        
        mock_meta_platform._http_client.delete.return_value = mock_response
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_meta_platform.delete_post("post_123")
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_delete_post_failure(self, mock_meta_platform):
        """Test failed post deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        
        mock_meta_platform._http_client.delete.return_value = mock_response
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_meta_platform.delete_post("nonexistent")
        
        assert result is False


class TestMetaAnalytics:
    """Tests for Meta analytics."""
    
    @pytest.mark.asyncio
    async def test_get_instagram_post_analytics(self, mock_meta_platform):
        """Test fetching Instagram post analytics."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": [
                {"name": "impressions", "values": [{"value": 5000}]},
                {"name": "reach", "values": [{"value": 4000}]},
                {"name": "engagement", "values": [{"value": 300}]},
                {"name": "likes", "values": [{"value": 200}]},
                {"name": "comments", "values": [{"value": 50}]},
                {"name": "saved", "values": [{"value": 50}]},
            ]
        }
        
        mock_meta_platform._http_client.get.return_value = mock_response
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            analytics = await mock_meta_platform.get_post_analytics("post_123")
        
        assert analytics.impressions == 5000
        assert analytics.reach == 4000
        assert analytics.likes == 200
        assert analytics.saves == 50
    
    @pytest.mark.asyncio
    async def test_get_facebook_post_analytics(self, meta_credentials):
        """Test fetching Facebook post analytics."""
        platform = MetaPlatform(meta_credentials, target_platform="facebook")
        platform._authenticated = True
        
        mock_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "likes": {"summary": {"total_count": 150}},
            "comments": {"summary": {"total_count": 30}},
            "shares": {"count": 20},
        }
        mock_client.get.return_value = mock_response
        
        platform._http_client = mock_client
        
        async def mock_get_client():
            return mock_client
        
        with patch.object(platform, '_get_client', side_effect=mock_get_client):
            analytics = await platform.get_post_analytics("post_456")
        
        assert analytics.likes == 150
        assert analytics.comments == 30
        assert analytics.shares == 20


class TestInstagramStories:
    """Tests for Instagram Stories."""
    
    @pytest.mark.asyncio
    async def test_create_story(self, mock_meta_platform):
        """Test creating an Instagram Story."""
        media = MediaAttachment(
            url="https://example.com/story_image.jpg",
            media_type=MediaType.IMAGE,
        )
        
        container_response = MagicMock()
        container_response.status_code = 200
        container_response.json.return_value = {"id": "story_container"}
        
        publish_response = MagicMock()
        publish_response.status_code = 200
        publish_response.json.return_value = {"id": "story_post_123"}
        
        mock_meta_platform._http_client.post.side_effect = [
            container_response,
            publish_response,
        ]
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_meta_platform.create_story(media)
        
        assert result.success is True
        assert result.platform_post_id == "story_post_123"
    
    @pytest.mark.asyncio
    async def test_story_facebook_not_supported(self, meta_credentials):
        """Test stories not supported on Facebook."""
        platform = MetaPlatform(meta_credentials, target_platform="facebook")
        
        media = MediaAttachment(
            url="https://example.com/image.jpg",
            media_type=MediaType.IMAGE,
        )
        
        result = await platform.create_story(media)
        
        assert result.success is False
        assert "instagram" in result.error_message.lower()


class TestMetaComments:
    """Tests for Meta comment operations."""
    
    @pytest.mark.asyncio
    async def test_get_comments(self, mock_meta_platform):
        """Test fetching comments."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": [
                {
                    "id": "comment_1",
                    "from": {"id": "user_1", "name": "User One"},
                    "message": "Great post!",
                    "created_time": "2024-01-15T10:00:00+0000",
                    "like_count": 5,
                },
                {
                    "id": "comment_2",
                    "from": {"id": "user_2", "name": "User Two"},
                    "message": "Thanks for sharing!",
                    "created_time": "2024-01-15T11:00:00+0000",
                    "like_count": 3,
                },
            ]
        }
        
        mock_meta_platform._http_client.get.return_value = mock_response
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            comments = await mock_meta_platform.get_comments("post_123", limit=10)
        
        assert len(comments) == 2
        assert comments[0].text == "Great post!"
        assert comments[1].like_count == 3
    
    @pytest.mark.asyncio
    async def test_reply_to_comment(self, mock_meta_platform):
        """Test replying to a comment."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": "reply_123"}
        
        mock_meta_platform._http_client.post.return_value = mock_response
        
        async def mock_get_client():
            return mock_meta_platform._http_client
        
        with patch.object(mock_meta_platform, '_get_client', side_effect=mock_get_client):
            result = await mock_meta_platform.reply_to_comment(
                post_id="post_123",
                comment_id="comment_1",
                text="Thank you!",
            )
        
        assert result.success is True
        assert result.platform_post_id == "reply_123"

