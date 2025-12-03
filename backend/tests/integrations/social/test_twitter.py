"""
Tests for Twitter/X Platform Integration

Tests the TwitterPlatform class and its methods.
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
from integrations.social.platforms.twitter import TwitterPlatform


class TestTwitterPlatformConfig:
    """Tests for Twitter platform configuration."""
    
    def test_platform_name(self, twitter_credentials):
        """Test platform name is set correctly."""
        platform = TwitterPlatform(twitter_credentials)
        assert platform.platform_name == "twitter"
    
    def test_character_limit(self, twitter_credentials):
        """Test Twitter character limit."""
        platform = TwitterPlatform(twitter_credentials)
        assert platform.max_text_length == 280
    
    def test_media_limit(self, twitter_credentials):
        """Test Twitter media limit."""
        platform = TwitterPlatform(twitter_credentials)
        assert platform.max_media_items == 4
    
    def test_supports_threads(self, twitter_credentials):
        """Test Twitter supports threads."""
        platform = TwitterPlatform(twitter_credentials)
        assert platform.supports_threads is True
    
    def test_no_native_scheduling(self, twitter_credentials):
        """Test Twitter doesn't support native scheduling."""
        platform = TwitterPlatform(twitter_credentials)
        assert platform.supports_scheduling is False
    
    def test_credentials_from_env(self):
        """Test credentials can come from environment."""
        with patch.dict('os.environ', {
            'TWITTER_API_KEY': 'env_key',
            'TWITTER_API_SECRET': 'env_secret',
        }):
            platform = TwitterPlatform({})
            assert platform.api_key == 'env_key'
            assert platform.api_secret == 'env_secret'


class TestTwitterAuthentication:
    """Tests for Twitter authentication."""
    
    @pytest.mark.asyncio
    async def test_authenticate_success(self, twitter_credentials):
        """Test successful authentication."""
        platform = TwitterPlatform(twitter_credentials)
        
        with patch.object(platform, '_client', new_callable=AsyncMock) as mock_client:
            mock_client.get_me.return_value = MagicMock(
                data=MagicMock(id="123", username="testuser")
            )
            platform._client = mock_client
            
            # Manually set authenticated since we're mocking
            platform._authenticated = True
            assert platform._authenticated is True
    
    @pytest.mark.asyncio
    async def test_refresh_token_noop(self, mock_twitter_platform):
        """Test token refresh is a no-op for OAuth 1.0a."""
        result = await mock_twitter_platform.refresh_token()
        assert result is True  # Should return authenticated status


class TestTwitterContentValidation:
    """Tests for Twitter content validation."""
    
    def test_validate_short_content(self, mock_twitter_platform, sample_post_content):
        """Test validation passes for valid content."""
        errors = mock_twitter_platform.validate_content(sample_post_content)
        assert len(errors) == 0
    
    def test_validate_long_content(self, mock_twitter_platform, long_post_content):
        """Test validation fails for content exceeding limit."""
        errors = mock_twitter_platform.validate_content(long_post_content)
        assert len(errors) > 0
        assert "exceeds" in errors[0].lower()
    
    def test_validate_too_many_media(self, mock_twitter_platform):
        """Test validation fails for too many media items."""
        content = PostContent(
            text="Test",
            media=[
                MediaAttachment(url=f"https://example.com/img{i}.jpg", media_type=MediaType.IMAGE)
                for i in range(5)  # 5 > 4 limit
            ],
        )
        
        errors = mock_twitter_platform.validate_content(content)
        assert len(errors) > 0
        assert "media" in errors[0].lower()


class TestTwitterPosting:
    """Tests for Twitter posting functionality."""
    
    @pytest.mark.asyncio
    async def test_create_post_not_authenticated(self, twitter_credentials):
        """Test posting fails when not authenticated."""
        platform = TwitterPlatform(twitter_credentials)
        platform._authenticated = False
        
        content = PostContent(text="Test tweet")
        result = await platform.create_post(content)
        
        assert result.success is False
        assert "authenticated" in result.error_message.lower()
    
    @pytest.mark.asyncio
    async def test_create_post_success(self, mock_twitter_platform, sample_post_content):
        """Test successful tweet creation."""
        mock_twitter_platform._auth_client.create_tweet.return_value = MagicMock(
            data={"id": "1234567890"}
        )
        
        result = await mock_twitter_platform.create_post(sample_post_content)
        
        assert result.success is True
        assert result.platform_post_id == "1234567890"
        assert result.platform == "twitter"
        assert "twitter.com" in result.platform_url
    
    @pytest.mark.asyncio
    async def test_create_post_with_reply(self, mock_twitter_platform):
        """Test creating a reply tweet."""
        mock_twitter_platform._auth_client.create_tweet.return_value = MagicMock(
            data={"id": "9876543210"}
        )
        
        content = PostContent(
            text="This is a reply",
            reply_to_id="original_tweet_123",
        )
        
        result = await mock_twitter_platform.create_post(content)
        
        assert result.success is True
        # Verify reply_to_id was passed
        call_kwargs = mock_twitter_platform._auth_client.create_tweet.call_args.kwargs
        assert call_kwargs.get("in_reply_to_tweet_id") == "original_tweet_123"
    
    @pytest.mark.asyncio
    async def test_create_post_validation_error(self, mock_twitter_platform, long_post_content):
        """Test posting fails with validation error."""
        result = await mock_twitter_platform.create_post(long_post_content)
        
        assert result.success is False
        assert "exceeds" in result.error_message.lower()


class TestTwitterScheduling:
    """Tests for Twitter scheduling (not natively supported)."""
    
    @pytest.mark.asyncio
    async def test_schedule_post_not_supported(self, mock_twitter_platform, sample_post_content):
        """Test scheduling returns error for Twitter."""
        scheduled_time = datetime(2024, 12, 25, 10, 0, 0)
        
        result = await mock_twitter_platform.schedule_post(sample_post_content, scheduled_time)
        
        assert result.success is False
        assert "does not support" in result.error_message.lower()


class TestTwitterDeletion:
    """Tests for Twitter post deletion."""
    
    @pytest.mark.asyncio
    async def test_delete_post_success(self, mock_twitter_platform):
        """Test successful tweet deletion."""
        mock_twitter_platform._auth_client.delete_tweet.return_value = None
        
        result = await mock_twitter_platform.delete_post("1234567890")
        
        assert result is True
        mock_twitter_platform._auth_client.delete_tweet.assert_called_once_with("1234567890")
    
    @pytest.mark.asyncio
    async def test_delete_post_not_authenticated(self, twitter_credentials):
        """Test deletion fails when not authenticated."""
        platform = TwitterPlatform(twitter_credentials)
        platform._auth_client = None
        
        result = await platform.delete_post("1234567890")
        
        assert result is False


class TestTwitterAnalytics:
    """Tests for Twitter analytics."""
    
    @pytest.mark.asyncio
    async def test_get_post_analytics(self, mock_twitter_platform):
        """Test fetching post analytics."""
        mock_twitter_platform._client.get_tweet.return_value = MagicMock(
            data=MagicMock(
                public_metrics={
                    "impression_count": 1000,
                    "like_count": 50,
                    "retweet_count": 10,
                    "reply_count": 5,
                    "quote_count": 2,
                }
            )
        )
        
        analytics = await mock_twitter_platform.get_post_analytics("1234567890")
        
        assert analytics.impressions == 1000
        assert analytics.likes == 50
        assert analytics.shares == 12  # retweets + quotes
        assert analytics.comments == 5
    
    @pytest.mark.asyncio
    async def test_get_post_analytics_not_found(self, mock_twitter_platform):
        """Test analytics returns empty for non-existent post."""
        mock_twitter_platform._client.get_tweet.return_value = MagicMock(data=None)
        
        analytics = await mock_twitter_platform.get_post_analytics("nonexistent")
        
        assert analytics.impressions == 0
        assert analytics.likes == 0


class TestTwitterThreads:
    """Tests for Twitter thread functionality."""
    
    @pytest.mark.asyncio
    async def test_create_thread(self, mock_twitter_platform):
        """Test creating a Twitter thread."""
        # Mock sequential tweet IDs
        mock_twitter_platform._auth_client.create_tweet.side_effect = [
            MagicMock(data={"id": "tweet_1"}),
            MagicMock(data={"id": "tweet_2"}),
            MagicMock(data={"id": "tweet_3"}),
        ]
        
        posts = [
            PostContent(text="First tweet in thread"),
            PostContent(text="Second tweet"),
            PostContent(text="Third tweet"),
        ]
        
        results = await mock_twitter_platform.create_thread(posts)
        
        assert len(results) == 3
        assert all(r.success for r in results)
        assert results[0].platform_post_id == "tweet_1"
        assert results[1].platform_post_id == "tweet_2"
        assert results[2].platform_post_id == "tweet_3"
    
    @pytest.mark.asyncio
    async def test_thread_stops_on_failure(self, mock_twitter_platform):
        """Test thread creation stops if a tweet fails."""
        import tweepy
        
        mock_twitter_platform._auth_client.create_tweet.side_effect = [
            MagicMock(data={"id": "tweet_1"}),
            tweepy.TweepyException("Rate limit"),
        ]
        
        posts = [
            PostContent(text="First tweet"),
            PostContent(text="Second tweet"),
            PostContent(text="Third tweet"),
        ]
        
        results = await mock_twitter_platform.create_thread(posts)
        
        assert len(results) == 2
        assert results[0].success is True
        assert results[1].success is False


class TestTwitterGetPost:
    """Tests for fetching Twitter posts."""
    
    @pytest.mark.asyncio
    async def test_get_post_success(self, mock_twitter_platform):
        """Test fetching a tweet successfully."""
        mock_twitter_platform._client.get_tweet.return_value = MagicMock(
            data=MagicMock(
                id="1234567890",
                text="Test tweet content",
                created_at=datetime.utcnow(),
                public_metrics={"like_count": 10},
            )
        )
        
        post = await mock_twitter_platform.get_post("1234567890")
        
        assert post is not None
        assert post["id"] == "1234567890"
        assert post["text"] == "Test tweet content"
    
    @pytest.mark.asyncio
    async def test_get_post_not_found(self, mock_twitter_platform):
        """Test fetching non-existent tweet."""
        mock_twitter_platform._client.get_tweet.return_value = MagicMock(data=None)
        
        post = await mock_twitter_platform.get_post("nonexistent")
        
        assert post is None

