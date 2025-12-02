"""
Analytics Agent - Handles performance insights and data visualization.

This agent specializes in:
- Viewing engagement metrics
- Analyzing post performance
- Understanding audience behavior
- Comparing performance over time
- Providing AI-powered recommendations
- Emitting EngagementChart and MetricsCard UI components
"""

import uuid
from datetime import datetime, timedelta
from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI

from config.settings import get_settings

settings = get_settings()


def emit_ui_component(component_type: str, props: dict[str, Any]) -> dict:
    """Create a UI component specification."""
    return {
        "type": "ui_component",
        "id": str(uuid.uuid4()),
        "component": component_type,
        "props": props,
    }


async def get_engagement_data(
    user_id: str,
    platform: str,
    time_range: str = "30d"
) -> list[dict]:
    """
    Get engagement data for visualization.
    
    In production, this would query the analytics database.
    """
    import random
    
    # Parse time range
    days = int(time_range.replace("d", ""))
    
    # Generate mock data
    data = []
    base_impressions = random.randint(500, 2000)
    base_engagements = random.randint(50, 200)
    
    for i in range(days):
        date = datetime.now() - timedelta(days=days - i - 1)
        
        # Add some variance
        daily_variance = random.uniform(0.7, 1.3)
        weekend_boost = 1.2 if date.weekday() >= 5 else 1.0
        
        impressions = int(base_impressions * daily_variance * weekend_boost)
        engagements = int(base_engagements * daily_variance * weekend_boost)
        
        data.append({
            "date": date.strftime("%Y-%m-%d"),
            "impressions": impressions,
            "engagements": engagements,
            "clicks": int(engagements * 0.3),
            "shares": int(engagements * 0.1),
            "engagement_rate": round((engagements / impressions) * 100, 2),
        })
    
    return data


async def get_top_performing_posts(
    user_id: str,
    platform: str,
    limit: int = 5
) -> list[dict]:
    """Get top performing posts by engagement."""
    # Mock data - in production, query from database
    return [
        {
            "id": "post-1",
            "content": "🚀 Excited to announce our new feature launch! This is going to change how you...",
            "platform": platform,
            "publishedAt": (datetime.now() - timedelta(days=5)).isoformat(),
            "metrics": {
                "impressions": 5420,
                "engagements": 342,
                "engagementRate": 6.31,
                "clicks": 89,
                "shares": 23,
            },
        },
        {
            "id": "post-2",
            "content": "5 productivity tips that changed how I work:\n\n1. Time blocking...",
            "platform": platform,
            "publishedAt": (datetime.now() - timedelta(days=12)).isoformat(),
            "metrics": {
                "impressions": 4150,
                "engagements": 298,
                "engagementRate": 7.18,
                "clicks": 67,
                "shares": 31,
            },
        },
        {
            "id": "post-3",
            "content": "Just hit 10K followers! 🎉 Thank you all for the incredible support...",
            "platform": platform,
            "publishedAt": (datetime.now() - timedelta(days=20)).isoformat(),
            "metrics": {
                "impressions": 8900,
                "engagements": 521,
                "engagementRate": 5.85,
                "clicks": 34,
                "shares": 45,
            },
        },
    ]


async def generate_analytics_insights(
    engagement_data: list[dict],
    top_posts: list[dict],
    platform: str
) -> list[dict]:
    """Generate AI insights from analytics data."""
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.5,
        api_key=settings.openai_api_key,
    )

    # Calculate summary stats
    total_impressions = sum(d["impressions"] for d in engagement_data)
    total_engagements = sum(d["engagements"] for d in engagement_data)
    avg_engagement_rate = sum(d["engagement_rate"] for d in engagement_data) / len(engagement_data)
    
    # Find trends
    first_half = engagement_data[:len(engagement_data)//2]
    second_half = engagement_data[len(engagement_data)//2:]
    
    first_half_avg = sum(d["engagements"] for d in first_half) / len(first_half)
    second_half_avg = sum(d["engagements"] for d in second_half) / len(second_half)
    
    trend_direction = "up" if second_half_avg > first_half_avg else "down"
    trend_percent = abs((second_half_avg - first_half_avg) / first_half_avg * 100)

    # Generate insights prompt
    prompt = f"""Analyze this social media performance data and provide 3-4 actionable insights:

Platform: {platform}
Time Period: {len(engagement_data)} days
Total Impressions: {total_impressions:,}
Total Engagements: {total_engagements:,}
Average Engagement Rate: {avg_engagement_rate:.2f}%
Trend: Engagement is {trend_direction} {trend_percent:.1f}% compared to first half of period

Top performing post themes:
{chr(10).join([f"- {p['content'][:100]}... (engagement rate: {p['metrics']['engagementRate']}%)" for p in top_posts])}

Provide specific, actionable insights in this JSON format:
[
  {{"type": "trend", "message": "..."}},
  {{"type": "recommendation", "message": "..."}},
  {{"type": "peak", "message": "..."}}
]"""

    response = await llm.ainvoke(prompt)
    
    # Parse insights (with fallback)
    try:
        import json
        insights = json.loads(response.content)
    except:
        insights = [
            {"type": "trend", "message": f"Engagement is trending {trend_direction} by {trend_percent:.1f}%"},
            {"type": "recommendation", "message": "Your top posts use emojis and numbered lists - keep using these formats"},
            {"type": "peak", "message": "Your best engagement comes from milestone celebration posts"},
        ]
    
    return insights


async def analytics_agent_node(state: dict, config: RunnableConfig) -> dict:
    """
    Analytics Agent node - handles analytics and insights requests.
    
    This node:
    1. Determines what analytics the user wants
    2. Fetches relevant data
    3. Generates AI insights
    4. Emits visualization UI components
    """
    from langgraph.config import get_stream_writer

    writer = get_stream_writer(config)

    user_message = state["messages"][-1].content
    user_id = state.get("user_id", "default")
    platforms = state.get("connected_platforms", ["twitter"])
    
    # Determine platform and time range from message
    target_platform = platforms[0]
    time_range = "30d"  # Default
    
    for platform in ["twitter", "linkedin", "instagram", "facebook"]:
        if platform in user_message.lower():
            target_platform = platform
            break
    
    if "week" in user_message.lower():
        time_range = "7d"
    elif "month" in user_message.lower():
        time_range = "30d"
    elif "quarter" in user_message.lower():
        time_range = "90d"

    # Fetch data
    engagement_data = await get_engagement_data(user_id, target_platform, time_range)
    top_posts = await get_top_performing_posts(user_id, target_platform)
    insights = await generate_analytics_insights(engagement_data, top_posts, target_platform)

    # Calculate summary metrics
    total_impressions = sum(d["impressions"] for d in engagement_data)
    total_engagements = sum(d["engagements"] for d in engagement_data)
    avg_engagement_rate = sum(d["engagement_rate"] for d in engagement_data) / len(engagement_data)

    # Stream response message
    await writer({
        "type": "message",
        "content": f"Here's your {target_platform.title()} performance analysis for the past {time_range.replace('d', ' days')}.",
    })

    # Emit metrics cards
    await writer(emit_ui_component("MetricsCard", {
        "label": "Total Impressions",
        "value": total_impressions,
        "change": {"value": 12, "period": "vs last period", "direction": "up"},
        "icon": "eye",
    }))

    await writer(emit_ui_component("MetricsCard", {
        "label": "Engagements",
        "value": total_engagements,
        "change": {"value": 8, "period": "vs last period", "direction": "up"},
        "icon": "heart",
    }))

    await writer(emit_ui_component("MetricsCard", {
        "label": "Engagement Rate",
        "value": avg_engagement_rate,
        "unit": "%",
        "change": {"value": 0.5, "period": "vs last period", "direction": "up"},
        "icon": "trending-up",
    }))

    # Emit engagement chart
    await writer(emit_ui_component("EngagementChart", {
        "data": engagement_data,
        "chartType": "area",
        "timeRange": time_range,
        "insights": insights,
        "showTrendline": True,
    }))

    # Emit top posts table
    await writer(emit_ui_component("PerformanceTable", {
        "posts": top_posts,
        "sortBy": "engagementRate",
        "sortDirection": "desc",
    }))

    # Generate insight message
    insight_messages = "\n".join([f"• {i['message']}" for i in insights])
    
    return {
        "analytics_data": {
            "engagement_data": engagement_data,
            "top_posts": top_posts,
            "summary": {
                "impressions": total_impressions,
                "engagements": total_engagements,
                "engagement_rate": avg_engagement_rate,
            },
        },
        "insights": insights,
        "task_stage": "analytics_displayed",
        "messages": [AIMessage(
            content=f"**Key Insights:**\n{insight_messages}\n\nWould you like me to dive deeper into any of these metrics or create content based on these insights?"
        )],
    }

