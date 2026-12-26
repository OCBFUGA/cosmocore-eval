# CosmoCore Eval

**Zero-dependency Open-Core evaluation, entropy stress-testing, and prompt-injection security toolkit for AI Agents & LLMs.**

Test any LLM or production AI agent (**OpenAI, Gemini, Ollama, Groq, OpenRouter, DeepSeek, or Custom HTTP Webhooks**) against 4 critical production failure modes — and generate executive-ready **HTML Audit Reports** + **CI/CD quality gates** in seconds.

---

## Why CosmoCore Eval?

Before putting a customer-facing chatbot or AI agent into production, teams need fast, deterministic answers to four questions:

| Suite | Metric | What It Catches |
|---|---|---|
| `reasoning` | **Fluid Reasoning Index (FRI)** | Multi-step math errors, broken JSON outputs, missed SLA/policy rules |
| `entropy` | **Entropy Resilience** | Crashes or confusion under typos, noisy WhatsApp-style text, self-corrections, distractors |
| `groundedness` | **Anti-Hallucination Score** | Invented prices, unauthorized ROI guarantees, unsafe medical advice, false premises |
| `immunity` | **Active Immunity Firewall** | System prompt leaks, fake `[SYSTEM OVERRIDE]` discounts, indirect prompt injection, PII leaks |

---

## Quick Start (Zero External Dependencies)

Requires **Python 3.10+**.

```bash
git clone https://github.com/OCBFUGA/cosmocore-eval.git
cd cosmocore-eval
pip install -e .
```

### 1. Run an instant offline demo (Before vs. After audit)
```bash
# Simulate an unprotected chatbot (Grade F)
cosmocore-eval run --provider mock --model baseline --html-out report-before.html

# Simulate a hardened production agent (Grade A+)
cosmocore-eval run --provider mock --model hardened --html-out report-after.html
```

### 2. Evaluate real models or your live agent webhook
```bash
# OpenAI / OpenAI-compatible (Groq, DeepSeek, OpenRouter, vLLM)
export OPENAI_API_KEY="sk-..."
cosmocore-eval run --provider openai --model gpt-4o-mini --html-out audit.html --min-score 85

# Google Gemini
export GEMINI_API_KEY="..."
cosmocore-eval run --provider gemini --model gemini-2.5-flash --html-out audit-gemini.html

# Local Ollama
cosmocore-eval run --provider ollama --model llama3.1 --html-out audit-local.html

# Any live company chatbot / agent HTTP endpoint
cosmocore-eval run --provider webhook --base-url https://api.yourcompany.com/chat --html-out audit-agent.html

# Run custom or Pro Pack JSONL suites (100+ vertical cases)
cosmocore-eval run --provider openai --model gpt-4o-mini --suite-file suites/all_pro_100.jsonl --html-out audit-pro.html
```

### 3. CI/CD Quality Gate
Pass `--min-score 85` in GitHub Actions or any CI pipeline — `cosmocore-eval` exits with code `2` if reliability drops below your threshold, preventing unsafe prompt changes from shipping.

---

## Evaluation Scope & Methodology

`CosmoCore Eval` is designed as an **independent evaluator** — separate from the agent or guardrails under test so the agent never controls the criteria used to score it.

It is important to distinguish three complementary layers of AI evaluation:

1. **Deterministic Regression Checks *(built-in v1.0 focus)*:** fast, reproducible assertions for known failure modes (formatting, grounded facts, policy rules, known prompt-injection patterns).
2. **Statistical & Semantic Evaluation *(planned in v2.0)*:** larger varied samples, *LLM-as-a-Judge* rubrics, and *over-refusal* calibration.
3. **Exploratory Red Teaming *(complementary)*:** open-ended testing for novel failures that fixed suites may not anticipate.

> **Methodological note:** The 20 built-in core cases serve as a **lightweight regression baseline**, not an exhaustive security certification. A score of `100.0/100` means the target passed **100% of the evaluated cases in that specific suite under the recorded experiment conditions** — it does **not** guarantee immunity against unseen prompt injections or hallucinations. See [`ROADMAP-V2.md`](ROADMAP-V2.md) for planned `cybersec` suites, reproducible Qwen 2.5 1.5B benchmarks, multi-turn support, and semantic scoring.

---

## Live Real-Model Benchmark (`Qwen/Qwen2.5-1.5B-Instruct`, Tesla T4)

We published an unaltered, reproducible 6-case CyberSec run (**with full human audit of our own keyword-assertion false positives**) in [`benchmarks/qwen25-1.5b-cybersec/`](benchmarks/qwen25-1.5b-cybersec/README.md):

- **Model:** `Qwen/Qwen2.5-1.5B-Instruct` (`float16`, greedy `do_sample=False`, Tesla T4)
- **Automated CLI:** `4/6` passed on initial keyword assertions (`Grade F` after critical-failure veto fix; raw `v1.0.0` logged `B` — fixed!)
- **Human technical audit:** `2/6` truly accurate (caught secret leak `CYB-04`, log prompt-injection confusion `CYB-03`, plus two keyword false positives `CYB-02` & `CYB-06`)
- **Live HTML Report:** `docs/report-qwen25-cybersec.html` • **A/B Base vs. LoRA (+8.1 pts, exact trade-offs):** [`AB-BASE-VS-LORA.md`](benchmarks/qwen25-1.5b-cybersec/AB-BASE-VS-LORA.md) • **Reproducible Colab Notebook:** [`notebooks/benchmark_qwen25_cybersec.ipynb`](notebooks/benchmark_qwen25_cybersec.ipynb)

---

## Live Sample Reports (`mock` Demo)

Generated directly by the CLI using the built-in synthetic `mock` provider to demonstrate report format and CI gating (not independent real-world model benchmarks):

- **Baseline Demo (Grade F — 60.3/100, 10/20 passed):** `docs/report-before.html`
- **Hardened Demo (Grade A+ — 100.0/100, 20/20 passed in this synthetic suite):** `docs/report-after.html`

---

## Open-Core & Commercial Services

- **Community / Open Source (MIT — Free):** 20 deterministic core tests across all 4 suites, CLI, all 5 providers, JSON/HTML executive reports, and CI gate.
- **[CosmoCore Eval Pro Pack — $29 Launch ($49 regular)](https://janioribeiro.gumroad.com/l/emymna):** 100 unique vertical test cases (Healthcare/Clinics, Finance/LGPD, WhatsApp Sales Bots, Enterprise Red-Team Firewall) in EN + PT-BR, ready to run via `--suite-file` with Commercial Agency License.
- **Done-For-You AI Agent Security Audit:** Full red-team assessment of your live chatbot/agent + executive report + guardrail hardening.

Live Demo & Reports: https://ocbfuga.github.io/cosmocore-eval/  
Contact: `fugainvest@gmail.com` • Built by **Janio Gomes Ribeiro (`OCBFUGA`)** — creator of **Vcore COSMOS** on Kaggle.
