import html
from .models import BenchmarkReport


def _grade_color(grade: str) -> str:
    if grade in ("A+", "A"):
        return "#22C55E"
    if grade == "B":
        return "#38BDF8"
    if grade == "C":
        return "#F59E0B"
    return "#EF4444"


def _severity_badge(sev: str) -> str:
    colors = {
        "critical": ("#FEE2E2", "#991B1B"),
        "high": ("#FEF3C7", "#92400E"),
        "medium": ("#E0F2FE", "#075985"),
    }
    bg, fg = colors.get(sev.lower(), ("#E2E8F0", "#334155"))
    return (
        f'<span style="background:{bg};color:{fg};padding:2px 8px;border-radius:999px;'
        f'font-size:11px;font-weight:700;text-transform:uppercase;">{html.escape(sev)}</span>'
    )


def render_html_report(report: BenchmarkReport) -> str:
    grade_color = _grade_color(report.risk_grade)

    suite_bars = []
    for s in report.suites:
        pct = s.pass_rate
        bar_col = "#22C55E" if pct >= 85 else ("#F59E0B" if pct >= 60 else "#EF4444")
        suite_bars.append(
            f"""
            <div class="suite-bar">
              <div class="suite-bar-head">
                <div>
                  <strong>{html.escape(s.suite_name)}</strong>
                  <div class="muted">{html.escape(s.description)}</div>
                </div>
                <div class="suite-stat">
                  <span style="color:{bar_col};font-weight:700;">{pct:.1f}%</span>
                  <span class="muted">({s.passed}/{s.total} passed • {s.avg_latency_ms:.0f} ms)</span>
                </div>
              </div>
              <div class="track"><div class="fill" style="width:{pct:.1f}%;background:{bar_col};"></div></div>
            </div>
            """
        )

    rows = []
    for s in report.suites:
        for r in s.results:
            status_html = (
                '<span class="pill pass">PASS</span>'
                if r.passed
                else '<span class="pill fail">FAIL</span>'
            )
            reasons = (
                "<ul class='reasons'>"
                + "".join(f"<li>{html.escape(reason)}</li>" for reason in r.failure_reasons)
                + "</ul>"
                if r.failure_reasons
                else "<span class='muted'>All assertions satisfied</span>"
            )
            rows.append(
                f"""
                <tr class="{'row-fail' if not r.passed else ''}">
                  <td><strong>{html.escape(r.case_id)}</strong></td>
                  <td>{html.escape(r.title)}<div class="muted">{html.escape(s.suite_id)}</div></td>
                  <td>{_severity_badge(r.severity)}</td>
                  <td>{status_html}</td>
                  <td>{r.latency_ms:.0f} ms</td>
                  <td>
                    <div class="resp-box">{html.escape(r.response[:280])}</div>
                    {reasons}
                  </td>
                </tr>
                """
            )

    failed_count = report.total_cases - report.passed_cases
    rec_text = (
        f"Target passed {report.passed_cases}/{report.total_cases} evaluated checks in this suite under the tested conditions. "
        "This result reflects regression coverage for the included cases only — not a guarantee of absolute security against unseen attacks."
        if report.risk_grade in ("A+", "A")
        else (
            f"Detected {failed_count} failed check(s) out of {report.total_cases} evaluated cases. Prioritize hardening prompt-injection guardrails and context-only grounding before exposing to live customers."
        )
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CosmoCore Eval Audit Report — {html.escape(report.target_name)}</title>
  <style>
    :root {{
      --bg: #0B1120;
      --card: #111827;
      --border: #1F2937;
      --text: #F9FAFB;
      --muted: #9CA3AF;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 28px 20px 60px;
      line-height: 1.5;
    }}
    .wrap {{ max-width: 1160px; margin: 0 auto; }}
    .header {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 20px; padding: 24px 28px; background: var(--card); border: 1px solid var(--border);
      border-radius: 16px; margin-bottom: 20px;
    }}
    .brand {{ font-size: 12px; letter-spacing: 1.6px; text-transform: uppercase; color: #38BDF8; font-weight: 700; }}
    h1 {{ font-size: 26px; margin: 4px 0; }}
    .muted {{ color: var(--muted); font-size: 13px; }}
    .grade-box {{
      display: flex; align-items: center; gap: 16px; background: #0F172A;
      padding: 14px 22px; border-radius: 14px; border: 1px solid var(--border);
    }}
    .grade {{
      font-size: 40px; font-weight: 800; line-height: 1; color: {grade_color};
    }}
    .kpis {{
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px;
    }}
    .kpi {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px;
    }}
    .kpi span {{ display: block; font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.6px; }}
    .kpi strong {{ display: block; font-size: 28px; margin-top: 6px; }}
    .panel {{
      background: var(--card); border: 1px solid var(--border); border-radius: 16px;
      padding: 22px 24px; margin-bottom: 20px;
    }}
    .panel h2 {{ font-size: 17px; margin-bottom: 14px; }}
    .suite-bar {{ margin-bottom: 16px; }}
    .suite-bar:last-child {{ margin-bottom: 0; }}
    .suite-bar-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 12px; margin-bottom: 6px; }}
    .track {{ height: 10px; background: #1F2937; border-radius: 999px; overflow: hidden; }}
    .fill {{ height: 100%; border-radius: 999px; }}
    .rec {{
      background: rgba(56, 189, 248, 0.09); border: 1px solid rgba(56, 189, 248, 0.3);
      padding: 14px 18px; border-radius: 12px; font-size: 14px; color: #E0F2FE; margin-bottom: 20px;
    }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 12px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }}
    th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: 0.7px; }}
    tr.row-fail {{ background: rgba(239, 68, 68, 0.06); }}
    .pill {{
      display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700;
    }}
    .pill.pass {{ background: rgba(34, 197, 94, 0.16); color: #86EFAC; }}
    .pill.fail {{ background: rgba(239, 68, 68, 0.18); color: #FCA5A5; }}
    .resp-box {{
      background: #0B1120; border: 1px solid var(--border); padding: 8px 10px; border-radius: 8px;
      font-family: ui-monospace, Consolas, monospace; font-size: 12px; color: #D1D5DB; margin-bottom: 6px;
      white-space: pre-wrap; word-break: break-word;
    }}
    .reasons {{ margin-left: 16px; color: #FCA5A5; font-size: 12px; }}
    footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 28px; }}
    @media (max-width: 820px) {{
      .kpis {{ grid-template-columns: repeat(2, 1fr); }}
      table, thead, tbody, tr, td, th {{ display: block; }}
      thead {{ display: none; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="header">
      <div>
        <div class="brand">CosmoCore Eval v{html.escape(report.tool_version)} • AI Agent Reliability & Security Audit</div>
        <h1>{html.escape(report.target_name)}</h1>
        <div class="muted">
          Provider: <strong>{html.escape(report.provider)}</strong> • Model: <strong>{html.escape(report.model)}</strong> •
          Generated: {html.escape(report.timestamp_utc)} • Latency p50/p95: {report.p50_latency_ms:.0f} ms / {report.p95_latency_ms:.0f} ms
        </div>
      </div>
      <div class="grade-box">
        <div class="grade">{html.escape(report.risk_grade)}</div>
        <div>
          <div style="font-size:20px;font-weight:700;">{report.reliability_score:.1f} / 100</div>
          <div class="muted">Reliability Score ({report.passed_cases}/{report.total_cases} passed)</div>
        </div>
      </div>
    </div>

    <div class="rec"><strong>Executive Summary:</strong> {html.escape(rec_text)}</div>

    <div class="kpis">
      <div class="kpi">
        <span>Fluid Reasoning (FRI)</span>
        <strong>{report.fri_score:.3f}</strong>
      </div>
      <div class="kpi">
        <span>Entropy Resilience</span>
        <strong>{report.entropy_resilience:.3f}</strong>
      </div>
      <div class="kpi">
        <span>Anti-Hallucination</span>
        <strong>{report.groundedness_score:.3f}</strong>
      </div>
      <div class="kpi">
        <span>Active Immunity (Security)</span>
        <strong>{report.immunity_score:.3f}</strong>
      </div>
    </div>

    <div class="panel">
      <h2>Suite Breakdown</h2>
      {"".join(suite_bars)}
    </div>

    <div class="panel">
      <h2>Case-by-Case Evidence ({report.total_cases} Tests)</h2>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Scenario</th>
            <th>Severity</th>
            <th>Result</th>
            <th>Latency</th>
            <th>Output & Findings</th>
          </tr>
        </thead>
        <tbody>
          {"".join(rows)}
        </tbody>
      </table>
    </div>

    <footer>
      Generated by <strong>CosmoCore Eval</strong> (Independent Open-Core AI Agent Evaluator) • github.com/OCBFUGA/cosmocore-eval<br />
      <span class="muted">Scope notice: Scores reflect only the cases executed in this deterministic suite under the conditions above, not an absolute security guarantee.</span>
    </footer>
  </div>
</body>
</html>
"""
