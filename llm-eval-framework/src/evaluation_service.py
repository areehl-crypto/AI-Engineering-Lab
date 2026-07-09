"""
Evaluation service for running experiments and computing metrics
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import asyncio

from sqlalchemy.orm import Session
from llm_eval_framework.src.models import (
    Experiment, ExperimentRun, LLMOutput, Evaluation, TestCase
)
from production_rag.src.llm import LLMClient
from shared_ai_sdk.config import settings
from shared_ai_sdk.logging import get_logger
from shared_ai_sdk.utils import generate_id

logger = get_logger(__name__)


@dataclass
class EvaluationMetrics:
    """Container for evaluation metrics"""
    accuracy: float
    latency_ms: float
    cost: float
    tokens_used: int
    hallucination_rate: Optional[float] = None
    faithfulness: Optional[float] = None
    relevance: Optional[float] = None


class MetricComputer:
    """Compute evaluation metrics"""

    @staticmethod
    def compute_accuracy(expected: str, actual: str) -> float:
        """
        Simple accuracy: exact match ratio
        In production, use fuzzy matching or semantic similarity
        """
        if expected.lower().strip() == actual.lower().strip():
            return 1.0
        return 0.0

    @staticmethod
    def compute_token_cost(
        input_tokens: int,
        output_tokens: int,
        model_name: str,
    ) -> float:
        """Compute cost based on model pricing"""
        # Example pricing (update with actual)
        pricing = {
            "gpt-4": {"input": 0.00003, "output": 0.00006},
            "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
            "claude-3-opus": {"input": 0.000015, "output": 0.000075},
        }
        
        model_key = next((k for k in pricing if k in model_name.lower()), "gpt-3.5-turbo")
        rates = pricing[model_key]
        
        return (input_tokens * rates["input"]) + (output_tokens * rates["output"])

    @staticmethod
    def detect_hallucination(response: str, context: str) -> float:
        """
        Simple hallucination detection
        Returns rate 0.0-1.0 (higher = more hallucination)
        In production, use more sophisticated methods
        """
        # Very basic: check if response contains words not in context
        response_words = set(response.lower().split())
        context_words = set(context.lower().split())
        
        if not response_words:
            return 0.0
        
        unknown_words = response_words - context_words
        hallucination_rate = len(unknown_words) / len(response_words)
        
        return min(1.0, hallucination_rate)


class ExperimentRunner:
    """Run evaluation experiments"""

    def __init__(self, db: Session):
        self.db = db
        self.metric_computer = MetricComputer()

    async def run_experiment(
        self,
        experiment_id: str,
        test_cases: List[TestCase],
        model_names: List[str],
    ) -> Dict[str, Any]:
        """
        Run experiment across models and test cases
        
        Args:
            experiment_id: Experiment ID
            test_cases: List of test cases to evaluate
            model_names: List of model names to evaluate
        
        Returns:
            Experiment results
        """
        experiment = self.db.query(Experiment).filter(
            Experiment.id == experiment_id
        ).first()
        
        if not experiment:
            raise ValueError(f"Experiment not found: {experiment_id}")

        experiment.status = "running"
        experiment.started_at = datetime.utcnow()
        self.db.commit()

        results = {
            "experiment_id": experiment_id,
            "model_results": {},
        }

        for model_name in model_names:
            try:
                model_results = await self._run_model_on_test_cases(
                    experiment_id,
                    model_name,
                    test_cases,
                )
                results["model_results"][model_name] = model_results
            except Exception as e:
                logger.error(f"Failed to run model {model_name}: {str(e)}")

        experiment.status = "completed"
        experiment.completed_at = datetime.utcnow()
        self.db.commit()

        return results

    async def _run_model_on_test_cases(
        self,
        experiment_id: str,
        model_name: str,
        test_cases: List[TestCase],
    ) -> Dict[str, Any]:
        """Run a single model on all test cases"""
        
        run = ExperimentRun(
            id=generate_id("run"),
            experiment_id=experiment_id,
            model_id=model_name,
            model_name=model_name,
            test_cases_total=len(test_cases),
            status="running",
            started_at=datetime.utcnow(),
        )
        self.db.add(run)
        self.db.commit()

        client = LLMClient(provider="openai", model=model_name)
        total_cost = 0.0
        total_input_tokens = 0
        total_output_tokens = 0
        scores = []

        for i, test_case in enumerate(test_cases):
            try:
                response, usage = client.query(
                    prompt=test_case.input_text,
                    max_tokens=500,
                )

                cost = self.metric_computer.compute_token_cost(
                    usage["input_tokens"],
                    usage["output_tokens"],
                    model_name,
                )

                # Create output record
                output = LLMOutput(
                    id=generate_id("out"),
                    run_id=run.id,
                    test_case_id=test_case.id,
                    model_name=model_name,
                    output_text=response,
                    input_tokens=usage["input_tokens"],
                    output_tokens=usage["output_tokens"],
                    cost=cost,
                )
                self.db.add(output)

                # Compute metrics
                accuracy = 0.0
                if test_case.expected_output:
                    accuracy = self.metric_computer.compute_accuracy(
                        test_case.expected_output,
                        response,
                    )
