"""
12-Factor Agent Evaluation Stack

This module provides unified evaluation capabilities using:
- Langfuse: Telemetry, tracing, and experiment management
- RAGAS: Retrieval quality scoring
- TruLens: Faithfulness and hallucination detection
- Phoenix (Arize): Embeddings visualization and anomaly detection
"""

from .pipeline import UnifiedEvaluationPipeline

__all__ = ["UnifiedEvaluationPipeline"]

