"""
Memory Store Configuration and Setup.

This module configures the LangGraph Store for long-term memory persistence.
Supports both development (in-memory) and production (PostgreSQL) backends.
"""

import os
from typing import Optional

from langchain_openai import OpenAIEmbeddings
from langgraph.store.memory import InMemoryStore

from config.settings import get_settings

settings = get_settings()


def get_embeddings():
    """Get embeddings function for semantic search."""
    if settings.openai_api_key:
        embeddings = OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model="text-embedding-3-small",
        )
        return embeddings.embed_documents
    return None


def create_memory_store():
    """
    Create the appropriate memory store based on environment.
    
    In development: InMemoryStore
    In production: PostgresStore (requires DATABASE_URL)
    """
    embed_fn = get_embeddings()
    
    if settings.environment == "production" and settings.database_url:
        # Use PostgreSQL in production
        try:
            from langgraph.store.postgres import PostgresStore
            
            store = PostgresStore.from_conn_string(
                settings.database_url,
                index={
                    "embed": embed_fn,
                    "dims": 1536,  # text-embedding-3-small dimensions
                } if embed_fn else None
            )
            return store
        except ImportError:
            print("Warning: PostgresStore not available, falling back to InMemoryStore")
    
    # Use in-memory store for development
    return InMemoryStore(
        index={
            "embed": embed_fn,
            "dims": 1536,
        } if embed_fn else None
    )


# Global store instance
_store: Optional[InMemoryStore] = None


def get_store():
    """Get or create the global store instance."""
    global _store
    if _store is None:
        _store = create_memory_store()
    return _store


# Namespace helpers
class MemoryNamespaces:
    """Memory namespace definitions."""
    
    @staticmethod
    def user_profile(user_id: str) -> tuple:
        return ("users", user_id, "profile")
    
    @staticmethod
    def brand_voice(user_id: str) -> tuple:
        return ("users", user_id, "brand")
    
    @staticmethod
    def content_history(user_id: str) -> tuple:
        return ("users", user_id, "content")
    
    @staticmethod
    def procedures(user_id: str) -> tuple:
        return ("users", user_id, "procedures")
    
    @staticmethod
    def analytics(user_id: str) -> tuple:
        return ("users", user_id, "analytics")
    
    @staticmethod
    def team_brand(team_id: str) -> tuple:
        return ("teams", team_id, "brand")
    
    @staticmethod
    def team_templates(team_id: str) -> tuple:
        return ("teams", team_id, "templates")

