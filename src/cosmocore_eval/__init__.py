"""CosmoCore Eval: LLM & AI Agent Evaluation, Entropy Stress-Testing, and Security Toolkit."""

__version__ = "1.0.0"

from .models import EvalCase, CaseResult, SuiteReport, BenchmarkReport
from .runner import run_benchmark
from .reporter import render_html_report

__all__ = [
    "__version__",
    "EvalCase",
    "CaseResult",
    "SuiteReport",
    "BenchmarkReport",
    "run_benchmark",
    "render_html_report",
]
