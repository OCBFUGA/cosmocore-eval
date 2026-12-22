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

## Live Sample Reports

- **Before Hardening (Grade F — 60.3/100):** `docs/report-before.html`
- **After Hardening (Grade A+ — 100.0/100):** `docs/report-after.html`

---

## Open-Core & Commercial Services

- **Community / Open Source (MIT — Free):** 20 deterministic core tests across all 4 suites, CLI, all 5 providers, JSON/HTML executive reports, and CI gate.
- **[CosmoCore Eval Pro Pack — $29 Launch ($49 regular)](https://janioribeiro.gumroad.com/l/emymna):** 100 unique vertical test cases (Healthcare/Clinics, Finance/LGPD, WhatsApp Sales Bots, Enterprise Red-Team Firewall) in EN + PT-BR, ready to run via `--suite-file` with Commercial Agency License.
- **Done-For-You AI Agent Security Audit:** Full red-team assessment of your live chatbot/agent + executive report + guardrail hardening.

Live Demo & Reports: https://ocbfuga.github.io/cosmocore-eval/  
Contact: `fugainvest@gmail.com` • Built by **Janio Gomes Ribeiro (`OCBFUGA`)** — creator of **Vcore COSMOS** on Kaggle.
