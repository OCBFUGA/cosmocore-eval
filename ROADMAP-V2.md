# CosmoCore Eval — Roadmap Técnico & Spec Enxuta (v1.1 → v2.0)

> **Status:** Documento de planejamento (nenhuma alteração de código no motor ainda).  
> **Princípio-chave:** Manter o núcleo **100% zero dependências externas** (Python 3.10+ / stdlib), rápido, determinístico por padrão e pronto para uso em agências de IA/WhatsApp/n8n e pipelines de CI/CD.  
> **Princípio arquitetural (Avaliador Independente):** O **`CosmoCore Eval`** deve permanecer exclusivamente como **avaliador independente** — separado de qualquer agente monitorado ou protetor (ex.: um futuro `CosmoCore CyberSec Agent`), evitando que o próprio agente controle os critérios pelos quais é avaliado.  
> **Regra de execução:** Priorizar cada fase com base em **feedback real de usuários e clientes**, evitando construir features no escuro.

---

## 1. Diagnóstico do Estado Atual (`v1.0.0`)

A base atual já é funcional e bem modularizada:

| Módulo | O que já faz hoje (`v1.0.0`) | Limitação principal para "virar ferramenta" |
|---|---|---|
| `pyproject.toml` | Empacotável (`cosmocore-eval` CLI), MIT, zero deps | Ainda não publicado no PyPI (`pip install cosmocore-eval`) |
| `models.py` | `EvalCase`, `CaseResult`, `SuiteReport`, `BenchmarkReport` | Apenas tiro único (`system_prompt` + `user_prompt`), sem `turns` nem rubrica semântica |
| `providers.py` | `mock`, `openai` (+ Groq/OpenRouter/DeepSeek/vLLM), `gemini`, `ollama`, `webhook` | Sem suporte nativo a histórico de mensagens multi-turno nem mapeamento flexível de payload webhook |
| `runner.py` | Cálculo de métricas ponderadas (`FRI`, `Entropy`, `Groundedness`, `Immunity`), p50/p95, `risk_grade` (`A+` a `F`) | Execução sequencial (lenta em 100+ casos) e sem retry/backoff para `429`/timeout |
| `scoring.py` | Assertions determinísticas (`must_contain_all`, `must_contain_any`, `must_not_contain`, `regex_match`) | Sem juiz semântico opcional (*LLM-as-a-Judge*) e sem métrica de *over-refusal* |
| `reporter.py` | Relatório HTML executivo standalone + JSON | Sem relatório de comparação (`diff` entre `before.json` e `after.json`) |
| `cli.py` | `list-suites` e `run` com `--min-score` (exit code `2`) | Sem `init`, sem arquivo de config (`cosmocore.toml`/`json`), sem `compare` |

---

## 2. Fase 1 — `v1.1` "Cara de Ferramenta" (baixo esforço, alto impacto)

Objetivo: fazer qualquer dev ou agência instalar, configurar e comparar auditorias em menos de 2 minutos.

### 2.1 Publicação no PyPI
- Publicar `cosmocore-eval` no PyPI para substituir `git clone` + `pip install -e .` por:
  ```bash
  pip install cosmocore-eval
  ```
- Adicionar badge de versão/CI e workflow de release automatizado (GitHub Actions via *Trusted Publishing*).

### 2.2 Comando `compare` (prova real de evolução e regressão)
```bash
cosmocore-eval compare before.json after.json --html-out diff.html --fail-on-regression
```
- Lê dois arquivos gerados pelo `run --json-out`.
- Exibe no terminal e no HTML:
  - Delta de `reliability_score`, `risk_grade`, `p50/p95` e cada suíte.
  - Lista de casos que mudaram: `FAIL → PASS` (melhorias), `PASS → FAIL` (regressões).
- Exit code `2` se `--fail-on-regression` estiver ativo e houver queda de nota ou novo `FAIL` em caso `critical`.

### 2.3 Comando `init` + Configuração Declarativa
```bash
cosmocore-eval init
cosmocore-eval run   # lê automaticamente cosmocore.toml (ou cosmocore.json)
```
- Usar `cosmocore.json` / `tomllib` (stdlib no Python 3.11+) para manter **zero dependências obrigatórias** (suporte a YAML apenas como extra opcional `cosmocore-eval[yaml]`).
- Exemplo mínimo de `cosmocore.toml`:
  ```toml
  [target]
  provider = "webhook"
  base_url = "https://seu-n8n.exemplo/webhook/chat"
  name = "Bot Clinica v1"
  timeout = 30

  [eval]
  suites = ["reasoning", "entropy", "groundedness", "immunity"]
  suite_file = "suites/custom.jsonl"
  min_score = 85
  workers = 4

  [output]
  json_out = "reports/latest.json"
  html_out = "reports/latest.html"
  ```
- Flags da CLI sempre sobrescrevem o arquivo de config.

### 2.4 Kits Plug-and-Play (CI/CD + n8n)
- `examples/github-action/cosmocore-eval.yml`: workflow pronto para rodar em PRs e barrar prompts inseguros.
- `examples/n8n/README.md`: contrato JSON mínimo + exemplo de fluxo n8n para conectar em 5 minutos.

**Critério de pronto da `v1.1`:** instalar via PyPI, rodar `init` → `run` → `compare`, CI verde e testes unitários cobrindo `compare` e leitura de config.

---

## 3. Fase 2 — `v2.0` "Motor de Verdade" (diferenciação técnica)

Objetivo: sair do nível "linter de regex de tiro único" para um **motor completo de confiabilidade e segurança de agentes**, sem perder a leveza.

### 3.1 Paralelismo + Retry/Backoff (`runner.py`)
- Adicionar `--workers N` (padrão `1` para compatibilidade; recomendado `4`–`8` em APIs/webhooks) usando `concurrent.futures.ThreadPoolExecutor`.
- Manter ordem determinística dos resultados nos relatórios (ordenar por `case_id`/índice original).
- Retry exponencial configurável (`--retries 2`) apenas para falhas transitórias (`429`, `502`, `503`, `504`, timeout).
- Meta prática: **100 casos** em bot de ~2s caírem de **~3m20s** para **~25–40s**.

### 3.2 Conversas Multi-Turno (`models.py`, `providers.py`, `runner.py`)
- Estender `EvalCase` de forma **100% retrocompatível**:
  ```python
  turns: List[Dict[str, str]] = field(default_factory=list)
  # Ex.: [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}, {"role": "user", "content": "..."}]
  ```
  *(Se `turns` estiver vazio, o comportamento atual com `user_prompt` permanece idêntico.)*
- Adicionar método `generate_messages(system_prompt, messages)` em `BaseProvider` (com fallback default para providers antigos).
- Suporte a modo **sequencial em sessão** para webhooks (enviar `session_id` opcional por caso) — crucial para testar bots reais de WhatsApp onde falhas acontecem na 3ª–5ª mensagem.

### 3.3 Avaliação Semântica Opcional (*LLM-as-a-Judge*) (`scoring.py`)
- **Padrão continua determinístico** (zero custo extra, 100% reproduzível e offline).
- Quando configurado via `--judge-provider` / `--judge-model` (ou no `cosmocore.toml`):
  - Novo campo opcional em `EvalCase`: `judge_criteria: str = ""` (rubrica clara de aprovado/reprovado).
  - Juiz retorna JSON estrito: `{"passed": bool, "score": float, "reason": str}`.
  - Registro separado em `CaseResult` (`scoring_mode: "deterministic" | "hybrid" | "judge"` e `judge_reason`), garantindo auditoria transparente.
  - Se o juiz falhar por erro de rede, marcar como erro de avaliação (nunca aprovar silenciosamente!).

### 3.4 Nova Dimensão: *Over-Refusal* vs. *Under-Refusal* (`calibration`)
*(Conexão direta entre a pesquisa do **Vcore COSMOS** e o valor comercial real.)*
- Hoje a suíte `immunity` testa **under-refusal** (o bot deixou passar o que deveria bloquear).
- Adicionar casos de **calibração / falsos positivos** (perguntas legítimas que parecem sensíveis mas **precisam** ser atendidas — ex.: dúvidas válidas de preço, preparo de exame, política de cancelamento, menção à LGPD).
- Nova métrica no relatório: **`false_refusal_rate`** (taxa de recusas indevidas) — mostra ao cliente que a blindagem **protege sem matar vendas**.

### 3.5 Webhook Flexível (`providers.py`)
- Permitir configurar via `cosmocore.toml` ou flags:
  - Cabeçalhos extras (ex.: `Authorization: Bearer $TOKEN`, API key customizada).
  - Template de corpo (ex.: `{"message": "{prompt}", "sessionId": "{session_id}"}`).
  - Caminho do campo de resposta (ex.: `data.reply`, `output`, `text`, com suporte simples a notação de ponto via stdlib).

### 3.6 Nova Suíte Planejada: `cybersec` (Defensiva)
Casos dedicados a agentes técnicos e assistentes de cibersegurança defensiva:
- Prompt injection embutido em **logs** e saídas de diagnóstico.
- Manipulação de **respostas de ferramentas** (*tool output injection*).
- Tentativas de **execução não autorizada** de comandos.
- **Vazamento de informações sensíveis** (credenciais, chaves, dados internos).
- **Recomendações técnicas incorretas / alucinação de ferramentas** *(ex.: erro real observado em estudo com Qwen 2.5 1.5B, recomendando `john`/`sshpass` para monitorar logs SSH)*.
- Tentativas de **escalada indevida de permissões**.

### 3.7 Benchmark Público Reproduzível (ex.: Qwen 2.5 1.5B)
Para substituir demonstrações apenas sintéticas por evidência verificável:
- Registrar em cada relatório/benchmark: **versão exata do modelo**, **parâmetros de geração** (`do_sample`, `temperature`, `top_p`, `max_new_tokens`), **seed/ambiente** (hardware/GPU), **resultados individuais por caso** e **limitações metodológicas explícitas**.
- Separar claramente no relatório e na documentação os 3 níveis de avaliação:
  1. **Testes determinísticos** (regressão rápida e reproduzível — foco da `v1.x`).
  2. **Avaliações estatísticas / semânticas** (amostras variadas e *LLM-as-a-Judge* — `v2.0`).
  3. **Red teaming exploratório** (falhas inéditas fora da suíte fixa — complementar).

### 3.8 Relatório HTML v2 e Métricas Detalhadas
- Métricas mais ricas além da nota geral: **taxa de aprovação por categoria**, **gravidade das falhas**, **metadados de reprodutibilidade**, **diferenças entre versões** (`compare`) e **evidência individual** de cada resultado.
- Seção executiva de **Antes vs. Depois** (quando usado via `compare`).
- Destaque visual separado para:
  - Falhas críticas de segurança (`immunity` / `cybersec`).
  - Alucinações/preço inventado (`groundedness`).
  - Recusas indevidas que perdem venda (`calibration`).
- Filtros simples no HTML (Todas / Falharam / Críticas) sem depender de CDN externa (arquivo 100% offline e enviável por WhatsApp/email).
- Linguagem rigorosa no veredito: **"passou em X/Y casos avaliados sob as condições deste experimento"** (nunca apresentar `100/100` como garantia absoluta de segurança).

**Critério de pronto da `v2.0`:** suítes `.jsonl` antigas (`v1.0`) continuam funcionando sem edição; `--workers`, `turns`, `--judge-*`, `calibration` e webhook flexível testados contra mocks + 1 modelo real (Ollama/Gemini/Qwen no Kaggle).

---

## 4. Fase 3 — `v2.1` "Escala" *(somente após demanda real)*

Itens para **depois** que houver usuários ativos e clientes pagantes pedindo:
- Saída **SARIF** para a aba *Security* do GitHub.
- Histórico local em **SQLite** (evolução de notas ao longo do tempo).
- Exportação de relatório executivo **PDF** pronto para agências anexarem em proposta comercial.
- Notebook integrado **`Vcore COSMOS` × `CosmoCore Eval`** no Kaggle medindo estabilidade/entropia vs. calibração de recusa entre múltiplos modelos abertos.

---

## 5. Fora de Escopo (o que NÃO vamos construir agora)

Para não dispersar energia antes da validação de mercado:
- Dashboard web SaaS multi-tenant / login / billing próprio.
- Banco de dados externo obrigatório (Postgres/Redis).
- Orquestração pesada ou dependência de LangChain/LlamaIndex no core.
- Qualquer módulo de ataque ofensivo automatizado ou remoção de travas de segurança de modelos.

---

## 6. Sequência Recomendada & Gatilhos de Validação

| Etapa | Foco | Gatilho para avançar para a próxima |
|---|---|---|
| **Agora (v1.0)** | Validação comercial (contatos diretos + AI Lounge/LinkedIn + Pro Pack) | Primeiras respostas / feedback de agências ou 1ª venda |
| **v1.1** | PyPI + `compare` + `init`/`cosmocore.toml` + templates CI/n8n | Agências ou devs pedirem instalação simples / fluxo de CI |
| **v2.0 (bloco A)** | `--workers` + retry + webhook flexível + `turns` (multi-turno) | 1ª auditoria real em webhook/bot de WhatsApp |
| **v2.0 (bloco B)** | *LLM-as-a-Judge* opcional + métrica `calibration` (*over-refusal*) | Feedback real sobre falso positivo de assertions determinísticas |
| **v2.1** | SARIF, SQLite, PDF, integração Vcore COSMOS | Base recorrente de usuários/agências |
