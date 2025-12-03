"""
Pytest Configuration and Shared Fixtures

Provides common fixtures and configuration for all tests.
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ===========================================
# Async Event Loop
# ===========================================

@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ===========================================
# Mock Credentials
# ===========================================

@pytest.fixture
def twitter_credentials() -> Dict[str, str]:
    """Mock Twitter API credentials."""
    return {
        "api_key": "test_api_key",
        "api_secret": "test_api_secret",
        "access_token": "test_access_token",
        "access_secret": "test_access_secret",
        "bearer_token": "test_bearer_token",
    }


@pytest.fixture
def linkedin_credentials() -> Dict[str, str]:
    """Mock LinkedIn API credentials."""
    return {
        "access_token": "test_linkedin_token",
        "client_id": "test_client_id",
        "client_secret": "test_client_secret",
    }


@pytest.fixture
def meta_credentials() -> Dict[str, str]:
    """Mock Meta API credentials."""
    return {
        "access_token": "test_meta_token",
        "page_id": "test_page_id",
        "instagram_account_id": "test_ig_account_id",
    }


# ===========================================
# Sample Content Fixtures
# ===========================================

@pytest.fixture
def sample_post_content():
    """Sample post content for testing."""
    from integrations.social.base import PostContent, MediaAttachment, MediaType
    
    return PostContent(
        text="This is a test post about AI and technology! 🚀",
        hashtags=["AI", "Tech", "Innovation"],
        mentions=["testuser"],
        link_url="https://example.com/article",
    )


@pytest.fixture
def sample_post_with_media():
    """Sample post content with media."""
    from integrations.social.base import PostContent, MediaAttachment, MediaType
    
    return PostContent(
        text="Check out this amazing image!",
        media=[
            MediaAttachment(
                url="https://example.com/image.jpg",
                media_type=MediaType.IMAGE,
                alt_text="A beautiful sunset",
            )
        ],
        hashtags=["photography", "sunset"],
    )


@pytest.fixture
def long_post_content():
    """Post content that exceeds Twitter's character limit."""
    from integrations.social.base import PostContent
    
    return PostContent(
        text="A" * 300,  # Exceeds Twitter's 280 limit
        hashtags=["test"],
    )


@pytest.fixture
def sample_analytics_data():
    """Sample analytics data."""
    from integrations.social.base import AnalyticsData
    
    return AnalyticsData(
        impressions=10000,
        reach=8000,
        engagements=500,
        likes=300,
        comments=50,
        shares=150,
        clicks=200,
        engagement_rate=5.0,
    )


@pytest.fixture
def sample_user_profile():
    """Sample user profile."""
    from integrations.social.base import UserProfile
    
    return UserProfile(
        platform="twitter",
        platform_user_id="123456789",
        username="testuser",
        display_name="Test User",
        bio="Just a test account",
        avatar_url="https://example.com/avatar.jpg",
        follower_count=1000,
        following_count=500,
        post_count=100,
        is_verified=False,
    )


# ===========================================
# Mock API Responses
# ===========================================

@pytest.fixture
def mock_twitter_response():
    """Mock Twitter API response."""
    return {
        "data": {
            "id": "1234567890",
            "text": "Test tweet",
        }
    }


@pytest.fixture
def mock_linkedin_response():
    """Mock LinkedIn API response."""
    return {
        "id": "urn:li:share:1234567890",
    }


@pytest.fixture
def mock_meta_response():
    """Mock Meta API response."""
    return {
        "id": "1234567890_0987654321",
    }


# ===========================================
# Date Fixtures
# ===========================================

@pytest.fixture
def date_range():
    """Date range for analytics tests."""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=7)
    return start_date, end_date


# ===========================================
# HTTP Client Mocks
# ===========================================

@pytest.fixture
def mock_httpx_client():
    """Mock httpx AsyncClient."""
    with patch("httpx.AsyncClient") as mock:
        client = AsyncMock()
        mock.return_value.__aenter__.return_value = client
        yield client


# ===========================================
# Platform Mock Factories
# ===========================================

@pytest.fixture
def mock_twitter_platform(twitter_credentials):
    """Create a mock Twitter platform."""
    from integrations.social.platforms.twitter import TwitterPlatform
    
    platform = TwitterPlatform(twitter_credentials)
    platform._authenticated = True
    platform._client = AsyncMock()
    platform._auth_client = MagicMock()
    platform._api_v1 = MagicMock()
    
    return platform


@pytest.fixture
def mock_linkedin_platform(linkedin_credentials):
    """Create a mock LinkedIn platform."""
    from integrations.social.platforms.linkedin import LinkedInPlatform
    
    platform = LinkedInPlatform(linkedin_credentials)
    platform._authenticated = True
    platform._user_id = "test_user_123"
    
    # Create a proper async mock client
    mock_client = AsyncMock()
    
    # Mock response that returns proper data
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {}
    mock_response.headers = {}
    mock_response.text = ""
    mock_response.content = b'{}'
    
    mock_client.get.return_value = mock_response
    mock_client.post.return_value = mock_response
    mock_client.delete.return_value = mock_response
    
    platform._http_client = mock_client
    
    return platform


@pytest.fixture
def mock_meta_platform(meta_credentials):
    """Create a mock Meta platform."""
    from integrations.social.platforms.meta import MetaPlatform
    
    platform = MetaPlatform(meta_credentials, target_platform="instagram")
    platform._authenticated = True
    
    # Create a proper async mock client
    mock_client = AsyncMock()
    
    # Mock response that returns proper data
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {}
    mock_response.headers = {}
    mock_response.text = ""
    mock_response.content = b'{}'
    
    mock_client.get.return_value = mock_response
    mock_client.post.return_value = mock_response
    mock_client.delete.return_value = mock_response
    
    platform._http_client = mock_client
    
    return platform

