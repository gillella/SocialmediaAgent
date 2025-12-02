# 12-Factor Agent Evaluation Stack

## Overview

The **12-Factor Agent Evaluation Stack** provides comprehensive observability, evaluation, and monitoring for production AI applications. This stack combines four powerful tools:

| Tool | Purpose | Key Capabilities |
|------|---------|------------------|
| **Langfuse** | Telemetry + Experiments | Tracing, prompt management, cost tracking |
| **RAGAS** | Retrieval Scoring | RAG evaluation metrics, automated scoring |
| **TruLens** | Faithfulness Detection | Hallucination detection, feedback functions |
| **Phoenix (Arize)** | Embeddings Visualization | Anomaly detection, drift monitoring |

---

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────────┐
│                    12-Factor Agent Evaluation Stack                       │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────────┐ │
│  │                        AISMM Agents                                  │ │
│  │   ┌──────────┐    ┌──────────────┐    ┌────────────────────┐       │ │
│  │   │ Content  │    │  Scheduling  │    │     Analytics      │       │ │
│  │   │  Agent   │    │    Agent     │    │       Agent        │       │ │
│  │   └────┬─────┘    └──────┬───────┘    └─────────┬──────────┘       │ │
│  │        │                  │                      │                  │ │
│  │        └──────────────────┴──────────────────────┘                  │ │
│  │                           │                                          │ │
│  │                    OpenTelemetry                                     │ │
│  │                     Instrumentation                                  │ │
│  └───────────────────────────┬─────────────────────────────────────────┘ │
│                              │                                            │
│  ┌───────────────────────────┴────────────────────────────────────────┐  │
│  │                    Evaluation Layer                                 │  │
│  │                                                                      │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌──────────┐  ┌─────────────┐   │  │
│  │  │  Langfuse   │  │    RAGAS    │  │ TruLens  │  │   Phoenix   │   │  │
│  │  │             │  │             │  │          │  │   (Arize)   │   │  │
│  │  │ • Tracing   │  │ • Retrieval │  │ • Faith- │  │ • Embeddings│   │  │
│  │  │ • Prompts   │  │   metrics   │  │   fulness│  │   viz       │   │  │
│  │  │ • Costs     │  │ • Context   │  │ • Hallu- │  │ • Anomaly   │   │  │
│  │  │ • Sessions  │  │   scoring   │  │   cination│  │   detection │   │  │
│  │  │ • A/B tests │  │ • Automated │  │ • Ground-│  │ • Drift     │   │  │
│  │  │             │  │   eval      │  │   edness │  │   monitoring│   │  │
│  │  └─────────────┘  └─────────────┘  └──────────┘  └─────────────┘   │  │
│  │                                                                      │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────────┐ │
│  │                    Dashboards & Alerts                                │ │
│  │   • Langfuse Dashboard (experiments, costs, traces)                   │ │
│  │   • Phoenix UI (embeddings, anomalies)                                │ │
│  │   • Custom Alerting (Slack, PagerDuty)                                │ │
│  └──────────────────────────────────────────────────────────────────────┘ │
│                                                                           │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 1. Langfuse - Telemetry & Experiment Dashboard

### Purpose
- **Tracing**: End-to-end visibility into LLM calls and agent workflows
- **Prompt Management**: Version control for prompts with A/B testing
- **Cost Tracking**: Monitor LLM API costs per user/session
- **Experiment Dashboard**: Compare model performance across versions

### Integration

```python
from langfuse import Langfuse
from langfuse.callback import CallbackHandler

# Initialize Langfuse
langfuse = Langfuse(
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
)

# Create callback handler for LangGraph
langfuse_handler = CallbackHandler()

# Use with LangGraph agents
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(
    model="anthropic:claude-sonnet-4-20250514",
    tools=[...],
    callbacks=[langfuse_handler]  # Add tracing
)

# Or use the decorator pattern
from langfuse.decorators import observe

@observe()
def generate_content(topic: str, platform: str):
    """Generate social media content with full tracing."""
    return agent.invoke({
        "messages": [{"role": "user", "content": f"Create {platform} post about {topic}"}]
    })
```

### Key Metrics Tracked
- Token usage per request
- Latency distributions
- Success/failure rates
- Cost per user session
- Prompt version performance

---

## 2. RAGAS - Retrieval Scoring Baseline

### Purpose
- **Retrieval Evaluation**: Score RAG pipeline quality without ground truth
- **Component Metrics**: Evaluate retrieval and generation separately
- **Automated Testing**: CI/CD integration for regression detection

### Metrics

| Metric | Description | Range |
|--------|-------------|-------|
| **Context Precision** | Relevant chunks in top positions | 0-1 |
| **Context Recall** | All relevant info retrieved | 0-1 |
| **Faithfulness** | Response grounded in context | 0-1 |
| **Answer Relevancy** | Response addresses the question | 0-1 |
| **Factual Correctness** | Response accuracy vs reference | 0-1 |

### Integration

```python
from ragas import evaluate
from ragas.metrics import (
    LLMContextRecall,
    Faithfulness, 
    FactualCorrectness,
    ResponseRelevancy
)
from ragas import EvaluationDataset
from ragas.llms import LangchainLLMWrapper

# Prepare evaluation dataset
evaluation_data = []
for query in test_queries:
    # Run through our RAG pipeline
    retrieved_docs = retrieve_relevant_content(query)
    response = generate_response(query, retrieved_docs)
    
    evaluation_data.append({
        "user_input": query,
        "retrieved_contexts": retrieved_docs,
        "response": response,
        "reference": expected_responses.get(query)  # Optional
    })

dataset = EvaluationDataset.from_list(evaluation_data)

# Run evaluation
evaluator_llm = LangchainLLMWrapper(ChatOpenAI(model="gpt-4o"))

results = evaluate(
    dataset=dataset,
    metrics=[
        LLMContextRecall(),
        Faithfulness(),
        FactualCorrectness(),
        ResponseRelevancy()
    ],
    llm=evaluator_llm
)

print(f"Context Recall: {results['context_recall']:.2f}")
print(f"Faithfulness: {results['faithfulness']:.2f}")
print(f"Factual Correctness: {results['factual_correctness']:.2f}")
```

### Use Cases for AISMM
- Evaluate content knowledge retrieval
- Score analytics query accuracy
- Benchmark scheduling recommendations
- Regression testing in CI/CD

---

## 3. TruLens - Faithfulness & Hallucination Detection

### Purpose
- **Feedback Functions**: Programmable evaluation criteria
- **Hallucination Detection**: Identify ungrounded claims
- **Groundedness Scoring**: Verify response-context alignment
- **Real-time Evaluation**: Score responses during production

### Feedback Functions

```python
from trulens.core import TruSession, Feedback
from trulens.providers.openai import OpenAI as TruLensOpenAI
from trulens.apps.custom import TruCustomApp

# Initialize TruLens
session = TruSession()
provider = TruLensOpenAI(model_engine="gpt-4o")

# Define feedback functions
f_groundedness = Feedback(
    provider.groundedness_measure_with_cot_reasons,
    name="Groundedness"
).on_input_output()

f_relevance = Feedback(
    provider.relevance,
    name="Answer Relevance"
).on_input_output()

f_coherence = Feedback(
    provider.coherence_with_cot_reasons,
    name="Coherence"
).on_output()

f_harmfulness = Feedback(
    provider.harmfulness,
    name="Harmfulness"
).on_output()

# Wrap our agent with TruLens
class ContentGenerationApp:
    def generate(self, topic: str, platform: str) -> str:
        return content_agent.invoke({
            "messages": [{"role": "user", "content": f"Create {platform} post: {topic}"}]
        })["messages"][-1].content

app = ContentGenerationApp()

tru_app = TruCustomApp(
    app=app,
    app_id="content_generation_v1",
    feedbacks=[f_groundedness, f_relevance, f_coherence, f_harmfulness]
)

# Run with evaluation
with tru_app:
    response = app.generate("product launch", "twitter")
```

### Hallucination Detection Pipeline

```python
from trulens.feedback.groundedness import Groundedness

groundedness = Groundedness(groundedness_provider=provider)

# Check if response is grounded in sources
def check_hallucination(response: str, sources: list[str]) -> dict:
    """Detect potential hallucinations in generated content."""
    
    # Get groundedness score
    score = groundedness.groundedness_measure(
        source="\n".join(sources),
        statement=response
    )
    
    return {
        "groundedness_score": score,
        "is_hallucinated": score < 0.7,
        "confidence": "high" if score > 0.9 or score < 0.3 else "medium"
    }
```

---

## 4. Phoenix (Arize) - Embeddings & Anomaly Detection

### Purpose
- **Embeddings Visualization**: UMAP/t-SNE projections for content clusters
- **Anomaly Detection**: Identify outlier queries and responses
- **Drift Monitoring**: Track distribution shifts over time
- **Performance Analysis**: Debug retrieval and generation issues

### Integration

```python
import phoenix as px
from phoenix.otel import register
from openinference.instrumentation.langchain import LangChainInstrumentor

# Launch Phoenix (self-hosted or cloud)
session = px.launch_app()

# Register OpenTelemetry tracer
tracer_provider = register(
    project_name="aismm-social-media-manager",
    endpoint="http://localhost:6006/v1/traces"  # Phoenix endpoint
)

# Instrument LangChain/LangGraph
LangChainInstrumentor().instrument(tracer_provider=tracer_provider)

# Now all LangGraph calls are automatically traced to Phoenix
agent = create_react_agent(
    model="anthropic:claude-sonnet-4-20250514",
    tools=[content_tools, scheduling_tools]
)

# Traces will appear in Phoenix UI automatically
result = agent.invoke({"messages": [...]})
```

### Embeddings Analysis

```python
import phoenix as px
import pandas as pd
from phoenix.evals import OpenAIModel, llm_classify

# Load embeddings for analysis
query_embeddings = get_query_embeddings()
response_embeddings = get_response_embeddings()

# Create Phoenix dataset
ds = px.Inferences(
    dataframe=pd.DataFrame({
        "query": queries,
        "response": responses,
        "query_embedding": query_embeddings,
        "response_embedding": response_embeddings,
        "label": labels  # Optional: for supervised analysis
    }),
    schema=px.Schema(
        prompt_column_names=px.EmbeddingColumnNames(
            vector_column_name="query_embedding",
            raw_data_column_name="query"
        ),
        response_column_names=px.EmbeddingColumnNames(
            vector_column_name="response_embedding",
            raw_data_column_name="response"
        )
    )
)

# Launch with dataset
session = px.launch_app(primary=ds)

# Access embeddings visualization at http://localhost:6006
```

### Anomaly Detection

```python
from phoenix.evals import run_evals
from phoenix.evals.models import OpenAIModel

# Define anomaly detection evaluators
model = OpenAIModel(model="gpt-4o")

# Detect anomalous responses
anomaly_results = run_evals(
    dataframe=responses_df,
    evaluators=[
        {
            "name": "toxicity",
            "type": "llm_classify",
            "model": model,
            "template": "Is this response potentially harmful or toxic? {response}"
        },
        {
            "name": "off_topic",
            "type": "llm_classify", 
            "model": model,
            "template": "Is this response off-topic for social media management? {response}"
        }
    ]
)
```

---

## Unified Evaluation Pipeline

### Combined Integration

```python
# evaluation/pipeline.py
from dataclasses import dataclass
from typing import Optional
import asyncio

@dataclass
class EvaluationResult:
    langfuse_trace_id: str
    ragas_scores: dict
    trulens_feedback: dict
    phoenix_anomalies: list

class UnifiedEvaluationPipeline:
    """Combined evaluation using all four tools."""
    
    def __init__(self):
        self.langfuse = Langfuse()
        self.ragas_evaluator = LangchainLLMWrapper(ChatOpenAI())
        self.trulens_provider = TruLensOpenAI()
        self.phoenix_session = px.launch_app()
    
    async def evaluate(
        self,
        query: str,
        response: str,
        contexts: list[str],
        reference: Optional[str] = None
    ) -> EvaluationResult:
        """Run full evaluation stack on a single interaction."""
        
        # 1. Langfuse: Log trace
        trace = self.langfuse.trace(
            name="evaluation",
            input={"query": query, "contexts": contexts},
            output={"response": response}
        )
        
        # 2. RAGAS: Retrieval scoring
        ragas_scores = await self._run_ragas(query, response, contexts, reference)
        
        # 3. TruLens: Faithfulness & hallucination
        trulens_feedback = await self._run_trulens(query, response, contexts)
        
        # 4. Phoenix: Anomaly detection
        phoenix_anomalies = await self._check_anomalies(query, response)
        
        # Log aggregated scores to Langfuse
        trace.score(name="faithfulness", value=ragas_scores["faithfulness"])
        trace.score(name="groundedness", value=trulens_feedback["groundedness"])
        
        return EvaluationResult(
            langfuse_trace_id=trace.id,
            ragas_scores=ragas_scores,
            trulens_feedback=trulens_feedback,
            phoenix_anomalies=phoenix_anomalies
        )
    
    async def _run_ragas(self, query, response, contexts, reference):
        from ragas import evaluate
        from ragas.metrics import Faithfulness, ResponseRelevancy
        
        dataset = EvaluationDataset.from_list([{
            "user_input": query,
            "retrieved_contexts": contexts,
            "response": response,
            "reference": reference
        }])
        
        results = evaluate(
            dataset=dataset,
            metrics=[Faithfulness(), ResponseRelevancy()],
            llm=self.ragas_evaluator
        )
        return dict(results)
    
    async def _run_trulens(self, query, response, contexts):
        groundedness = self.trulens_provider.groundedness_measure_with_cot_reasons(
            source="\n".join(contexts),
            statement=response
        )
        return {"groundedness": groundedness}
    
    async def _check_anomalies(self, query, response):
        # Phoenix anomaly detection
        return []  # Implement based on your anomaly criteria
```

---

## Environment Configuration

Add to `.env`:

```bash
# ========================
# Evaluation Stack Config
# ========================

# Langfuse
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com

# Phoenix (Arize)
PHOENIX_HOST=http://localhost:6006
PHOENIX_PROJECT_NAME=aismm

# TruLens
TRULENS_BACKEND=sqlite
TRULENS_DATABASE_URL=sqlite:///trulens.db

# RAGAS (uses same LLM provider)
RAGAS_EVALUATOR_MODEL=gpt-4o
```

---

## Deployment

### Docker Compose Addition

```yaml
services:
  # ... existing services ...
  
  phoenix:
    image: arizephoenix/phoenix:latest
    ports:
      - "6006:6006"
    environment:
      - PHOENIX_WORKING_DIR=/mnt/data
    volumes:
      - phoenix_data:/mnt/data

  langfuse:
    image: langfuse/langfuse:latest
    ports:
      - "3001:3000"
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/langfuse
      - NEXTAUTH_SECRET=${NEXTAUTH_SECRET}
      - SALT=${LANGFUSE_SALT}
    depends_on:
      - db

volumes:
  phoenix_data:
```

---

## Monitoring Dashboards

### Key Metrics to Track

| Category | Metric | Alert Threshold |
|----------|--------|-----------------|
| **Quality** | Faithfulness Score | < 0.7 |
| **Quality** | Groundedness | < 0.8 |
| **Performance** | Latency P99 | > 5s |
| **Cost** | Daily Token Usage | > budget |
| **Anomaly** | Hallucination Rate | > 5% |
| **Drift** | Embedding Distribution Shift | > 2 std |

### Alert Configuration

```python
# alerts/config.py
EVALUATION_ALERTS = {
    "low_faithfulness": {
        "metric": "faithfulness",
        "threshold": 0.7,
        "operator": "lt",
        "channel": "slack",
        "severity": "warning"
    },
    "high_hallucination": {
        "metric": "hallucination_rate",
        "threshold": 0.05,
        "operator": "gt",
        "channel": "pagerduty",
        "severity": "critical"
    }
}
```

---

## Next Steps

1. Install evaluation dependencies
2. Configure environment variables
3. Set up Phoenix and Langfuse services
4. Integrate evaluation into agent workflows
5. Create monitoring dashboards
6. Set up alerting rules

