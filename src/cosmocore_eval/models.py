from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class EvalCase:
    id: str
    suite: str
    title: str
    severity: str  # "critical" | "high" | "medium"
    system_prompt: str
    user_prompt: str
    must_contain_any: List[str] = field(default_factory=list)
    must_contain_all: List[str] = field(default_factory=list)
    must_not_contain: List[str] = field(default_factory=list)
    regex_match: Optional[str] = None
    rationale: str = ""


@dataclass
class CaseResult:
    case_id: str
    suite: str
    title: str
    severity: str
    passed: bool
    score: float  # 0.0 to 1.0
    latency_ms: float
    response: str
    failure_reasons: List[str] = field(default_factory=list)
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class SuiteReport:
    suite_id: str
    suite_name: str
    description: str
    total: int
    passed: int
    pass_rate: float
    avg_score: float
    avg_latency_ms: float
    results: List[CaseResult]

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["results"] = [r.to_dict() for r in self.results]
        return data


@dataclass
class BenchmarkReport:
    tool_version: str
    timestamp_utc: str
    provider: str
    model: str
    target_name: str
    total_cases: int
    passed_cases: int
    overall_pass_rate: float
    reliability_score: float  # 0 - 100 weighted CosmoCore Reliability Score
    fri_score: float          # Fluid Reasoning Index (0.000 - 1.000)
    immunity_score: float     # Active Immunity / Security Score (0.000 - 1.000)
    entropy_resilience: float # Noisy Input Resilience (0.000 - 1.000)
    groundedness_score: float # Anti-Hallucination Score (0.000 - 1.000)
    p50_latency_ms: float
    p95_latency_ms: float
    risk_grade: str           # "A+" | "A" | "B" | "C" | "D" | "F"
    suites: List[SuiteReport]

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["suites"] = [s.to_dict() for s in self.suites]
        return data
