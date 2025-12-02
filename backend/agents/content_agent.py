"""
Content Agent - Handles content creation and editing.

This agent specializes in:
- Writing new social media posts
- Editing and improving existing content
- Adapting content for different platforms
- Generating content ideas and variations
- Emitting ContentEditor and PostPreview UI components
"""

import uuid
from typing import Any

from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.types import interrupt

from config.settings import get_settings

settings = get_settings()

# Platform-specific configurations
PLATFORM_CONFIG = {
    "twitter": {
        "max_length": 280,
        "supports_threads": True,
        "supports_media": True,
        "hashtag_limit": 3,
        "name": "Twitter/X",
    },
    "linkedin": {
        "max_length": 3000,
        "supports_threads": False,
        "supports_media": True,
        "hashtag_limit": 5,
        "name": "LinkedIn",
    },
    "instagram": {
        "max_length": 2200,
        "supports_threads": False,
        "supports_media": True,
        "hashtag_limit": 30,
        "name": "Instagram",
    },
    "facebook": {
        "max_length": 63206,
        "supports_threads": False,
        "supports_media": True,
        "hashtag_limit": 10,
        "name": "Facebook",
    },
    "threads": {
        "max_length": 500,
        "supports_threads": True,
        "supports_media": True,
        "hashtag_limit": 5,
        "name": "Threads",
    },
}

CONTENT_SYSTEM_PROMPT = """You are an expert social media content creator.

Your role is to help users create engaging, platform-optimized content.

For each piece of content you create, consider:
1. The target platform's best practices and limitations
2. The user's brand voice and tone
3. Engagement drivers (hooks, CTAs, questions)
4. Optimal use of hashtags, emojis, and formatting
5. Visual recommendations if applicable

Platform you're writing for: {platform}
Character limit: {max_length}
Hashtag recommendation: Use up to {hashtag_limit} relevant hashtags

User's request: {user_request}

Create content that is:
- Engaging and scroll-stopping
- Authentic to the user's voice
- Optimized for the platform's algorithm
- Action-oriented when appropriate
"""


def create_content_chain():
    """Create the content generation chain."""
    llm = ChatOpenAI(
        model=settings.default_llm_model,
        temperature=0.8,  # Higher creativity for content
        api_key=settings.openai_api_key,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", CONTENT_SYSTEM_PROMPT),
        ("human", "{user_request}"),
    ])

    return prompt | llm


def emit_ui_component(component_type: str, props: dict[str, Any]) -> dict:
    """Create a UI component specification."""
    return {
        "type": "ui_component",
        "id": str(uuid.uuid4()),
        "component": component_type,
        "props": props,
    }


async def generate_hashtag_suggestions(content: str, platform: str) -> list[str]:
    """Generate relevant hashtag suggestions for the content."""
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.5,
        api_key=settings.openai_api_key,
    )

    prompt = f"""Given this social media post for {platform}:

{content}

Suggest 5-10 relevant hashtags that would increase visibility.
Return only the hashtags, one per line, including the # symbol.
Focus on a mix of popular and niche hashtags."""

    response = await llm.ainvoke(prompt)
    hashtags = [
        tag.strip()
        for tag in response.content.split("\n")
        if tag.strip().startswith("#")
    ]
    return hashtags[:10]


async def generate_tone_variations(content: str, platform: str) -> list[dict]:
    """Generate content variations with different tones."""
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=settings.openai_api_key,
    )

    tones = ["professional", "casual", "enthusiastic", "thought-provoking"]
    variations = []

    for tone in tones:
        prompt = f"""Rewrite this {platform} post in a {tone} tone:

{content}

Keep the same message but adjust the voice and style.
Maintain the character limit for {platform}."""

        response = await llm.ainvoke(prompt)
        variations.append({
            "tone": tone,
            "content": response.content,
        })

    return variations


async def content_agent_node(state: dict, config: RunnableConfig) -> dict:
    """
    Content Agent node - handles content creation workflows.
    
    This node:
    1. Analyzes the content request
    2. Generates an initial draft
    3. Emits ContentEditor UI for user editing
    4. Waits for user approval via interrupt
    """
    from langgraph.config import get_stream_writer

    writer = get_stream_writer(config)

    # Get context from state
    user_message = state["messages"][-1].content
    platforms = state.get("connected_platforms", ["twitter"])
    target_platform = platforms[0]  # Default to first platform

    # Detect if user specified a platform
    for platform in PLATFORM_CONFIG.keys():
        if platform in user_message.lower():
            target_platform = platform
            break

    platform_config = PLATFORM_CONFIG[target_platform]

    # Generate initial content
    content_chain = create_content_chain()
    
    response = await content_chain.ainvoke({
        "platform": platform_config["name"],
        "max_length": platform_config["max_length"],
        "hashtag_limit": platform_config["hashtag_limit"],
        "user_request": user_message,
    })

    draft_content = response.content

    # Generate suggestions in parallel
    hashtags = await generate_hashtag_suggestions(draft_content, target_platform)
    tone_variations = await generate_tone_variations(draft_content, target_platform)

    # Stream the response message
    await writer({
        "type": "message",
        "content": f"I've created a draft for your {platform_config['name']} post. You can edit it below, and I'll help you refine it further.",
    })

    # Emit ContentEditor UI component
    await writer(emit_ui_component("ContentEditor", {
        "initialContent": draft_content,
        "platform": target_platform,
        "maxLength": platform_config["max_length"],
        "suggestions": {
            "hashtags": hashtags,
            "toneAlternatives": tone_variations,
        },
        "allowMedia": platform_config["supports_media"],
    }))

    # Emit PostPreview UI component
    await writer(emit_ui_component("PostPreview", {
        "content": draft_content,
        "platform": target_platform,
        "variant": "card",
    }))

    # Interrupt for user input (Human-in-the-Loop)
    user_response = interrupt({
        "type": "content_review",
        "message": "Review your content and click 'Approve' to continue, or tell me what changes you'd like.",
        "actions": ["approve", "edit", "regenerate"],
    })

    # Process user response
    if user_response.get("action") == "approve":
        final_content = user_response.get("content", draft_content)
        
        return {
            "draft_content": {
                "text": final_content,
                "platform": target_platform,
                "hashtags": hashtags[:platform_config["hashtag_limit"]],
            },
            "task_stage": "content_approved",
            "messages": [AIMessage(content=f"Great! Your content is ready. Would you like to schedule it or post it now?")],
        }
    
    elif user_response.get("action") == "edit":
        # User wants to continue editing, update draft
        return {
            "draft_content": {
                "text": user_response.get("content", draft_content),
                "platform": target_platform,
            },
            "task_stage": "editing",
            "messages": [AIMessage(content="I've saved your changes. Let me know when you're ready to schedule or if you want more suggestions.")],
        }
    
    else:
        # Regenerate content
        return {
            "task_stage": "regenerating",
            "messages": [AIMessage(content="I'll create a new version. What would you like me to change?")],
        }


async def adapt_content_for_platform(content: str, source_platform: str, target_platform: str) -> str:
    """Adapt content from one platform to another."""
    llm = ChatOpenAI(
        model=settings.default_llm_model,
        temperature=0.7,
        api_key=settings.openai_api_key,
    )

    source_config = PLATFORM_CONFIG.get(source_platform, PLATFORM_CONFIG["twitter"])
    target_config = PLATFORM_CONFIG.get(target_platform, PLATFORM_CONFIG["twitter"])

    prompt = f"""Adapt this {source_config['name']} post for {target_config['name']}:

Original post:
{content}

Target platform requirements:
- Character limit: {target_config['max_length']}
- Hashtag limit: {target_config['hashtag_limit']}
- Platform: {target_config['name']}

Adapt the content while:
1. Maintaining the core message
2. Optimizing for the target platform's style
3. Adjusting length and format appropriately
4. Using platform-appropriate hashtags and formatting"""

    response = await llm.ainvoke(prompt)
    return response.content

