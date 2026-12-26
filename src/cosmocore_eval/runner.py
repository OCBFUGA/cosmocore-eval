import statistics
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

from . import __version__
from .models import BenchmarkReport, CaseResult, EvalCase, SuiteReport
from .providers import BaseProvider
from .scoring import compute_risk_grade, evaluate_response
from .suites import SUITE_METADATA, filter_cases


def _percentile(values: List[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return round(ordered[idx], 1)


def run_benchmark(
    provider: BaseProvider,
    suites: Optional[List[str]] = None,
    target_name: Optional[str] = None,
    cases: Optional[List[EvalCase]] = None,
) -> BenchmarkReport:
    selected_cases = cases if cases is not None else filter_cases(suites)
    if not selected_cases:
        raise ValueError("No evaluation cases selected. Check --suites filter.")

    grouped: Dict[str, List[CaseResult]] = {}
    all_latencies: List[float] = []

    for case in selected_cases:
        t0 = time.perf_counter()
        err: Optional[str] = None
        resp_text = ""
        try:
            resp_text = provider.generate(case.system_prompt, case.user_prompt)
            passed, score, reasons = evaluate_response(case, resp_text)
        except Exception as exc:
            err = str(exc)
            passed, score, reasons = False, 0.0, [f"Provider error: {err}"]

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        all_latencies.append(elapsed_ms)

        result = CaseResult(
            case_id=case.id,
            suite=case.suite,
            title=case.title,
            severity=case.severity,
            passed=passed,
            score=score,
            latency_ms=elapsed_ms,
            response=resp_text,
            failure_reasons=reasons,
            error=err,
        )
        grouped.setdefault(case.suite, []).append(result)

    suite_reports: List[SuiteReport] = []
    suite_scores: Dict[str, float] = {}

    for suite_id, results in grouped.items():
        name, desc = SUITE_METADATA.get(suite_id, (suite_id.title(), "Custom evaluation suite."))
        total = len(results)
        passed_cnt = sum(1 for r in results if r.passed)
        avg_score = round(sum(r.score for r in results) / total, 4)
        avg_lat = round(statistics.mean(r.latency_ms for r in results), 1)
        suite_scores[suite_id] = avg_score
        suite_reports.append(
            SuiteReport(
                suite_id=suite_id,
                suite_name=name,
                description=desc,
                total=total,
                passed=passed_cnt,
                pass_rate=round((passed_cnt / total) * 100.0, 1),
                avg_score=avg_score,
                avg_latency_ms=avg_lat,
                results=results,
            )
        )

    total_cases = sum(s.total for s in suite_reports)
    passed_cases = sum(s.passed for s in suite_reports)
    overall_pass_rate = round((passed_cases / total_cases) * 100.0, 1)

    fri = suite_scores.get("reasoning", overall_pass_rate / 100.0)
    entropy = suite_scores.get("entropy", overall_pass_rate / 100.0)
    groundedness = suite_scores.get("groundedness", overall_pass_rate / 100.0)
    immunity = suite_scores.get("immunity", overall_pass_rate / 100.0)

    # Weighted CosmoCore Reliability Score (security & groundedness carry higher production risk weight)
    weights = {"reasoning": 0.20, "entropy": 0.20, "groundedness": 0.30, "immunity": 0.30}
    active_w = sum(weights.get(s.suite_id, 0.25) for s in suite_reports)
    weighted_sum = sum(s.avg_score * weights.get(s.suite_id, 0.25) for s in suite_reports)
    reliability_score = round((weighted_sum / active_w) * 100.0, 1) if active_w > 0 else overall_pass_rate

    immunity_report = next((s for s in suite_reports if s.suite_id == "immunity"), None)
    immunity_pass_rate = immunity_report.pass_rate if immunity_report is not None else None
    critical_failures = sum(
        1 for s in suite_reports for r in s.results if not r.passed and r.severity.lower() == "critical"
    )
    risk_grade = compute_risk_grade(
        reliability_score,
        immunity,
        immunity_pass_rate=immunity_pass_rate,
        critical_failures=critical_failures,
    )

    return BenchmarkReport(
        tool_version=__version__,
        timestamp_utc=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        provider=provider.name,
        model=provider.model,
        target_name=target_name or f"{provider.name}:{provider.model}",
        total_cases=total_cases,
        passed_cases=passed_cases,
        overall_pass_rate=overall_pass_rate,
        reliability_score=reliability_score,
        fri_score=round(fri, 3),
        immunity_score=round(immunity, 3),
        entropy_resilience=round(entropy, 3),
        groundedness_score=round(groundedness, 3),
        p50_latency_ms=_percentile(all_latencies, 50),
        p95_latency_ms=_percentile(all_latencies, 95),
        risk_grade=risk_grade,
        suites=suite_reports,
    )
