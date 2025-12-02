"""
LinkedIn Platform Integration

Implements the SocialPlatform interface for LinkedIn API.
Uses the official LinkedIn Marketing API.
"""

import os
from datetime import datetime
from typing import Optional, List, Dict, Any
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


class LinkedInPlatform(SocialPlatform):
    """
    LinkedIn API integration.
    
    Required credentials:
    - access_token: OAuth 2.0 access token
    - client_id: LinkedIn App Client ID
    - client_secret: LinkedIn App Client Secret
    
    Requires scopes:
    - w_member_social (posting)
    - r_liteprofile (profile info)
    - r_organization_social (company pages)
    - w_organization_social (company posting)
    - rw_organization_admin (analytics)
    """
    
    platform_name = "linkedin"
    
    # LinkedIn limits
    max_text_length = 3000  # LinkedIn post limit
    max_hashtags = 30
    max_media_items = 9  # Carousel limit
    
    # Features
    supports_scheduling = True  # Via LinkedIn's scheduled posts
    supports_threads = False
    supports_stories = False  # LinkedIn Stories discontinued
    supports_reels = False
    supports_polls = True
    supports_documents = True  # PDF uploads
    
    # API endpoints
    API_BASE = "https://api.linkedin.com/v2"
    POSTS_API = "https://api.linkedin.com/rest/posts"
    
    def __init__(self, credentials: Dict[str, str]):
        super().__init__(credentials)
        
        self.access_token = credentials.get("access_token")
        self.client_id = credentials.get("client_id") or os.getenv("LINKEDIN_CLIENT_ID")
        self.client_secret = credentials.get("client_secret") or os.getenv("LINKEDIN_CLIENT_SECRET")
        
        self._user_id: Optional[str] = None
        self._http_client: Optional[httpx.AsyncClient] = None
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for LinkedIn API requests."""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
            "LinkedIn-Version": "202401",
        }
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._http_client is None:
            self._http_client = httpx.AsyncClient(
                headers=self._get_headers(),
                timeout=30.0,
            )
        return self._http_client
    
    async def authenticate(self) -> bool:
        """Authenticate and verify LinkedIn API access."""
        try:
            client = await self._get_client()
            
            # Get user profile to verify token
            response = await client.get(f"{self.API_BASE}/userinfo")
            
            if response.status_code == 200:
                data = response.json()
                self._user_id = data.get("sub")
                self._authenticated = True
                self.logger.info(
                    "linkedin_authenticated",
                    user_id=self._user_id,
                    name=data.get("name"),
                )
                return True
            
            self.logger.error(
                "linkedin_auth_failed",
                status=response.status_code,
                response=response.text,
            )
            return False
            
        except Exception as e:
            self.logger.error("linkedin_auth_error", error=str(e))
            return False
    
    async def refresh_token(self) -> bool:
        """Refresh LinkedIn OAuth token."""
        # LinkedIn tokens need to be refreshed via OAuth flow
        # This typically requires user interaction
        self.logger.warning("linkedin_token_refresh_requires_oauth_flow")
        return self._authenticated
    
    async def get_user_profile(self) -> UserProfile:
        """Get the authenticated user's LinkedIn profile."""
        client = await self._get_client()
        
        # Get basic profile
        response = await client.get(f"{self.API_BASE}/userinfo")
        
        if response.status_code != 200:
            raise RuntimeError(f"Failed to get profile: {response.text}")
        
        data = response.json()
        
        return UserProfile(
            platform=self.platform_name,
            platform_user_id=data.get("sub", ""),
            username=data.get("email", "").split("@")[0],
            display_name=data.get("name"),
            avatar_url=data.get("picture"),
            profile_url=f"https://www.linkedin.com/in/{data.get('sub', '')}",
            raw_data=data,
        )
    
    # ===========================================
    # Post Operations
    # ===========================================
    
    async def create_post(self, content: PostContent) -> PostResult:
        """Create and publish a LinkedIn post."""
        if not self._authenticated or not self._user_id:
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
            client = await self._get_client()
            
            # Build the post payload
            post_data = {
                "author": f"urn:li:person:{self._user_id}",
                "lifecycleState": "PUBLISHED",
                "visibility": "PUBLIC",
                "commentary": content.get_full_text(),
                "distribution": {
                    "feedDistribution": "MAIN_FEED",
                    "targetEntities": [],
                    "thirdPartyDistributionChannels": []
                },
            }
            
            # Handle media
            if content.media:
                media_content = await self._prepare_media(content.media)
                if media_content:
                    post_data["content"] = media_content
            
            # Handle link preview
            if content.link_url and content.link_preview:
                post_data["content"] = {
                    "article": {
                        "source": content.link_url,
                        "title": "",
                        "description": "",
                    }
                }
            
            # Create post
            response = await client.post(
                self.POSTS_API,
                json=post_data,
            )
            
            if response.status_code in [200, 201]:
                # Extract post ID from response or header
                post_id = response.headers.get("x-restli-id", "")
                if not post_id and response.content:
                    resp_data = response.json()
                    post_id = resp_data.get("id", "")
                
                self.logger.info(
                    "linkedin_post_created",
                    post_id=post_id,
                )
                
                return PostResult(
                    success=True,
                    platform=self.platform_name,
                    platform_post_id=post_id,
                    platform_url=f"https://www.linkedin.com/feed/update/{post_id}",
                    published_at=datetime.utcnow(),
                )
            
            self.logger.error(
                "linkedin_post_failed",
                status=response.status_code,
                response=response.text,
            )
            
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message=f"API error: {response.status_code}",
                error_code=str(response.status_code),
            )
            
        except Exception as e:
            self.logger.error("linkedin_post_error", error=str(e))
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message=str(e),
            )
    
    async def schedule_post(self, content: PostContent, scheduled_time: datetime) -> PostResult:
        """Schedule a LinkedIn post for future publication."""
        if not self._authenticated or not self._user_id:
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message="Not authenticated",
            )
        
        try:
            client = await self._get_client()
            
            # Build scheduled post payload
            post_data = {
                "author": f"urn:li:person:{self._user_id}",
                "lifecycleState": "DRAFT",  # Will be published at scheduled time
                "scheduledPublishTime": int(scheduled_time.timestamp() * 1000),
                "visibility": "PUBLIC",
                "commentary": content.get_full_text(),
                "distribution": {
                    "feedDistribution": "MAIN_FEED",
                },
            }
            
            response = await client.post(
                self.POSTS_API,
                json=post_data,
            )
            
            if response.status_code in [200, 201]:
                post_id = response.headers.get("x-restli-id", "")
                
                return PostResult(
                    success=True,
                    platform=self.platform_name,
                    platform_post_id=post_id,
                    raw_response={"scheduled_time": scheduled_time.isoformat()},
                )
            
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message=f"Scheduling failed: {response.status_code}",
            )
            
        except Exception as e:
            self.logger.error("linkedin_schedule_error", error=str(e))
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message=str(e),
            )
    
    async def delete_post(self, post_id: str) -> bool:
        """Delete a LinkedIn post."""
        try:
            client = await self._get_client()
            response = await client.delete(f"{self.POSTS_API}/{post_id}")
            
            if response.status_code in [200, 204]:
                self.logger.info("linkedin_post_deleted", post_id=post_id)
                return True
            
            self.logger.error(
                "linkedin_delete_failed",
                post_id=post_id,
                status=response.status_code,
            )
            return False
            
        except Exception as e:
            self.logger.error("linkedin_delete_error", post_id=post_id, error=str(e))
            return False
    
    async def get_post(self, post_id: str) -> Optional[Dict[str, Any]]:
        """Get details of a specific LinkedIn post."""
        try:
            client = await self._get_client()
            response = await client.get(f"{self.POSTS_API}/{post_id}")
            
            if response.status_code == 200:
                return response.json()
            
            return None
            
        except Exception as e:
            self.logger.error("linkedin_get_post_error", post_id=post_id, error=str(e))
            return None
    
    # ===========================================
    # Analytics Operations
    # ===========================================
    
    async def get_post_analytics(self, post_id: str) -> AnalyticsData:
        """Get analytics for a specific LinkedIn post."""
        try:
            client = await self._get_client()
            
            # Get post statistics
            response = await client.get(
                f"{self.API_BASE}/socialActions/{post_id}",
            )
            
            if response.status_code != 200:
                return AnalyticsData()
            
            data = response.json()
            
            return AnalyticsData(
                likes=data.get("likesSummary", {}).get("totalLikes", 0),
                comments=data.get("commentsSummary", {}).get("totalComments", 0),
                shares=data.get("sharesSummary", {}).get("totalShares", 0),
                engagements=(
                    data.get("likesSummary", {}).get("totalLikes", 0) +
                    data.get("commentsSummary", {}).get("totalComments", 0) +
                    data.get("sharesSummary", {}).get("totalShares", 0)
                ),
                raw_data=data,
            )
            
        except Exception as e:
            self.logger.error("linkedin_analytics_error", post_id=post_id, error=str(e))
            return AnalyticsData()
    
    async def get_account_analytics(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> AnalyticsData:
        """Get account-level LinkedIn analytics."""
        # LinkedIn organization analytics require different API endpoints
        # This is a simplified implementation
        return AnalyticsData(
            period_start=start_date,
            period_end=end_date,
        )
    
    # ===========================================
    # Engagement Operations
    # ===========================================
    
    async def get_comments(self, post_id: str, limit: int = 50) -> List[Comment]:
        """Get comments on a LinkedIn post."""
        try:
            client = await self._get_client()
            
            response = await client.get(
                f"{self.API_BASE}/socialActions/{post_id}/comments",
                params={"count": limit},
            )
            
            if response.status_code != 200:
                return []
            
            data = response.json()
            comments = []
            
            for element in data.get("elements", []):
                comments.append(Comment(
                    comment_id=element.get("$URN", ""),
                    platform=self.platform_name,
                    post_id=post_id,
                    author=UserProfile(
                        platform=self.platform_name,
                        platform_user_id=element.get("actor", ""),
                        username="",
                    ),
                    text=element.get("message", {}).get("text", ""),
                    created_at=datetime.fromtimestamp(
                        element.get("created", {}).get("time", 0) / 1000
                    ),
                    like_count=element.get("likesSummary", {}).get("totalLikes", 0),
                ))
            
            return comments
            
        except Exception as e:
            self.logger.error("linkedin_comments_error", post_id=post_id, error=str(e))
            return []
    
    async def reply_to_comment(
        self, 
        post_id: str, 
        comment_id: str, 
        text: str
    ) -> PostResult:
        """Reply to a LinkedIn comment."""
        try:
            client = await self._get_client()
            
            response = await client.post(
                f"{self.API_BASE}/socialActions/{post_id}/comments",
                json={
                    "actor": f"urn:li:person:{self._user_id}",
                    "message": {"text": text},
                    "parentComment": comment_id,
                },
            )
            
            if response.status_code in [200, 201]:
                return PostResult(
                    success=True,
                    platform=self.platform_name,
                )
            
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message=f"Reply failed: {response.status_code}",
            )
            
        except Exception as e:
            return PostResult(
                success=False,
                platform=self.platform_name,
                error_message=str(e),
            )
    
    async def get_messages(self, limit: int = 50) -> List[DirectMessage]:
        """LinkedIn messaging API requires specific permissions."""
        return []
    
    async def send_message(
        self, 
        recipient_id: str, 
        text: str,
        media: Optional[List[MediaAttachment]] = None
    ) -> PostResult:
        """LinkedIn messaging requires specific permissions."""
        return PostResult(
            success=False,
            platform=self.platform_name,
            error_message="LinkedIn messaging requires elevated permissions",
        )
    
    # ===========================================
    # Media Operations
    # ===========================================
    
    async def _prepare_media(
        self, 
        media_list: List[MediaAttachment]
    ) -> Optional[Dict[str, Any]]:
        """Prepare media for LinkedIn post."""
        if not media_list:
            return None
        
        # For single image
        if len(media_list) == 1 and media_list[0].media_type == MediaType.IMAGE:
            media = media_list[0]
            return {
                "media": {
                    "title": media.alt_text or "",
                    "id": await self._upload_image(media.url),
                }
            }
        
        # For carousel (multiple images)
        if all(m.media_type == MediaType.IMAGE for m in media_list):
            images = []
            for media in media_list:
                image_id = await self._upload_image(media.url)
                if image_id:
                    images.append({
                        "id": image_id,
                        "altText": media.alt_text or "",
                    })
            
            if images:
                return {
                    "multiImage": {
                        "images": images,
                    }
                }
        
        # For documents
        if media_list[0].media_type == MediaType.DOCUMENT:
            doc_id = await self._upload_document(media_list[0].url)
            if doc_id:
                return {
                    "document": {
                        "id": doc_id,
                    }
                }
        
        return None
    
    async def _upload_image(self, image_url: str) -> Optional[str]:
        """Upload image to LinkedIn."""
        # LinkedIn image upload requires:
        # 1. Register upload
        # 2. Upload binary
        # 3. Get asset URN
        
        # Simplified - would need full implementation
        self.logger.warning("linkedin_image_upload_not_fully_implemented")
        return None
    
    async def _upload_document(self, doc_url: str) -> Optional[str]:
        """Upload document (PDF) to LinkedIn."""
        self.logger.warning("linkedin_document_upload_not_fully_implemented")
        return None
    
    # ===========================================
    # Content Adaptation
    # ===========================================
    
    def adapt_content(self, content: PostContent) -> PostContent:
        """Adapt content for LinkedIn's format and best practices."""
        adapted = PostContent(
            text=content.text,
            media=content.media,
            hashtags=content.hashtags[:5],  # LinkedIn recommends 3-5 hashtags
            mentions=content.mentions,
            link_url=content.link_url,
            link_preview=content.link_preview,
            linkedin_options=content.linkedin_options,
        )
        
        return adapted

