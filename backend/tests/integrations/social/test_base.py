"""
Tests for Social Media Base Classes

Tests the abstract interfaces, data classes, and utility methods.
"""

import pytest
from datetime import datetime

from integrations.social.base import (
    PostContent,
    PostResult,
    AnalyticsData,
    UserProfile,
    Comment,
    DirectMessage,
    MediaAttachment,
    MediaType,
    PostStatus,
)


class TestMediaType:
    """Tests for MediaType enum."""
    
    def test_media_type_values(self):
        """Test all media type values exist."""
        assert MediaType.IMAGE == "image"
        assert MediaType.VIDEO == "video"
        assert MediaType.GIF == "gif"
        assert MediaType.CAROUSEL == "carousel"
        assert MediaType.DOCUMENT == "document"
    
    def test_media_type_is_string(self):
        """Test media types are string enums."""
        assert isinstance(MediaType.IMAGE.value, str)
        assert str(MediaType.IMAGE) == "MediaType.IMAGE"


class TestPostStatus:
    """Tests for PostStatus enum."""
    
    def test_post_status_values(self):
        """Test all post status values exist."""
        assert PostStatus.DRAFT == "draft"
        assert PostStatus.SCHEDULED == "scheduled"
        assert PostStatus.PUBLISHING == "publishing"
        assert PostStatus.PUBLISHED == "published"
        assert PostStatus.FAILED == "failed"
        assert PostStatus.DELETED == "deleted"


class TestMediaAttachment:
    """Tests for MediaAttachment dataclass."""
    
    def test_create_image_attachment(self):
        """Test creating an image attachment."""
        attachment = MediaAttachment(
            url="https://example.com/image.jpg",
            media_type=MediaType.IMAGE,
            alt_text="A test image",
        )
        
        assert attachment.url == "https://example.com/image.jpg"
        assert attachment.media_type == MediaType.IMAGE
        assert attachment.alt_text == "A test image"
        assert attachment.thumbnail_url is None
        assert attachment.duration_seconds is None
    
    def test_create_video_attachment(self):
        """Test creating a video attachment with duration."""
        attachment = MediaAttachment(
            url="https://example.com/video.mp4",
            media_type=MediaType.VIDEO,
            duration_seconds=120,
            file_size_bytes=10_000_000,
        )
        
        assert attachment.media_type == MediaType.VIDEO
        assert attachment.duration_seconds == 120
        assert attachment.file_size_bytes == 10_000_000


class TestPostContent:
    """Tests for PostContent dataclass."""
    
    def test_create_simple_post(self):
        """Test creating a simple text post."""
        content = PostContent(text="Hello, world!")
        
        assert content.text == "Hello, world!"
        assert content.media == []
        assert content.hashtags == []
        assert content.mentions == []
        assert content.link_url is None
        assert content.scheduled_time is None
    
    def test_create_post_with_hashtags(self):
        """Test creating a post with hashtags."""
        content = PostContent(
            text="Check out this post!",
            hashtags=["AI", "Tech", "Innovation"],
        )
        
        assert len(content.hashtags) == 3
        assert "AI" in content.hashtags
    
    def test_get_full_text_without_hashtags(self):
        """Test get_full_text without hashtags."""
        content = PostContent(text="Simple text")
        
        assert content.get_full_text() == "Simple text"
    
    def test_get_full_text_with_hashtags(self):
        """Test get_full_text includes hashtags."""
        content = PostContent(
            text="Check this out!",
            hashtags=["AI", "Tech"],
        )
        
        full_text = content.get_full_text()
        assert "Check this out!" in full_text
        assert "#AI" in full_text
        assert "#Tech" in full_text
    
    def test_create_post_with_media(self):
        """Test creating a post with media attachments."""
        media = [
            MediaAttachment(url="https://example.com/img1.jpg", media_type=MediaType.IMAGE),
            MediaAttachment(url="https://example.com/img2.jpg", media_type=MediaType.IMAGE),
        ]
        content = PostContent(text="Look at these images!", media=media)
        
        assert len(content.media) == 2
        assert content.media[0].url == "https://example.com/img1.jpg"
    
    def test_create_scheduled_post(self):
        """Test creating a scheduled post."""
        scheduled = datetime(2024, 12, 25, 10, 0, 0)
        content = PostContent(
            text="Merry Christmas!",
            scheduled_time=scheduled,
        )
        
        assert content.scheduled_time == scheduled
    
    def test_create_reply_post(self):
        """Test creating a reply post."""
        content = PostContent(
            text="Great point!",
            reply_to_id="original_post_123",
        )
        
        assert content.reply_to_id == "original_post_123"


class TestPostResult:
    """Tests for PostResult dataclass."""
    
    def test_successful_result(self):
        """Test creating a successful post result."""
        result = PostResult(
            success=True,
            platform="twitter",
            platform_post_id="1234567890",
            platform_url="https://twitter.com/i/status/1234567890",
            published_at=datetime.utcnow(),
        )
        
        assert result.success is True
        assert result.platform == "twitter"
        assert result.platform_post_id == "1234567890"
        assert result.error_message is None
    
    def test_failed_result(self):
        """Test creating a failed post result."""
        result = PostResult(
            success=False,
            platform="linkedin",
            error_message="Rate limit exceeded",
            error_code="429",
        )
        
        assert result.success is False
        assert result.error_message == "Rate limit exceeded"
        assert result.error_code == "429"
        assert result.platform_post_id is None


class TestAnalyticsData:
    """Tests for AnalyticsData dataclass."""
    
    def test_default_values(self):
        """Test default analytics values are zero."""
        analytics = AnalyticsData()
        
        assert analytics.impressions == 0
        assert analytics.reach == 0
        assert analytics.engagements == 0
        assert analytics.likes == 0
        assert analytics.comments == 0
        assert analytics.shares == 0
        assert analytics.engagement_rate == 0.0
    
    def test_create_with_values(self):
        """Test creating analytics with values."""
        analytics = AnalyticsData(
            impressions=10000,
            reach=8000,
            engagements=500,
            likes=300,
            comments=100,
            shares=100,
        )
        
        assert analytics.impressions == 10000
        assert analytics.reach == 8000
        assert analytics.engagements == 500
    
    def test_analytics_with_period(self):
        """Test analytics with time period."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 1, 31)
        
        analytics = AnalyticsData(
            impressions=50000,
            period_start=start,
            period_end=end,
        )
        
        assert analytics.period_start == start
        assert analytics.period_end == end


class TestUserProfile:
    """Tests for UserProfile dataclass."""
    
    def test_create_profile(self):
        """Test creating a user profile."""
        profile = UserProfile(
            platform="twitter",
            platform_user_id="123456789",
            username="testuser",
            display_name="Test User",
            bio="Hello! I'm a test user.",
            avatar_url="https://example.com/avatar.jpg",
            follower_count=1000,
            following_count=500,
            post_count=250,
            is_verified=True,
            profile_url="https://twitter.com/testuser",
        )
        
        assert profile.platform == "twitter"
        assert profile.username == "testuser"
        assert profile.follower_count == 1000
        assert profile.is_verified is True
    
    def test_minimal_profile(self):
        """Test creating a minimal profile."""
        profile = UserProfile(
            platform="instagram",
            platform_user_id="abc123",
            username="minimal_user",
        )
        
        assert profile.platform == "instagram"
        assert profile.display_name is None
        assert profile.follower_count == 0


class TestComment:
    """Tests for Comment dataclass."""
    
    def test_create_comment(self, sample_user_profile):
        """Test creating a comment."""
        comment = Comment(
            comment_id="comment_123",
            platform="twitter",
            post_id="post_456",
            author=sample_user_profile,
            text="Great post!",
            created_at=datetime.utcnow(),
            like_count=10,
            reply_count=2,
        )
        
        assert comment.comment_id == "comment_123"
        assert comment.text == "Great post!"
        assert comment.like_count == 10
        assert comment.parent_comment_id is None
    
    def test_create_nested_reply(self, sample_user_profile):
        """Test creating a nested reply."""
        comment = Comment(
            comment_id="reply_789",
            platform="twitter",
            post_id="post_456",
            author=sample_user_profile,
            text="I agree!",
            created_at=datetime.utcnow(),
            parent_comment_id="comment_123",
        )
        
        assert comment.parent_comment_id == "comment_123"


class TestDirectMessage:
    """Tests for DirectMessage dataclass."""
    
    def test_create_message(self, sample_user_profile):
        """Test creating a direct message."""
        message = DirectMessage(
            message_id="dm_123",
            platform="twitter",
            sender=sample_user_profile,
            text="Hey there!",
            created_at=datetime.utcnow(),
            conversation_id="conv_456",
            is_read=False,
        )
        
        assert message.message_id == "dm_123"
        assert message.text == "Hey there!"
        assert message.is_read is False
        assert message.media == []

