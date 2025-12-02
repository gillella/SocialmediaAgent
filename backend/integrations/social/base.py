"""
Base Social Media Platform Interface

Defines the abstract interface that all social media platform integrations must implement.
Following the 12-Factor Agent principle: Tools are just functions.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
import structlog

logger = structlog.get_logger()


class MediaType(str, Enum):
    """Supported media types for social media posts."""
    IMAGE = "image"
    VIDEO = "video"
    GIF = "gif"
    CAROUSEL = "carousel"
    DOCUMENT = "document"  # LinkedIn documents/PDFs


class PostStatus(str, Enum):
    """Status of a social media post."""
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    DELETED = "deleted"


@dataclass
class MediaAttachment:
    """Media file to attach to a post."""
    url: str
    media_type: MediaType
    alt_text: Optional[str] = None
    thumbnail_url: Optional[str] = None
    duration_seconds: Optional[int] = None  # For videos
    file_size_bytes: Optional[int] = None


@dataclass
class PostContent:
    """
    Content for creating a social media post.
    Platform-agnostic representation that gets adapted for each platform.
    """
    text: str
    media: List[MediaAttachment] = field(default_factory=list)
    hashtags: List[str] = field(default_factory=list)
    mentions: List[str] = field(default_factory=list)
    link_url: Optional[str] = None
    link_preview: bool = True
    
    # Platform-specific options
    twitter_options: Optional[Dict[str, Any]] = None
    linkedin_options: Optional[Dict[str, Any]] = None
    meta_options: Optional[Dict[str, Any]] = None
    
    # Scheduling
    scheduled_time: Optional[datetime] = None
    
    # Reply/Thread
    reply_to_id: Optional[str] = None
    thread_id: Optional[str] = None
    
    def get_full_text(self) -> str:
        """Get the full post text including hashtags."""
        parts = [self.text]
        if self.hashtags:
            parts.append(" ".join(f"#{tag}" for tag in self.hashtags))
        return " ".join(parts)


@dataclass
class PostResult:
    """Result of a post operation."""
    success: bool
    platform: str
    platform_post_id: Optional[str] = None
    platform_url: Optional[str] = None
    error_message: Optional[str] = None
    error_code: Optional[str] = None
    published_at: Optional[datetime] = None
    raw_response: Optional[Dict[str, Any]] = None


@dataclass
class AnalyticsData:
    """Analytics data for a post or account."""
    impressions: int = 0
    reach: int = 0
    engagements: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    clicks: int = 0
    video_views: int = 0
    video_watch_time_seconds: int = 0
    profile_visits: int = 0
    follower_change: int = 0
    
    # Engagement rate as percentage
    engagement_rate: float = 0.0
    
    # Time period
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    
    # Raw data from platform
    raw_data: Optional[Dict[str, Any]] = None


@dataclass
class UserProfile:
    """Social media user profile information."""
    platform: str
    platform_user_id: str
    username: str
    display_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    follower_count: int = 0
    following_count: int = 0
    post_count: int = 0
    is_verified: bool = False
    profile_url: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


@dataclass
class Comment:
    """A comment on a social media post."""
    comment_id: str
    platform: str
    post_id: str
    author: UserProfile
    text: str
    created_at: datetime
    like_count: int = 0
    reply_count: int = 0
    parent_comment_id: Optional[str] = None  # For nested replies
    raw_data: Optional[Dict[str, Any]] = None


@dataclass 
class DirectMessage:
    """A direct message from social media."""
    message_id: str
    platform: str
    sender: UserProfile
    text: str
    created_at: datetime
    conversation_id: Optional[str] = None
    media: List[MediaAttachment] = field(default_factory=list)
    is_read: bool = False
    raw_data: Optional[Dict[str, Any]] = None


class SocialPlatform(ABC):
    """
    Abstract base class for social media platform integrations.
    
    Each platform implementation must provide these core operations:
    - Authentication/token management
    - Post creation, scheduling, and deletion
    - Analytics retrieval
    - Comment and message management
    """
    
    # Platform identifier
    platform_name: str = "unknown"
    
    # Character limits
    max_text_length: int = 280
    max_hashtags: int = 30
    max_media_items: int = 4
    
    # Supported features
    supports_scheduling: bool = True
    supports_threads: bool = False
    supports_stories: bool = False
    supports_reels: bool = False
    supports_polls: bool = False
    supports_documents: bool = False
    
    def __init__(self, credentials: Dict[str, str]):
        """
        Initialize the platform with API credentials.
        
        Args:
            credentials: Platform-specific API credentials
        """
        self.credentials = credentials
        self._authenticated = False
        self.logger = logger.bind(platform=self.platform_name)
    
    @abstractmethod
    async def authenticate(self) -> bool:
        """
        Authenticate with the platform API.
        
        Returns:
            True if authentication successful, False otherwise
        """
        pass
    
    @abstractmethod
    async def refresh_token(self) -> bool:
        """
        Refresh the access token if expired.
        
        Returns:
            True if refresh successful, False otherwise
        """
        pass
    
    @abstractmethod
    async def get_user_profile(self) -> UserProfile:
        """
        Get the authenticated user's profile.
        
        Returns:
            UserProfile for the authenticated account
        """
        pass
    
    # ===========================================
    # Post Operations
    # ===========================================
    
    @abstractmethod
    async def create_post(self, content: PostContent) -> PostResult:
        """
        Create and publish a post.
        
        Args:
            content: The post content to publish
            
        Returns:
            PostResult with success status and platform post ID
        """
        pass
    
    @abstractmethod
    async def schedule_post(self, content: PostContent, scheduled_time: datetime) -> PostResult:
        """
        Schedule a post for future publication.
        
        Args:
            content: The post content
            scheduled_time: When to publish the post
            
        Returns:
            PostResult with scheduled post ID
        """
        pass
    
    @abstractmethod
    async def delete_post(self, post_id: str) -> bool:
        """
        Delete a post.
        
        Args:
            post_id: Platform-specific post ID
            
        Returns:
            True if deletion successful
        """
        pass
    
    @abstractmethod
    async def get_post(self, post_id: str) -> Optional[Dict[str, Any]]:
        """
        Get details of a specific post.
        
        Args:
            post_id: Platform-specific post ID
            
        Returns:
            Post data or None if not found
        """
        pass
    
    # ===========================================
    # Analytics Operations
    # ===========================================
    
    @abstractmethod
    async def get_post_analytics(self, post_id: str) -> AnalyticsData:
        """
        Get analytics for a specific post.
        
        Args:
            post_id: Platform-specific post ID
            
        Returns:
            AnalyticsData for the post
        """
        pass
    
    @abstractmethod
    async def get_account_analytics(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> AnalyticsData:
        """
        Get account-level analytics for a time period.
        
        Args:
            start_date: Start of the analytics period
            end_date: End of the analytics period
            
        Returns:
            AnalyticsData for the account
        """
        pass
    
    # ===========================================
    # Engagement Operations
    # ===========================================
    
    @abstractmethod
    async def get_comments(
        self, 
        post_id: str, 
        limit: int = 50
    ) -> List[Comment]:
        """
        Get comments on a post.
        
        Args:
            post_id: Platform-specific post ID
            limit: Maximum number of comments to retrieve
            
        Returns:
            List of Comment objects
        """
        pass
    
    @abstractmethod
    async def reply_to_comment(
        self, 
        post_id: str, 
        comment_id: str, 
        text: str
    ) -> PostResult:
        """
        Reply to a comment.
        
        Args:
            post_id: Platform-specific post ID
            comment_id: Comment to reply to
            text: Reply text
            
        Returns:
            PostResult with reply status
        """
        pass
    
    @abstractmethod
    async def get_messages(self, limit: int = 50) -> List[DirectMessage]:
        """
        Get direct messages.
        
        Args:
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of DirectMessage objects
        """
        pass
    
    @abstractmethod
    async def send_message(
        self, 
        recipient_id: str, 
        text: str,
        media: Optional[List[MediaAttachment]] = None
    ) -> PostResult:
        """
        Send a direct message.
        
        Args:
            recipient_id: Platform-specific user ID
            text: Message text
            media: Optional media attachments
            
        Returns:
            PostResult with message status
        """
        pass
    
    # ===========================================
    # Media Operations
    # ===========================================
    
    async def upload_media(
        self, 
        file_path: str, 
        media_type: MediaType
    ) -> Optional[str]:
        """
        Upload media file to the platform.
        
        Args:
            file_path: Path to the media file
            media_type: Type of media being uploaded
            
        Returns:
            Platform media ID or None if upload failed
        """
        raise NotImplementedError("Media upload not implemented for this platform")
    
    # ===========================================
    # Utility Methods
    # ===========================================
    
    def validate_content(self, content: PostContent) -> List[str]:
        """
        Validate post content against platform limits.
        
        Args:
            content: The post content to validate
            
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        full_text = content.get_full_text()
        if len(full_text) > self.max_text_length:
            errors.append(
                f"Text exceeds {self.platform_name} limit: "
                f"{len(full_text)}/{self.max_text_length} characters"
            )
        
        if len(content.hashtags) > self.max_hashtags:
            errors.append(
                f"Too many hashtags for {self.platform_name}: "
                f"{len(content.hashtags)}/{self.max_hashtags}"
            )
        
        if len(content.media) > self.max_media_items:
            errors.append(
                f"Too many media items for {self.platform_name}: "
                f"{len(content.media)}/{self.max_media_items}"
            )
        
        return errors
    
    def adapt_content(self, content: PostContent) -> PostContent:
        """
        Adapt content to fit platform constraints.
        
        Override in subclasses for platform-specific adaptation.
        
        Args:
            content: Original post content
            
        Returns:
            Adapted PostContent
        """
        return content

