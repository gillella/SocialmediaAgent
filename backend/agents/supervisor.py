"""
Supervisor Agent - Routes tasks to specialized agents.

The supervisor analyzes user intent and delegates to the appropriate
specialist agent: content, scheduling, analytics, inbox, automation, or collaboration.
"""

from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from config.settings import get_settings

settings = get_settings()


class RouteDecision(BaseModel):
    """Decision on which agent should handle the task."""

    agent: Literal[
        "content",
        "scheduling",
        "analytics",
        "inbox",
        "automation",
        "collaboration",
        "general",
    ] = Field(description="The specialist agent to route to")

    reasoning: str = Field(description="Brief explanation of why this agent was chosen")

    task_summary: str = Field(description="Summary of the task for the specialist agent")


SUPERVISOR_SYSTEM_PROMPT = """You are the supervisor agent for an AI-powered social media management platform.

Your role is to analyze user requests and route them to the most appropriate specialist agent:

1. **content** - Creating, editing, or improving social media posts
   - Writing new posts
   - Editing existing content
   - Generating ideas or variations
   - Adapting content for different platforms

2. **scheduling** - Managing when posts are published
   - Scheduling posts for specific times
   - Finding optimal posting times
   - Managing the content queue
   - Rescheduling or cancelling posts

3. **analytics** - Understanding performance and insights
   - Viewing engagement metrics
   - Analyzing post performance
   - Understanding audience behavior
   - Comparing performance over time
   - Getting recommendations based on data

4. **inbox** - Managing social media conversations
   - Reading and replying to messages/DMs
   - Managing comments
   - Prioritizing conversations
   - Handling mentions

5. **automation** - Setting up automated workflows
   - Creating posting rules
   - Setting up content recycling
   - Configuring triggers and conditions
   - Managing follow-up automations

6. **collaboration** - Team coordination and approvals
   - Content approval workflows
   - Assigning tasks to team members
   - Managing permissions
   - Team communication

7. **general** - Questions about the platform or general help

Analyze the user's message carefully and determine the best agent to handle their request.
If the request spans multiple domains, choose the primary domain and note that in your reasoning.

Current connected platforms: {platforms}
"""


def create_supervisor_chain():
    """Create the supervisor routing chain."""
    llm = ChatOpenAI(
        model=settings.default_llm_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )

    # Use structured output for reliable routing
    structured_llm = llm.with_structured_output(RouteDecision)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SUPERVISOR_SYSTEM_PROMPT),
        ("human", "{user_message}"),
    ])

    return prompt | structured_llm


async def route_to_agent(state: dict) -> dict:
    """
    Supervisor node that routes to the appropriate specialist agent.
    
    Args:
        state: Current agent state with messages and context
        
    Returns:
        Updated state with assigned_agent set
    """
    supervisor_chain = create_supervisor_chain()

    # Get the last user message
    last_message = state["messages"][-1]
    user_message = last_message.content if isinstance(last_message, HumanMessage) else str(last_message)

    # Get connected platforms for context
    platforms = state.get("connected_platforms", ["twitter", "linkedin"])

    # Route the message
    decision: RouteDecision = await supervisor_chain.ainvoke({
        "user_message": user_message,
        "platforms": ", ".join(platforms),
    })

    return {
        "assigned_agent": decision.agent,
        "current_task": decision.task_summary,
        "task_stage": "assigned",
    }


def should_continue(state: dict) -> str:
    """
    Determine which agent node to route to based on supervisor decision.
    
    Returns the name of the next node to execute.
    """
    assigned_agent = state.get("assigned_agent", "general")
    
    # Map agent types to node names
    agent_node_map = {
        "content": "content_agent",
        "scheduling": "scheduling_agent",
        "analytics": "analytics_agent",
        "inbox": "inbox_agent",
        "automation": "automation_agent",
        "collaboration": "collaboration_agent",
        "general": "general_agent",
    }
    
    return agent_node_map.get(assigned_agent, "general_agent")

