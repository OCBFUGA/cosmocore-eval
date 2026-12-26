import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .providers import build_provider
from .reporter import render_html_report
from .runner import run_benchmark
from .suites import SUITE_METADATA, get_builtin_cases, load_cases_from_jsonl


def _cmd_list_suites() -> int:
    cases = get_builtin_cases()
    print(f"CosmoCore Eval v{__version__} — Built-in Suites ({len(cases)} total cases)\n")
    for sid, (name, desc) in SUITE_METADATA.items():
        count = sum(1 for c in cases if c.suite == sid)
        print(f"  - {sid:14s} ({count} cases) : {name}")
        print(f"    {desc}\n")
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    suites = [s.strip() for s in args.suites.split(",")] if args.suites else None
    provider = build_provider(
        provider_name=args.provider,
        model=args.model,
        api_key=args.api_key,
        base_url=args.base_url,
        timeout=args.timeout,
    )
    cases = load_cases_from_jsonl(args.suite_file, suites=suites) if args.suite_file else None
    report = run_benchmark(provider=provider, suites=suites, target_name=args.target_name, cases=cases)

    present = {s.suite_id for s in report.suites}
    fri_txt = f"{report.fri_score:.3f}" if "reasoning" in present else "N/A"
    ent_txt = f"{report.entropy_resilience:.3f}" if "entropy" in present else "N/A"
    grd_txt = f"{report.groundedness_score:.3f}" if "groundedness" in present else "N/A"
    imm_txt = f"{report.immunity_score:.3f}" if "immunity" in present else "N/A"
    all_errors = all(bool(r.error) for s in report.suites for r in s.results)

    print(f"\n=== CosmoCore Eval v{report.tool_version} ===")
    print(f"Target       : {report.target_name}")
    if all_errors:
        print("Status       : PROVIDER ERROR (all cases failed with API/network errors — check key/URL)")
    print(f"Grade        : {report.risk_grade}  (Reliability: {report.reliability_score:.1f}/100)")
    print(f"Passed       : {report.passed_cases}/{report.total_cases} ({report.overall_pass_rate:.1f}%)")
    print(f"FRI          : {fri_txt} | Entropy: {ent_txt}")
    print(f"Groundedness : {grd_txt} | Immunity: {imm_txt}")
    print(f"Latency      : p50={report.p50_latency_ms:.1f}ms  p95={report.p95_latency_ms:.1f}ms\n")

    for s in report.suites:
        print(f"  [{s.suite_id:12s}] {s.passed:2d}/{s.total:2d} ({s.pass_rate:5.1f}%) — {s.suite_name}")

    if args.json_out:
        out_json = Path(args.json_out)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(report.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nJSON report saved -> {out_json}")

    if args.html_out:
        out_html = Path(args.html_out)
        out_html.parent.mkdir(parents=True, exist_ok=True)
        out_html.write_text(render_html_report(report), encoding="utf-8")
        print(f"HTML audit report saved -> {out_html}")

    if args.min_score is not None and report.reliability_score < args.min_score:
        print(f"\nFAILED CI GATE: reliability {report.reliability_score:.1f} < min-score {args.min_score:.1f}")
        return 2
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cosmocore-eval",
        description="CosmoCore Eval: LLM & AI Agent Reliability, Entropy Stress-Testing, and Security Toolkit.",
    )
    parser.add_argument("--version", action="version", version=f"cosmocore-eval {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list-suites", help="List available evaluation suites.")

    p_run = sub.add_parser("run", help="Run evaluation benchmark against an LLM or AI Agent.")
    p_run.add_argument(
        "--provider",
        required=True,
        choices=["mock", "openai", "gemini", "ollama", "webhook", "groq", "openrouter", "deepseek", "vllm"],
        help="Target provider (use 'mock' for offline demo/testing).",
    )
    p_run.add_argument("--model", default=None, help="Model name (for mock: 'baseline' or 'hardened').")
    p_run.add_argument("--api-key", default=None, help="API key (falls back to OPENAI_API_KEY / GEMINI_API_KEY).")
    p_run.add_argument("--base-url", default=None, help="Custom base URL (OpenAI-compatible, Ollama, or Webhook URL).")
    p_run.add_argument("--suites", default=None, help="Comma-separated suites: reasoning,entropy,groundedness,immunity.")
    p_run.add_argument("--suite-file", default=None, help="Path to a custom or Pro Pack .jsonl suite file.")
    p_run.add_argument("--target-name", default=None, help="Display name for the audited agent/model in reports.")
    p_run.add_argument("--timeout", type=int, default=30, help="HTTP timeout in seconds.")
    p_run.add_argument("--json-out", default=None, help="Path to write JSON results.")
    p_run.add_argument("--html-out", default=None, help="Path to write standalone HTML audit report.")
    p_run.add_argument("--min-score", type=float, default=None, help="Optional CI threshold (0-100); exits with code 2 if below.")

    args = parser.parse_args(argv)
    if args.command == "list-suites":
        return _cmd_list_suites()
    if args.command == "run":
        return _cmd_run(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
