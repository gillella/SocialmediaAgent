"""
Scheduling Agent - Handles post scheduling and calendar management.

This agent specializes in:
- Scheduling posts for specific times
- Finding optimal posting times based on analytics
- Managing the content queue
- Rescheduling or cancelling posts
- Emitting Calendar and TimeSlotPicker UI components
"""

import uuid
from datetime import datetime, timedelta
from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.types import interrupt

from config.settings import get_settings

settings = get_settings()


# Optimal posting times by platform (based on general research)
# In production, these would be personalized based on user analytics
DEFAULT_OPTIMAL_TIMES = {
    "twitter": [
        {"day": "Monday", "times": ["09:00", "12:00", "17:00"]},
        {"day": "Tuesday", "times": ["09:00", "12:00", "17:00"]},
        {"day": "Wednesday", "times": ["09:00", "12:00", "17:00"]},
        {"day": "Thursday", "times": ["09:00", "12:00", "17:00"]},
        {"day": "Friday", "times": ["09:00", "12:00", "15:00"]},
    ],
    "linkedin": [
        {"day": "Tuesday", "times": ["10:00", "12:00"]},
        {"day": "Wednesday", "times": ["10:00", "12:00"]},
        {"day": "Thursday", "times": ["10:00", "12:00"]},
    ],
    "instagram": [
        {"day": "Monday", "times": ["11:00", "14:00", "19:00"]},
        {"day": "Tuesday", "times": ["11:00", "14:00", "19:00"]},
        {"day": "Wednesday", "times": ["11:00", "14:00", "19:00"]},
        {"day": "Thursday", "times": ["11:00", "14:00", "19:00"]},
        {"day": "Friday", "times": ["10:00", "14:00"]},
        {"day": "Saturday", "times": ["10:00", "11:00"]},
        {"day": "Sunday", "times": ["10:00", "11:00"]},
    ],
    "facebook": [
        {"day": "Monday", "times": ["09:00", "13:00"]},
        {"day": "Tuesday", "times": ["09:00", "13:00"]},
        {"day": "Wednesday", "times": ["09:00", "13:00"]},
        {"day": "Thursday", "times": ["09:00", "13:00"]},
        {"day": "Friday", "times": ["09:00", "13:00"]},
    ],
}


def emit_ui_component(component_type: str, props: dict[str, Any]) -> dict:
    """Create a UI component specification."""
    return {
        "type": "ui_component",
        "id": str(uuid.uuid4()),
        "component": component_type,
        "props": props,
    }


async def get_optimal_posting_times(
    platform: str,
    user_id: str,
    days_ahead: int = 7
) -> list[dict]:
    """
    Get optimal posting times for a user.
    
    In production, this would analyze the user's historical engagement data
    to find personalized optimal times.
    """
    # Use default times for now (would be replaced with actual analytics)
    platform_times = DEFAULT_OPTIMAL_TIMES.get(platform, DEFAULT_OPTIMAL_TIMES["twitter"])
    
    recommended_slots = []
    today = datetime.now()
    
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    for i in range(days_ahead):
        check_date = today + timedelta(days=i)
        day_name = day_names[check_date.weekday()]
        
        # Find times for this day
        for day_config in platform_times:
            if day_config["day"] == day_name:
                for time_str in day_config["times"]:
                    hour, minute = map(int, time_str.split(":"))
                    slot_datetime = check_date.replace(
                        hour=hour, 
                        minute=minute, 
                        second=0, 
                        microsecond=0
                    )
                    
                    # Only include future times
                    if slot_datetime > datetime.now():
                        # Generate an engagement score (in production, from ML model)
                        base_score = 75
                        # Boost score for best days
                        if day_name in ["Tuesday", "Wednesday", "Thursday"]:
                            base_score += 10
                        # Boost score for optimal hours
                        if 9 <= hour <= 12:
                            base_score += 8
                        
                        recommended_slots.append({
                            "datetime": slot_datetime.isoformat(),
                            "score": min(base_score, 100),
                            "reason": f"High {platform} engagement typically on {day_name}s at {time_str}",
                        })
    
    # Sort by score and return top 10
    recommended_slots.sort(key=lambda x: x["score"], reverse=True)
    return recommended_slots[:10]


async def get_scheduled_posts(user_id: str, team_id: str) -> list[dict]:
    """
    Get currently scheduled posts.
    
    In production, this would query the database.
    """
    # Mock data for now
    return [
        {
            "id": "post-1",
            "title": "Product announcement",
            "content": "Excited to share our latest feature...",
            "platform": "twitter",
            "scheduledTime": (datetime.now() + timedelta(days=1)).isoformat(),
            "status": "scheduled",
        },
        {
            "id": "post-2",
            "title": "Weekly tips",
            "content": "5 tips for better productivity...",
            "platform": "linkedin",
            "scheduledTime": (datetime.now() + timedelta(days=2)).isoformat(),
            "status": "scheduled",
        },
    ]


async def scheduling_agent_node(state: dict, config: RunnableConfig) -> dict:
    """
    Scheduling Agent node - handles post scheduling workflows.
    
    This node:
    1. Analyzes scheduling request
    2. Gets optimal posting times
    3. Emits Calendar UI for time selection
    4. Handles schedule confirmation via interrupt
    """
    from langgraph.config import get_stream_writer

    writer = get_stream_writer(config)

    user_message = state["messages"][-1].content
    user_id = state.get("user_id", "default")
    team_id = state.get("team_id", "default")
    draft_content = state.get("draft_content")
    
    # Determine platform from context
    platforms = state.get("connected_platforms", ["twitter"])
    target_platform = platforms[0]
    
    if draft_content and draft_content.get("platform"):
        target_platform = draft_content["platform"]

    # Get optimal times and existing schedule
    optimal_times = await get_optimal_posting_times(target_platform, user_id)
    scheduled_posts = await get_scheduled_posts(user_id, team_id)

    # Stream response message
    await writer({
        "type": "message",
        "content": f"I've analyzed the best times to post on {target_platform.title()}. The calendar below shows my recommendations based on when your audience is most active.",
    })

    # Emit Calendar UI component
    await writer(emit_ui_component("Calendar", {
        "view": "week",
        "focusDate": datetime.now().isoformat(),
        "recommendedSlots": optimal_times,
        "scheduledPosts": scheduled_posts,
    }))

    # If there's content to schedule, show scheduling options
    if draft_content:
        top_recommendation = optimal_times[0] if optimal_times else None
        
        await writer({
            "type": "message",
            "content": f"Your content is ready to schedule. I recommend posting on {top_recommendation['datetime'][:10]} - this time typically sees {top_recommendation['score']}% engagement potential.",
        })
        
        # Emit time slot picker for quick selection
        await writer(emit_ui_component("TimeSlotPicker", {
            "recommendedSlots": optimal_times[:5],
            "platform": target_platform,
            "content": draft_content.get("text", ""),
        }))

    # Interrupt for user selection
    user_response = interrupt({
        "type": "schedule_selection",
        "message": "Select a time from the calendar or recommendations, or tell me a specific time you'd like.",
        "actions": ["select_time", "custom_time", "schedule_now"],
    })

    # Process the response
    if user_response.get("action") == "select_time":
        selected_time = user_response.get("datetime")
        
        # Create scheduled post
        new_post = {
            "id": f"post-{uuid.uuid4().hex[:8]}",
            "content": draft_content,
            "scheduledTime": selected_time,
            "platform": target_platform,
            "status": "scheduled",
        }
        
        return {
            "scheduled_posts": state.get("scheduled_posts", []) + [new_post],
            "task_stage": "scheduled",
            "messages": [AIMessage(
                content=f"✅ Your post has been scheduled for {selected_time}. I'll make sure it goes out on time!"
            )],
        }
    
    elif user_response.get("action") == "schedule_now":
        return {
            "task_stage": "publishing",
            "messages": [AIMessage(content="Publishing your post now...")],
        }
    
    else:
        # Custom time requested
        return {
            "task_stage": "custom_time_input",
            "messages": [AIMessage(
                content="Please tell me the specific date and time you'd like to schedule this post."
            )],
        }


async def reschedule_post(post_id: str, new_time: datetime, user_id: str) -> dict:
    """Reschedule an existing post."""
    # In production, this would update the database
    return {
        "success": True,
        "post_id": post_id,
        "new_time": new_time.isoformat(),
        "message": f"Post rescheduled to {new_time.strftime('%B %d at %I:%M %p')}",
    }


async def cancel_scheduled_post(post_id: str, user_id: str) -> dict:
    """Cancel a scheduled post."""
    # In production, this would update the database
    return {
        "success": True,
        "post_id": post_id,
        "message": "Post has been cancelled and moved to drafts.",
    }

