"""
Twitter/X Platform Integration

Implements the SocialPlatform interface for Twitter/X API v2.
Uses tweepy for API interactions.
"""

import os
from datetime import datetime
from typing import Optional, List, Dict, Any
import asyncio
import structlog

import tweepy
from tweepy.asynchronous import AsyncClient

from ..base import (
    SocialPlatform,
    PostContent,
    PostResult,
    AnalyticsData,
    UserProfile,
    Comment,
    DirectMessage,
    MediaAttachment,
    MediaType,
)

logger = structlog.get_logger()


class TwitterPlatform(SocialPlatform):
    """
    Twitter/X API v2 integration using tweepy.
    
    Required credentials:
    - api_key: Twitter API Key (Consumer Key)
    - api_secret: Twitter API Secret (Consumer Secret)
    - access_token: OAuth 1.0a Access Token
    - access_secret: OAuth 1.0a Access Token Secret
    - bearer_token: Bearer Token for app-only auth
    """
    
    platform_name = "twitter"
    
    # Twitter/X limits
    max_text_length = 280  # Standard tweets
    max_hashtags = 30
    max_media_items = 4
    
    # Features
    supports_scheduling = False  # Twitter API doesn't support native scheduling
    supports_threads = True
    supports_stories = False  # Twitter Fleets were discontinued
    supports_reels = False
    supports_polls = True
    supports_documents = False
    
    def __init__(self, credentials: Dict[str, str]):
        super().__init__(credentials)
        
        self.api_key = credentials.get("api_key") or os.getenv("TWITTER_API_KEY")
        self.api_secret = credentials.get("api_secret") or os.getenv("TWITTER_API_SECRET")
        self.access_token = credentials.get("access_token") or os.getenv("TWITTER_ACCESS_TOKEN")
        self.access_secret = credentials.get("access_secret") or os.getenv("TWITTER_ACCESS_SECRET")
        self.bearer_token = credentials.get("bearer_token") or os.getenv("TWITTER_BEARER_TOKEN")
        
        self._client: Optional[AsyncClient] = None
        self._auth_client: Optional[tweepy.Client] = None
        self._api_v1: Optional[tweepy.API] = None
    
    async def authenticate(self) -> bool:
        """Authenticate with Twitter API v2."""
        try:
            # Create async client for most operations
            self._client = AsyncClient(
                consumer_key=self.api_key,
                consumer_secret=self.api_secret,
                access_token=self.access_token,
                access_token_secret=self.access_secret,
                bearer_token=self.bearer_token,
                wait_on_rate_limit=True,
            )
            
            # Create sync client for operations not supported in async
            self._auth_client = tweepy.Client(
                consumer_key=self.api_key,
                consumer_secret=self.api_secret,
                access_token=self.access_token,
                access_token_secret=self.access_secret,
                bearer_token=self.bearer_token,
                wait_on_rate_limit=True,
            )
            
            # Create v1.1 API for media uploads (not supported in v2)
            auth = tweepy.OAuth1UserHandler(
                self.api_key,
                self.api_secret,
                self.access_token,
                self.access_secret,
            )
            self._api_v1 = tweepy.API(auth)
            
            # Verify credentials
            me = await self._client.get_me()
            if me.data:
                self._authenticated = True
                self.logger.info(
                    "twitter_authenticated",
                    username=me.data.username,
                    user_id=me.data.id,
                )
                return True
            
            return False
            
        except Exception as e:
            self.logger.error("twitter_auth_failed", error=str(e))
            return False
    
    async def refresh_token(self) -> bool:
        """Twitter OAuth 1.0a tokens don't expire, so this is a no-op."""
        return self._authenticated
    
    async def get_user_profile(self) -> UserProfile:
        """Get the authenticated user's Twitter profile."""
        if not self._client:
            raise RuntimeError("Not authenticated")
        
        response = await self._client.get_me(
            user_fields=["description", "profile_image_url", "public_metrics", "verified"]
        )
        
        user = response.data
        metrics = user.public_metrics or {}
        
        return UserProfile(
            platform=self.platform_name,
            platform_user_id=str(user.id),
            username=user.username,
            display_name=user.name,
            bio=user.description,
            avatar_url=user.profile_image_url,
            follower_count=metrics.get("followers_count", 0),
            following_count=metrics.get("following_count", 0),
            post_count=metrics.get("tweet_count", 0),
            is_verified=getattr(user, "verified", False),
            profile_url=f"https://twitter.com/{user.username}",
            raw_data=user.data if hasattr(user, 'data') else None,
        )
    
    # ===========================================
    # Post Operations
    # ===========================================
    
    async def create_post(self, content: PostContent) -> PostResult:
        """Create and publish a tweet."""
        if not self._client:
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message="Not authenticated",
            )
        
        # Validate content
        errors = self.validate_content(content)
        if errors:
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message="; ".join(errors),
            )
        
        try:
            # Prepare tweet text
            text = content.get_full_text()
            
            # Handle media uploads
            media_ids = []
            if content.media:
                for media in content.media:
                    media_id = await self._upload_media(media)
                    if media_id:
                        media_ids.append(media_id)
            
            # Create tweet
            kwargs: Dict[str, Any] = {"text": text}
            
            if media_ids:
                kwargs["media_ids"] = media_ids
            
            if content.reply_to_id:
                kwargs["in_reply_to_tweet_id"] = content.reply_to_id
            
            # Use sync client for posting (async client has issues with some endpoints)
            response = self._auth_client.create_tweet(**kwargs)
            
            tweet_id = response.data["id"]
            
            self.logger.info(
                "twitter_post_created",
                tweet_id=tweet_id,
                text_length=len(text),
                media_count=len(media_ids),
            )
            
            return PostResult(
                success=True,
                platform=self.platform_name,
                platform_post_id=tweet_id,
                platform_url=f"https://twitter.com/i/status/{tweet_id}",
                published_at=datetime.utcnow(),
                raw_response=response.data,
            )
            
        except tweepy.TweepyException as e:
            self.logger.error("twitter_post_failed", error=str(e))
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message=str(e),
                error_code=getattr(e, "api_code", None),
            )
    
    async def schedule_post(self, content: PostContent, scheduled_time: datetime) -> PostResult:
        """
        Twitter API doesn't support native scheduling.
        This returns an error - use external scheduling via our backend.
        """
        return PostResult(
            success=False,
            platform=self.platform_name,
            error_message="Twitter API does not support native scheduling. Use AISMM scheduler.",
        )
    
    async def delete_post(self, post_id: str) -> bool:
        """Delete a tweet."""
        if not self._auth_client:
            return False
        
        try:
            self._auth_client.delete_tweet(post_id)
            self.logger.info("twitter_post_deleted", tweet_id=post_id)
            return True
        except tweepy.TweepyException as e:
            self.logger.error("twitter_delete_failed", tweet_id=post_id, error=str(e))
            return False
    
    async def get_post(self, post_id: str) -> Optional[Dict[str, Any]]:
        """Get details of a specific tweet."""
        if not self._client:
            return None
        
        try:
            response = await self._client.get_tweet(
                post_id,
                tweet_fields=["created_at", "public_metrics", "entities"],
                expansions=["author_id"],
            )
            
            if response.data:
                return {
                    "id": response.data.id,
                    "text": response.data.text,
                    "created_at": response.data.created_at,
                    "metrics": response.data.public_metrics,
                }
            return None
            
        except tweepy.TweepyException as e:
            self.logger.error("twitter_get_post_failed", post_id=post_id, error=str(e))
            return None
    
    # ===========================================
    # Analytics Operations
    # ===========================================
    
    async def get_post_analytics(self, post_id: str) -> AnalyticsData:
        """Get analytics for a specific tweet."""
        if not self._client:
            return AnalyticsData()
        
        try:
            response = await self._client.get_tweet(
                post_id,
                tweet_fields=["public_metrics", "non_public_metrics", "organic_metrics"],
            )
            
            if not response.data:
                return AnalyticsData()
            
            metrics = response.data.public_metrics or {}
            
            return AnalyticsData(
                impressions=metrics.get("impression_count", 0),
                engagements=(
                    metrics.get("like_count", 0) +
                    metrics.get("retweet_count", 0) +
                    metrics.get("reply_count", 0) +
                    metrics.get("quote_count", 0)
                ),
                likes=metrics.get("like_count", 0),
                comments=metrics.get("reply_count", 0),
                shares=metrics.get("retweet_count", 0) + metrics.get("quote_count", 0),
                raw_data=metrics,
            )
            
        except tweepy.TweepyException as e:
            self.logger.error("twitter_analytics_failed", post_id=post_id, error=str(e))
            return AnalyticsData()
    
    async def get_account_analytics(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> AnalyticsData:
        """Get account-level analytics (requires Twitter Analytics API access)."""
        # Note: Full analytics requires Twitter Ads API or premium access
        # This provides basic metrics from recent tweets
        
        if not self._client:
            return AnalyticsData()
        
        try:
            me = await self._client.get_me()
            user_id = me.data.id
            
            # Get recent tweets
            response = await self._client.get_users_tweets(
                user_id,
                start_time=start_date,
                end_time=end_date,
                tweet_fields=["public_metrics"],
                max_results=100,
            )
            
            if not response.data:
                return AnalyticsData(period_start=start_date, period_end=end_date)
            
            total_impressions = 0
            total_likes = 0
            total_replies = 0
            total_retweets = 0
            
            for tweet in response.data:
                metrics = tweet.public_metrics or {}
                total_impressions += metrics.get("impression_count", 0)
                total_likes += metrics.get("like_count", 0)
                total_replies += metrics.get("reply_count", 0)
                total_retweets += metrics.get("retweet_count", 0)
            
            return AnalyticsData(
                impressions=total_impressions,
                likes=total_likes,
                comments=total_replies,
                shares=total_retweets,
                engagements=total_likes + total_replies + total_retweets,
                period_start=start_date,
                period_end=end_date,
            )
            
        except tweepy.TweepyException as e:
            self.logger.error("twitter_account_analytics_failed", error=str(e))
            return AnalyticsData(period_start=start_date, period_end=end_date)
    
    # ===========================================
    # Engagement Operations
    # ===========================================
    
    async def get_comments(self, post_id: str, limit: int = 50) -> List[Comment]:
        """Get replies to a tweet."""
        if not self._client:
            return []
        
        try:
            # Search for replies to this tweet
            query = f"conversation_id:{post_id}"
            response = await self._client.search_recent_tweets(
                query=query,
                tweet_fields=["created_at", "public_metrics", "author_id"],
                expansions=["author_id"],
                user_fields=["username", "name", "profile_image_url"],
                max_results=min(limit, 100),
            )
            
            if not response.data:
                return []
            
            # Build user lookup
            users = {u.id: u for u in (response.includes.get("users", []) or [])}
            
            comments = []
            for tweet in response.data:
                author = users.get(tweet.author_id)
                if author:
                    comments.append(Comment(
                        comment_id=str(tweet.id),
                        platform=self.platform_name,
                        post_id=post_id,
                        author=UserProfile(
                            platform=self.platform_name,
                            platform_user_id=str(author.id),
                            username=author.username,
                            display_name=author.name,
                            avatar_url=getattr(author, "profile_image_url", None),
                        ),
                        text=tweet.text,
                        created_at=tweet.created_at,
                        like_count=tweet.public_metrics.get("like_count", 0) if tweet.public_metrics else 0,
                        reply_count=tweet.public_metrics.get("reply_count", 0) if tweet.public_metrics else 0,
                    ))
            
            return comments
            
        except tweepy.TweepyException as e:
            self.logger.error("twitter_get_comments_failed", post_id=post_id, error=str(e))
            return []
    
    async def reply_to_comment(
        self, 
        post_id: str, 
        comment_id: str, 
        text: str
    ) -> PostResult:
        """Reply to a tweet (comment)."""
        content = PostContent(text=text, reply_to_id=comment_id)
        return await self.create_post(content)
    
    async def get_messages(self, limit: int = 50) -> List[DirectMessage]:
        """Get direct messages (requires DM API access)."""
        # Note: DM API requires elevated access
        self.logger.warning("twitter_dm_requires_elevated_access")
        return []
    
    async def send_message(
        self, 
        recipient_id: str, 
        text: str,
        media: Optional[List[MediaAttachment]] = None
    ) -> PostResult:
        """Send a direct message (requires DM API access)."""
        return PostResult(
            success=False,
            platform=self.platform_name,
            error_message="DM API requires elevated access",
        )
    
    # ===========================================
    # Media Operations
    # ===========================================
    
    async def _upload_media(self, media: MediaAttachment) -> Optional[str]:
        """Upload media to Twitter using v1.1 API."""
        if not self._api_v1:
            return None
        
        try:
            # Download media from URL if needed
            # For now, assume media.url is a local file path or accessible URL
            
            if media.media_type == MediaType.VIDEO:
                # Video upload requires chunked upload
                uploaded = self._api_v1.media_upload(
                    media.url,
                    media_category="tweet_video",
                )
            elif media.media_type == MediaType.GIF:
                uploaded = self._api_v1.media_upload(
                    media.url,
                    media_category="tweet_gif",
                )
            else:
                uploaded = self._api_v1.media_upload(media.url)
            
            return str(uploaded.media_id)
            
        except Exception as e:
            self.logger.error("twitter_media_upload_failed", error=str(e))
            return None
    
    # ===========================================
    # Thread Operations
    # ===========================================
    
    async def create_thread(self, posts: List[PostContent]) -> List[PostResult]:
        """Create a Twitter thread (multiple linked tweets)."""
        results = []
        previous_tweet_id = None
        
        for i, content in enumerate(posts):
            if previous_tweet_id:
                content.reply_to_id = previous_tweet_id
            
            result = await self.create_post(content)
            results.append(result)
            
            if result.success and result.platform_post_id:
                previous_tweet_id = result.platform_post_id
            else:
                # Stop thread if a tweet fails
                break
        
        return results

