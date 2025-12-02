"""
Main LangGraph Definition - Social Media Management Agent System

This graph orchestrates the multi-agent system for social media management.
The supervisor routes requests to specialist agents, which can emit
dynamic UI components for the frontend to render.
"""

from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from agents.state import AgentState
from agents.supervisor import route_to_agent, should_continue
from agents.content_agent import content_agent_node
from agents.scheduling_agent import scheduling_agent_node
from agents.analytics_agent import analytics_agent_node


# Placeholder agents for features not yet implemented
async def inbox_agent_node(state: AgentState) -> dict:
    """Inbox agent - handles social inbox management."""
    return {
        "task_stage": "inbox_placeholder",
        "messages": [AIMessage(
            content="📥 The Social Inbox feature is coming soon! I'll be able to help you manage all your messages, comments, and mentions from one place."
        )],
    }


async def automation_agent_node(state: AgentState) -> dict:
    """Automation agent - handles workflow automation."""
    return {
        "task_stage": "automation_placeholder",
        "messages": [AIMessage(
            content="🤖 Automation features are coming soon! You'll be able to set up content recycling, conditional posting, and automated engagement workflows."
        )],
    }


async def collaboration_agent_node(state: AgentState) -> dict:
    """Collaboration agent - handles team workflows."""
    return {
        "task_stage": "collaboration_placeholder",
        "messages": [AIMessage(
            content="👥 Team collaboration features are coming soon! You'll be able to set up approval workflows, assign content to team members, and manage permissions."
        )],
    }


async def general_agent_node(state: AgentState) -> dict:
    """General agent - handles general questions and help."""
    from langchain_openai import ChatOpenAI
    from config.settings import get_settings

    settings = get_settings()
    
    llm = ChatOpenAI(
        model=settings.default_llm_model,
        temperature=0.7,
        api_key=settings.openai_api_key,
    )

    system_prompt = """You are a helpful assistant for the AI Social Media Manager platform.
    
You can help users with:
- Understanding how to use the platform
- General questions about social media marketing
- Providing tips and best practices
- Explaining features and capabilities

The platform offers:
1. AI-powered content creation
2. Smart scheduling with optimal time suggestions
3. Analytics and performance insights
4. Social inbox for managing messages
5. Automation workflows
6. Team collaboration features

Be friendly, helpful, and encourage users to try the AI-powered features."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": state["messages"][-1].content},
    ]

    response = await llm.ainvoke(messages)
    
    return {
        "task_stage": "general_response",
        "messages": [AIMessage(content=response.content)],
    }


def create_social_media_graph():
    """
    Create the main social media management graph.
    
    Graph Structure:
    
    START
      │
      ▼
    supervisor (route to appropriate agent)
      │
      ├──► content_agent ──────►┐
      ├──► scheduling_agent ───►│
      ├──► analytics_agent ────►│
      ├──► inbox_agent ────────►├──► END
      ├──► automation_agent ───►│
      ├──► collaboration_agent ►│
      └──► general_agent ──────►┘
    """
    
    # Create the graph with our state schema
    workflow = StateGraph(AgentState)

    # Add the supervisor node
    workflow.add_node("supervisor", route_to_agent)

    # Add specialist agent nodes
    workflow.add_node("content_agent", content_agent_node)
    workflow.add_node("scheduling_agent", scheduling_agent_node)
    workflow.add_node("analytics_agent", analytics_agent_node)
    workflow.add_node("inbox_agent", inbox_agent_node)
    workflow.add_node("automation_agent", automation_agent_node)
    workflow.add_node("collaboration_agent", collaboration_agent_node)
    workflow.add_node("general_agent", general_agent_node)

    # Set entry point
    workflow.add_edge(START, "supervisor")

    # Add conditional routing from supervisor
    workflow.add_conditional_edges(
        "supervisor",
        should_continue,
        {
            "content_agent": "content_agent",
            "scheduling_agent": "scheduling_agent",
            "analytics_agent": "analytics_agent",
            "inbox_agent": "inbox_agent",
            "automation_agent": "automation_agent",
            "collaboration_agent": "collaboration_agent",
            "general_agent": "general_agent",
        }
    )

    # All specialist agents lead to END
    workflow.add_edge("content_agent", END)
    workflow.add_edge("scheduling_agent", END)
    workflow.add_edge("analytics_agent", END)
    workflow.add_edge("inbox_agent", END)
    workflow.add_edge("automation_agent", END)
    workflow.add_edge("collaboration_agent", END)
    workflow.add_edge("general_agent", END)

    return workflow


# Create the memory saver for persistence
memory = MemorySaver()

# Compile the graph
graph = create_social_media_graph().compile(
    checkpointer=memory,
    # Enable interrupt before content/scheduling agents for human-in-the-loop
    interrupt_before=["content_agent", "scheduling_agent"],
)


# Alternative graph without interrupts for testing
graph_no_interrupt = create_social_media_graph().compile(
    checkpointer=memory,
)


async def run_agent(
    user_message: str,
    thread_id: str,
    user_id: str = "default",
    team_id: str = "default",
    platforms: list[str] | None = None,
):
    """
    Run the social media agent with a user message.
    
    Args:
        user_message: The user's input message
        thread_id: Conversation thread ID for persistence
        user_id: User identifier
        team_id: Team identifier
        platforms: List of connected social platforms
    
    Yields:
        Streaming events from the agent
    """
    if platforms is None:
        platforms = ["twitter", "linkedin"]

    config = {
        "configurable": {
            "thread_id": thread_id,
            "user_id": user_id,
            "team_id": team_id,
        }
    }

    input_state = {
        "messages": [HumanMessage(content=user_message)],
        "user_id": user_id,
        "team_id": team_id,
        "connected_platforms": platforms,
    }

    async for event in graph.astream(
        input_state,
        config,
        stream_mode="values",
    ):
        yield event


# Export the graph for LangGraph server
__all__ = ["graph", "run_agent"]

