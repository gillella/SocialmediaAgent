"""
Meta Platform Integration (Facebook & Instagram)

Implements the SocialPlatform interface for Meta Graph API.
Supports both Facebook Pages and Instagram Business accounts.
"""

import os
from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
import httpx
import structlog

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


class MetaPlatform(SocialPlatform):
    """
    Meta (Facebook/Instagram) Graph API integration.
    
    Required credentials:
    - access_token: Page or User access token
    - page_id: Facebook Page ID (for Facebook posting)
    - instagram_account_id: Instagram Business Account ID
    
    Supports:
    - Facebook Pages
    - Instagram Business/Creator accounts
    """
    
    platform_name = "meta"
    
    # Limits vary by platform
    max_text_length = 63206  # Facebook
    max_hashtags = 30  # Instagram
    max_media_items = 10  # Carousel
    
    # Features
    supports_scheduling = True
    supports_threads = False
    supports_stories = True
    supports_reels = True
    supports_polls = False  # Stories only
    supports_documents = False
    
    # API
    GRAPH_API_VERSION = "v18.0"
    GRAPH_API_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"
    
    def __init__(
        self, 
        credentials: Dict[str, str],
        target_platform: Literal["facebook", "instagram"] = "instagram"
    ):
        super().__init__(credentials)
        
        self.access_token = credentials.get("access_token")
        self.page_id = credentials.get("page_id") or os.getenv("FACEBOOK_PAGE_ID")
        self.instagram_account_id = (
            credentials.get("instagram_account_id") or 
            os.getenv("INSTAGRAM_ACCOUNT_ID")
        )
        
        self.target_platform = target_platform
        self._http_client: Optional[httpx.AsyncClient] = None
        
        # Adjust limits based on target
        if target_platform == "instagram":
            self.platform_name = "instagram"
            self.max_text_length = 2200
        else:
            self.platform_name = "facebook"
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._http_client is None:
            self._http_client = httpx.AsyncClient(timeout=30.0)
        return self._http_client
    
    def _add_token(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Add access token to request params."""
        params["access_token"] = self.access_token
        return params
    
    async def authenticate(self) -> bool:
        """Verify Meta API access."""
        try:
            client = await self._get_client()
            
            # Debug token to verify it's valid
            response = await client.get(
                f"{self.GRAPH_API_BASE}/debug_token",
                params=self._add_token({"input_token": self.access_token}),
            )
            
            if response.status_code == 200:
                data = response.json().get("data", {})
                if data.get("is_valid"):
                    self._authenticated = True
                    self.logger.info(
                        "meta_authenticated",
                        platform=self.target_platform,
                        app_id=data.get("app_id"),
                    )
                    return True
            
            self.logger.error(
                "meta_auth_failed",
                status=response.status_code,
                response=response.text,
            )
            return False
            
        except Exception as e:
            self.logger.error("meta_auth_error", error=str(e))
            return False
    
    async def refresh_token(self) -> bool:
        """Refresh Meta access token."""
        try:
            client = await self._get_client()
            
            response = await client.get(
                f"{self.GRAPH_API_BASE}/oauth/access_token",
                params={
                    "grant_type": "fb_exchange_token",
                    "client_id": os.getenv("FACEBOOK_APP_ID"),
                    "client_secret": os.getenv("FACEBOOK_APP_SECRET"),
                    "fb_exchange_token": self.access_token,
                },
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error("meta_token_refresh_error", error=str(e))
            return False
    
    async def get_user_profile(self) -> UserProfile:
        """Get Facebook Page or Instagram account profile."""
        client = await self._get_client()
        
        if self.target_platform == "instagram":
            response = await client.get(
                f"{self.GRAPH_API_BASE}/{self.instagram_account_id}",
                params=self._add_token({
                    "fields": "username,name,biography,profile_picture_url,followers_count,follows_count,media_count"
                }),
            )
        else:
            response = await client.get(
                f"{self.GRAPH_API_BASE}/{self.page_id}",
                params=self._add_token({
                    "fields": "name,username,about,picture,followers_count,fan_count"
                }),
            )
        
        if response.status_code != 200:
            raise RuntimeError(f"Failed to get profile: {response.text}")
        
        data = response.json()
        
        if self.target_platform == "instagram":
            return UserProfile(
                platform="instagram",
                platform_user_id=self.instagram_account_id,
                username=data.get("username", ""),
                display_name=data.get("name"),
                bio=data.get("biography"),
                avatar_url=data.get("profile_picture_url"),
                follower_count=data.get("followers_count", 0),
                following_count=data.get("follows_count", 0),
                post_count=data.get("media_count", 0),
                profile_url=f"https://instagram.com/{data.get('username', '')}",
                raw_data=data,
            )
        else:
            return UserProfile(
                platform="facebook",
                platform_user_id=self.page_id,
                username=data.get("username", ""),
                display_name=data.get("name"),
                bio=data.get("about"),
                avatar_url=data.get("picture", {}).get("data", {}).get("url"),
                follower_count=data.get("followers_count", 0),
                profile_url=f"https://facebook.com/{self.page_id}",
                raw_data=data,
            )
    
    # ===========================================
    # Post Operations
    # ===========================================
    
    async def create_post(self, content: PostContent) -> PostResult:
        """Create and publish a post."""
        if self.target_platform == "instagram":
            return await self._create_instagram_post(content)
        else:
            return await self._create_facebook_post(content)
    
    async def _create_facebook_post(self, content: PostContent) -> PostResult:
        """Create a Facebook Page post."""
        try:
            client = await self._get_client()
            
            post_data = {
                "message": content.get_full_text(),
            }
            
            # Add link if present
            if content.link_url:
                post_data["link"] = content.link_url
            
            # Handle media
            if content.media:
                if len(content.media) == 1:
                    # Single photo/video
                    media = content.media[0]
                    if media.media_type == MediaType.IMAGE:
                        post_data["url"] = media.url
                        endpoint = f"{self.GRAPH_API_BASE}/{self.page_id}/photos"
                    elif media.media_type == MediaType.VIDEO:
                        post_data["file_url"] = media.url
                        endpoint = f"{self.GRAPH_API_BASE}/{self.page_id}/videos"
                    else:
                        endpoint = f"{self.GRAPH_API_BASE}/{self.page_id}/feed"
                else:
                    # Multiple photos - use batch
                    endpoint = f"{self.GRAPH_API_BASE}/{self.page_id}/feed"
            else:
                endpoint = f"{self.GRAPH_API_BASE}/{self.page_id}/feed"
            
            response = await client.post(
                endpoint,
                params=self._add_token(post_data),
            )
            
            if response.status_code == 200:
                data = response.json()
                post_id = data.get("id") or data.get("post_id")
                
                self.logger.info("facebook_post_created", post_id=post_id)
                
                return PostResult(
                    success=True,
                    platform="facebook",
                    platform_post_id=post_id,
                    platform_url=f"https://facebook.com/{post_id}",
                    published_at=datetime.utcnow(),
                    raw_response=data,
                )
            
            return PostResult(
                success=False,
                platform="facebook",
                error_message=response.text,
                error_code=str(response.status_code),
            )
            
        except Exception as e:
            self.logger.error("facebook_post_error", error=str(e))
            return PostResult(
                success=False,
                platform="facebook",
                error_message=str(e),
            )
    
    async def _create_instagram_post(self, content: PostContent) -> PostResult:
        """Create an Instagram post (requires media)."""
        try:
            client = await self._get_client()
            
            if not content.media:
                return PostResult(
                    success=False,
                    platform="instagram",
                    error_message="Instagram posts require at least one image or video",
                )
            
            # Step 1: Create media container
            media = content.media[0]
            
            if len(content.media) == 1:
                # Single image or video
                if media.media_type == MediaType.IMAGE:
                    container_data = {
                        "image_url": media.url,
                        "caption": content.get_full_text(),
                    }
                elif media.media_type == MediaType.VIDEO:
                    container_data = {
                        "video_url": media.url,
                        "caption": content.get_full_text(),
                        "media_type": "REELS" if content.meta_options and content.meta_options.get("is_reel") else "VIDEO",
                    }
                else:
                    return PostResult(
                        success=False,
                        platform="instagram",
                        error_message=f"Unsupported media type: {media.media_type}",
                    )
            else:
                # Carousel
                children_ids = []
                for m in content.media:
                    child_response = await client.post(
                        f"{self.GRAPH_API_BASE}/{self.instagram_account_id}/media",
                        params=self._add_token({
                            "image_url": m.url,
                            "is_carousel_item": True,
                        }),
                    )
                    if child_response.status_code == 200:
                        children_ids.append(child_response.json().get("id"))
                
                container_data = {
                    "media_type": "CAROUSEL",
                    "caption": content.get_full_text(),
                    "children": ",".join(children_ids),
                }
            
            # Create container
            container_response = await client.post(
                f"{self.GRAPH_API_BASE}/{self.instagram_account_id}/media",
                params=self._add_token(container_data),
            )
            
            if container_response.status_code != 200:
                return PostResult(
                    success=False,
                    platform="instagram",
                    error_message=f"Container creation failed: {container_response.text}",
                )
            
            container_id = container_response.json().get("id")
            
            # Step 2: Publish the container
            publish_response = await client.post(
                f"{self.GRAPH_API_BASE}/{self.instagram_account_id}/media_publish",
                params=self._add_token({"creation_id": container_id}),
            )
            
            if publish_response.status_code == 200:
                data = publish_response.json()
                post_id = data.get("id")
                
                self.logger.info("instagram_post_created", post_id=post_id)
                
                return PostResult(
                    success=True,
                    platform="instagram",
                    platform_post_id=post_id,
                    platform_url=f"https://instagram.com/p/{post_id}",
                    published_at=datetime.utcnow(),
                    raw_response=data,
                )
            
            return PostResult(
                success=False,
                platform="instagram",
                error_message=f"Publish failed: {publish_response.text}",
            )
            
        except Exception as e:
            self.logger.error("instagram_post_error", error=str(e))
            return PostResult(
                success=False,
                platform="instagram",
                error_message=str(e),
            )
    
    async def schedule_post(self, content: PostContent, scheduled_time: datetime) -> PostResult:
        """Schedule a post for future publication."""
        try:
            client = await self._get_client()
            
            # Facebook supports scheduled posts
            if self.target_platform == "facebook":
                response = await client.post(
                    f"{self.GRAPH_API_BASE}/{self.page_id}/feed",
                    params=self._add_token({
                        "message": content.get_full_text(),
                        "published": False,
                        "scheduled_publish_time": int(scheduled_time.timestamp()),
                    }),
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return PostResult(
                        success=True,
                        platform="facebook",
                        platform_post_id=data.get("id"),
                        raw_response={"scheduled_time": scheduled_time.isoformat()},
                    )
            
            # Instagram doesn't support native scheduling via API
            return PostResult(
                success=False,
                platform=self.target_platform,
                error_message="Use AISMM scheduler for scheduling",
            )
            
        except Exception as e:
            return PostResult(
                success=False,
                platform=self.target_platform,
                error_message=str(e),
            )
    
    async def delete_post(self, post_id: str) -> bool:
        """Delete a post."""
        try:
            client = await self._get_client()
            response = await client.delete(
                f"{self.GRAPH_API_BASE}/{post_id}",
                params=self._add_token({}),
            )
            return response.status_code == 200
        except Exception as e:
            self.logger.error("meta_delete_error", error=str(e))
            return False
    
    async def get_post(self, post_id: str) -> Optional[Dict[str, Any]]:
        """Get post details."""
        try:
            client = await self._get_client()
            response = await client.get(
                f"{self.GRAPH_API_BASE}/{post_id}",
                params=self._add_token({
                    "fields": "id,message,created_time,permalink_url,shares,comments.summary(true),likes.summary(true)"
                }),
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            self.logger.error("meta_get_post_error", error=str(e))
            return None
    
    # ===========================================
    # Analytics Operations
    # ===========================================
    
    async def get_post_analytics(self, post_id: str) -> AnalyticsData:
        """Get analytics for a post."""
        try:
            client = await self._get_client()
            
            if self.target_platform == "instagram":
                response = await client.get(
                    f"{self.GRAPH_API_BASE}/{post_id}/insights",
                    params=self._add_token({
                        "metric": "impressions,reach,engagement,likes,comments,shares,saved"
                    }),
                )
            else:
                response = await client.get(
                    f"{self.GRAPH_API_BASE}/{post_id}",
                    params=self._add_token({
                        "fields": "shares,comments.summary(true),likes.summary(true),reactions.summary(true)"
                    }),
                )
            
            if response.status_code != 200:
                return AnalyticsData()
            
            data = response.json()
            
            if self.target_platform == "instagram":
                metrics = {d["name"]: d["values"][0]["value"] for d in data.get("data", [])}
                return AnalyticsData(
                    impressions=metrics.get("impressions", 0),
                    reach=metrics.get("reach", 0),
                    engagements=metrics.get("engagement", 0),
                    likes=metrics.get("likes", 0),
                    comments=metrics.get("comments", 0),
                    shares=metrics.get("shares", 0),
                    saves=metrics.get("saved", 0),
                    raw_data=data,
                )
            else:
                return AnalyticsData(
                    likes=data.get("likes", {}).get("summary", {}).get("total_count", 0),
                    comments=data.get("comments", {}).get("summary", {}).get("total_count", 0),
                    shares=data.get("shares", {}).get("count", 0),
                    raw_data=data,
                )
                
        except Exception as e:
            self.logger.error("meta_analytics_error", error=str(e))
            return AnalyticsData()
    
    async def get_account_analytics(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> AnalyticsData:
        """Get account-level analytics."""
        try:
            client = await self._get_client()
            
            if self.target_platform == "instagram":
                response = await client.get(
                    f"{self.GRAPH_API_BASE}/{self.instagram_account_id}/insights",
                    params=self._add_token({
                        "metric": "impressions,reach,follower_count,profile_views",
                        "period": "day",
                        "since": int(start_date.timestamp()),
                        "until": int(end_date.timestamp()),
                    }),
                )
            else:
                response = await client.get(
                    f"{self.GRAPH_API_BASE}/{self.page_id}/insights",
                    params=self._add_token({
                        "metric": "page_impressions,page_engaged_users,page_fans",
                        "period": "day",
                        "since": int(start_date.timestamp()),
                        "until": int(end_date.timestamp()),
                    }),
                )
            
            if response.status_code == 200:
                data = response.json()
                return AnalyticsData(
                    period_start=start_date,
                    period_end=end_date,
                    raw_data=data,
                )
            
            return AnalyticsData(period_start=start_date, period_end=end_date)
            
        except Exception as e:
            self.logger.error("meta_account_analytics_error", error=str(e))
            return AnalyticsData(period_start=start_date, period_end=end_date)
    
    # ===========================================
    # Engagement Operations
    # ===========================================
    
    async def get_comments(self, post_id: str, limit: int = 50) -> List[Comment]:
        """Get comments on a post."""
        try:
            client = await self._get_client()
            response = await client.get(
                f"{self.GRAPH_API_BASE}/{post_id}/comments",
                params=self._add_token({
                    "fields": "id,from,message,created_time,like_count,comment_count",
                    "limit": limit,
                }),
            )
            
            if response.status_code != 200:
                return []
            
            data = response.json()
            comments = []
            
            for item in data.get("data", []):
                from_user = item.get("from", {})
                comments.append(Comment(
                    comment_id=item.get("id"),
                    platform=self.target_platform,
                    post_id=post_id,
                    author=UserProfile(
                        platform=self.target_platform,
                        platform_user_id=from_user.get("id", ""),
                        username=from_user.get("name", ""),
                    ),
                    text=item.get("message", ""),
                    created_at=datetime.fromisoformat(
                        item.get("created_time", "").replace("+0000", "+00:00")
                    ) if item.get("created_time") else datetime.utcnow(),
                    like_count=item.get("like_count", 0),
                    reply_count=item.get("comment_count", 0),
                ))
            
            return comments
            
        except Exception as e:
            self.logger.error("meta_comments_error", error=str(e))
            return []
    
    async def reply_to_comment(
        self, 
        post_id: str, 
        comment_id: str, 
        text: str
    ) -> PostResult:
        """Reply to a comment."""
        try:
            client = await self._get_client()
            response = await client.post(
                f"{self.GRAPH_API_BASE}/{comment_id}/replies",
                params=self._add_token({"message": text}),
            )
            
            if response.status_code == 200:
                return PostResult(
                    success=True,
                    platform=self.target_platform,
                    platform_post_id=response.json().get("id"),
                )
            
            return PostResult(
                success=False,
                platform=self.target_platform,
                error_message=response.text,
            )
            
        except Exception as e:
            return PostResult(
                success=False,
                platform=self.target_platform,
                error_message=str(e),
            )
    
    async def get_messages(self, limit: int = 50) -> List[DirectMessage]:
        """Get direct messages (requires Messenger permissions)."""
        return []
    
    async def send_message(
        self, 
        recipient_id: str, 
        text: str,
        media: Optional[List[MediaAttachment]] = None
    ) -> PostResult:
        """Send a message (requires Messenger permissions)."""
        return PostResult(
            success=False,
            platform=self.target_platform,
            error_message="Messaging requires Messenger API permissions",
        )
    
    # ===========================================
    # Stories & Reels (Instagram)
    # ===========================================
    
    async def create_story(self, media: MediaAttachment) -> PostResult:
        """Create an Instagram Story."""
        if self.target_platform != "instagram":
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message="Stories only supported on Instagram",
            )
        
        try:
            client = await self._get_client()
            
            # Create story container
            response = await client.post(
                f"{self.GRAPH_API_BASE}/{self.instagram_account_id}/media",
                params=self._add_token({
                    "image_url" if media.media_type == MediaType.IMAGE else "video_url": media.url,
                    "media_type": "STORIES",
                }),
            )
            
            if response.status_code != 200:
                return PostResult(
                    success=False,
                    platform="instagram",
                    error_message=f"Story creation failed: {response.text}",
                )
            
            container_id = response.json().get("id")
            
            # Publish story
            publish_response = await client.post(
                f"{self.GRAPH_API_BASE}/{self.instagram_account_id}/media_publish",
                params=self._add_token({"creation_id": container_id}),
            )
            
            if publish_response.status_code == 200:
                return PostResult(
                    success=True,
                    platform="instagram",
                    platform_post_id=publish_response.json().get("id"),
                )
            
            return PostResult(
                success=False,
                platform="instagram",
                error_message=f"Story publish failed: {publish_response.text}",
            )
            
        except Exception as e:
            return PostResult(
                success=False,
                platform="instagram",
                error_message=str(e),
            )

