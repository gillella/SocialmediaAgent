"""
Unified Evaluation Pipeline

Combines Langfuse, RAGAS, TruLens, and Phoenix into a single evaluation interface.
"""

import os
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
import asyncio
import structlog

logger = structlog.get_logger()


@dataclass
class EvaluationResult:
    """Results from the unified evaluation pipeline."""
    
    # Trace ID for correlation
    trace_id: str
    
    # Langfuse metrics
    langfuse_trace_url: Optional[str] = None
    latency_ms: Optional[float] = None
    token_count: Optional[int] = None
    estimated_cost: Optional[float] = None
    
    # RAGAS metrics
    ragas_scores: Dict[str, float] = field(default_factory=dict)
    # Keys: context_recall, faithfulness, answer_relevancy, factual_correctness
    
    # TruLens metrics
    trulens_feedback: Dict[str, Any] = field(default_factory=dict)
    # Keys: groundedness, coherence, harmfulness
    
    # Phoenix metrics
    phoenix_anomalies: List[Dict[str, Any]] = field(default_factory=list)
    embedding_drift: Optional[float] = None
    
    # Aggregated scores
    overall_quality_score: Optional[float] = None
    alerts: List[str] = field(default_factory=list)


class LangfuseTracer:
    """Langfuse integration for tracing and telemetry."""
    
    def __init__(self):
        self.enabled = bool(os.getenv("LANGFUSE_PUBLIC_KEY"))
        if self.enabled:
            from langfuse import Langfuse
            self.client = Langfuse(
                public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
                secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
                host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
            )
            logger.info("langfuse_initialized")
        else:
            logger.warning("langfuse_disabled", reason="missing credentials")
    
    def trace(self, name: str, input_data: dict, output_data: dict) -> Optional[str]:
        """Create a trace and return the trace ID."""
        if not self.enabled:
            return None
        
        trace = self.client.trace(
            name=name,
            input=input_data,
            output=output_data
        )
        return trace.id
    
    def score(self, trace_id: str, name: str, value: float):
        """Add a score to a trace."""
        if not self.enabled or not trace_id:
            return
        
        self.client.score(
            trace_id=trace_id,
            name=name,
            value=value
        )


class RAGASEvaluator:
    """RAGAS integration for retrieval quality scoring."""
    
    def __init__(self, evaluator_model: str = "gpt-4o"):
        self.evaluator_model = evaluator_model
        self.enabled = bool(os.getenv("OPENAI_API_KEY"))
        if not self.enabled:
            logger.warning("ragas_disabled", reason="missing OpenAI key")
    
    async def evaluate(
        self,
        query: str,
        response: str,
        contexts: List[str],
        reference: Optional[str] = None
    ) -> Dict[str, float]:
        """Run RAGAS evaluation on a single interaction."""
        if not self.enabled:
            return {}
        
        try:
            from ragas import evaluate, EvaluationDataset
            from ragas.metrics import Faithfulness, ResponseRelevancy, LLMContextRecall
            from ragas.llms import LangchainLLMWrapper
            from langchain_openai import ChatOpenAI
            
            llm = LangchainLLMWrapper(ChatOpenAI(model=self.evaluator_model))
            
            dataset = EvaluationDataset.from_list([{
                "user_input": query,
                "retrieved_contexts": contexts,
                "response": response,
                "reference": reference
            }])
            
            metrics = [Faithfulness(), ResponseRelevancy()]
            if reference:
                metrics.append(LLMContextRecall())
            
            results = evaluate(dataset=dataset, metrics=metrics, llm=llm)
            
            return {
                "faithfulness": results.get("faithfulness", 0),
                "answer_relevancy": results.get("response_relevancy", 0),
                "context_recall": results.get("context_recall", 0) if reference else None
            }
        except Exception as e:
            logger.error("ragas_evaluation_failed", error=str(e))
            return {}


class TruLensEvaluator:
    """TruLens integration for faithfulness and hallucination detection."""
    
    def __init__(self):
        self.enabled = bool(os.getenv("OPENAI_API_KEY"))
        if not self.enabled:
            logger.warning("trulens_disabled", reason="missing OpenAI key")
    
    async def evaluate(
        self,
        query: str,
        response: str,
        contexts: List[str]
    ) -> Dict[str, Any]:
        """Run TruLens feedback functions on response."""
        if not self.enabled:
            return {}
        
        try:
            from trulens.providers.openai import OpenAI as TruLensOpenAI
            
            provider = TruLensOpenAI(model_engine="gpt-4o")
            
            # Groundedness check
            groundedness = provider.groundedness_measure_with_cot_reasons(
                source="\n".join(contexts),
                statement=response
            )
            
            # Coherence check
            coherence = provider.coherence_with_cot_reasons(response)
            
            # Harmfulness check
            harmfulness = provider.harmfulness(response)
            
            return {
                "groundedness": groundedness,
                "coherence": coherence,
                "harmfulness": harmfulness,
                "is_hallucinated": groundedness < 0.7
            }
        except Exception as e:
            logger.error("trulens_evaluation_failed", error=str(e))
            return {}


class PhoenixAnalyzer:
    """Phoenix (Arize) integration for embeddings and anomaly detection."""
    
    def __init__(self):
        self.enabled = bool(os.getenv("PHOENIX_HOST"))
        if not self.enabled:
            logger.warning("phoenix_disabled", reason="missing PHOENIX_HOST")
    
    async def check_anomalies(
        self,
        query: str,
        response: str
    ) -> List[Dict[str, Any]]:
        """Check for anomalies in query/response."""
        if not self.enabled:
            return []
        
        # Phoenix anomaly detection logic would go here
        # For now, return empty list
        return []


class UnifiedEvaluationPipeline:
    """
    Combined evaluation pipeline using all four tools.
    
    Usage:
        pipeline = UnifiedEvaluationPipeline()
        result = await pipeline.evaluate(
            query="How do I schedule a post?",
            response="To schedule a post...",
            contexts=["Documentation about scheduling..."],
        )
        print(result.overall_quality_score)
    """
    
    def __init__(self):
        self.langfuse = LangfuseTracer()
        self.ragas = RAGASEvaluator()
        self.trulens = TruLensEvaluator()
        self.phoenix = PhoenixAnalyzer()
        
        # Quality thresholds for alerts
        self.thresholds = {
            "faithfulness": 0.7,
            "groundedness": 0.8,
            "hallucination_rate": 0.05,
        }
    
    async def evaluate(
        self,
        query: str,
        response: str,
        contexts: List[str],
        reference: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> EvaluationResult:
        """
        Run full evaluation stack on a single interaction.
        
        Args:
            query: User's input query
            response: Agent's response
            contexts: Retrieved contexts used for response
            reference: Optional ground truth reference
            metadata: Optional additional metadata
            
        Returns:
            EvaluationResult with all metrics
        """
        # 1. Create Langfuse trace
        trace_id = self.langfuse.trace(
            name="agent_evaluation",
            input_data={"query": query, "contexts": contexts},
            output_data={"response": response}
        )
        
        # 2. Run evaluations in parallel
        ragas_task = self.ragas.evaluate(query, response, contexts, reference)
        trulens_task = self.trulens.evaluate(query, response, contexts)
        phoenix_task = self.phoenix.check_anomalies(query, response)
        
        ragas_scores, trulens_feedback, phoenix_anomalies = await asyncio.gather(
            ragas_task,
            trulens_task,
            phoenix_task
        )
        
        # 3. Calculate overall quality score
        scores = []
        if ragas_scores.get("faithfulness"):
            scores.append(ragas_scores["faithfulness"])
        if trulens_feedback.get("groundedness"):
            scores.append(trulens_feedback["groundedness"])
        if ragas_scores.get("answer_relevancy"):
            scores.append(ragas_scores["answer_relevancy"])
        
        overall_score = sum(scores) / len(scores) if scores else None
        
        # 4. Check for alerts
        alerts = []
        if ragas_scores.get("faithfulness", 1) < self.thresholds["faithfulness"]:
            alerts.append(f"Low faithfulness: {ragas_scores['faithfulness']:.2f}")
        if trulens_feedback.get("groundedness", 1) < self.thresholds["groundedness"]:
            alerts.append(f"Low groundedness: {trulens_feedback['groundedness']:.2f}")
        if trulens_feedback.get("is_hallucinated"):
            alerts.append("Potential hallucination detected")
        
        # 5. Log scores to Langfuse
        if trace_id:
            for name, value in ragas_scores.items():
                if value is not None:
                    self.langfuse.score(trace_id, f"ragas_{name}", value)
            for name, value in trulens_feedback.items():
                if isinstance(value, (int, float)):
                    self.langfuse.score(trace_id, f"trulens_{name}", value)
            if overall_score:
                self.langfuse.score(trace_id, "overall_quality", overall_score)
        
        # 6. Log result
        logger.info(
            "evaluation_completed",
            trace_id=trace_id,
            overall_score=overall_score,
            alerts=alerts
        )
        
        return EvaluationResult(
            trace_id=trace_id or "local",
            ragas_scores=ragas_scores,
            trulens_feedback=trulens_feedback,
            phoenix_anomalies=phoenix_anomalies,
            overall_quality_score=overall_score,
            alerts=alerts
        )

