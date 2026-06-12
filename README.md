# Market Intelligence Agent Pipeline

A production-ready multi-agent system built on Claude that autonomously researches companies, analyzes competitive landscapes, extracts financial signals, and generates structured intelligence reports — all in under 60 seconds.

> **Business problem:** Market research analysts spend 15–25 hours per week on manual competitive intelligence gathering. This pipeline automates it with a team of specialized AI agents.

---

## Architecture

```
User Query (company + focus)
         │
         ▼
┌─────────────────────────────────────────────────────┐
│              ORCHESTRATOR AGENT                      │
│  (Supervisor — plans, dispatches, synthesizes)       │
└──────────────┬──────────────────────────────────────┘
               │  Phase 1: Planning
               │  Breaks query into structured research tasks
               │
               ▼
    ┌──────────────────────┐
    │   RESEARCH PLAN      │  JSON task manifest with priorities
    │   3-4 parallel tasks │
    └──────────────────────┘
               │  Phase 2: Parallel Research (asyncio)
    ┌──────────┼────────────────┐
    ▼          ▼                ▼
┌──────────┐ ┌──────────────┐ ┌──────────────────┐
│ RESEARCH │ │  COMPETITOR  │ │   FINANCIAL      │
│  AGENT   │ │    AGENT     │ │    AGENT         │
│          │ │              │ │                  │
│Company   │ │Competitive   │ │Funding, revenue  │
│profile,  │ │landscape,    │ │signals, growth   │
│products, │ │market share, │ │indicators,       │
│news      │ │threat levels │ │investors         │
└──────┬───┘ └──────┬───────┘ └──────────┬───────┘
       │            │                    │
       │    Each agent uses tool_use to  │
       │    call search_company_info,    │
       │    search_competitors,          │
       │    search_market_trends         │
       └────────────┬───────────────────┘
                    │  Phase 3: Synthesis
                    ▼
          ┌──────────────────┐
          │  REPORT WRITER   │  Claude Sonnet — best reasoning
          │     AGENT        │  Synthesizes all research into
          │                  │  structured IntelligenceReport
          └────────┬─────────┘
                   │  Phase 4: Quality Review
                   ▼
          ┌──────────────────┐
          │  REVIEWER AGENT  │  QA check: completeness, accuracy,
          │                  │  actionability. Score 0-10.
          └────────┬─────────┘
                   │  (Revision loop if score < 7.0)
                   ▼
    ┌──────────────────────────────┐
    │   INTELLIGENCE REPORT        │
    │   • Executive summary        │
    │   • Company profile          │
    │   • Competitive landscape    │
    │   • Financial signals        │
    │   • Opportunities & risks    │
    │   • Strategic recommendations│
    │   • Confidence score         │
    └──────────────────────────────┘
```

### Agent Roles

| Agent | Model | Role | Tools |
|-------|-------|------|-------|
| **OrchestratorAgent** | Haiku | Plans tasks, coordinates pipeline | None (reasoning only) |
| **ResearchAgent** | Haiku | Company profile, news, products | search_company_info |
| **CompetitorAgent** | Haiku | Competitive landscape, threat analysis | search_competitors, search_market_trends |
| **FinancialAgent** | Haiku | Funding, revenue signals, growth | search_company_info (financials) |
| **ReportWriterAgent** | **Sonnet** | Synthesizes all research into report | None (synthesis only) |
| **ReviewerAgent** | Haiku | QA review, gap identification | None |

> Haiku handles fast tool-calling tasks; Sonnet is reserved for synthesis where reasoning depth matters — optimizing cost vs. quality.

---

## Key Design Patterns

### 1. Supervisor / Worker Pattern
The `OrchestratorAgent` acts as a supervisor: it plans the work, dispatches to specialist workers, collects outputs, and drives synthesis. Workers have no awareness of each other — only the orchestrator holds the full picture.

### 2. Tool Use Loop (ReAct-style)
Each specialist agent runs a `Think → Act (tool call) → Observe → Repeat` loop until it has enough information to produce a final answer. The `BaseAgent` handles the full tool-call lifecycle transparently.

### 3. Parallel Execution
Research tasks run concurrently using `asyncio.gather()` + `run_in_executor`, cutting wall-clock time by ~3x compared to sequential execution.

### 4. Structured Outputs via Pydantic
All agent outputs are typed using Pydantic v2 models. The pipeline enforces schema compliance throughout — no free-form strings passed between agents.

### 5. Self-Review Loop
After the report is written, a `ReviewerAgent` scores it (0–10). If the score is below 7.0, the writer is invoked again with the reviewer's specific feedback. This pattern catches data gaps without human intervention.

### 6. Graceful Degradation
Every JSON parse step has fallbacks. Unknown companies get AI-generated analysis with appropriate confidence scores. The pipeline never crashes on a bad API response.

---

## Quickstart

### 1. Clone & install

```bash
git clone https://github.com/your-username/market-intel-agents.git
cd market-intel-agents
pip install -r requirements.txt
```

### 2. Set your API key

```bash
cp .env.example .env
# Edit .env and add your key:
# ANTHROPIC_API_KEY=sk-ant-...
```

Get your key at [console.anthropic.com](https://console.anthropic.com).

### 3. Run

```bash
# Research OpenAI (built-in demo data)
python main.py --company openai

# Custom focus
python main.py --company stripe --focus "competitive moat analysis"

# Save report to JSON
python main.py --company anthropic --focus "investment opportunity" --output report.json

# Run full demo (3 companies)
python examples/demo.py
```

### 4. Run tests

```bash
python -m pytest tests/ -v
# or
python -m unittest tests/test_agents.py -v
```

---

## Sample Output

```
╭──────────────────────────────────────────────────────────╮
│  Market Intelligence Pipeline                             │
│  Company: openai   Focus: competitive positioning         │
╰──────────────────────────────────────────────────────────╯

[Orchestrator] Starting research on 'openai' — focus: competitive positioning
[Orchestrator] Plan created: 3 tasks queued
  → Running ResearchAgent...
  → Running CompetitorAgent...
  → Running FinancialAgent...
[Orchestrator] Research complete: 3 outputs collected
[Orchestrator] Synthesizing report...
[Orchestrator] Running quality review...
[Orchestrator] Review score: 8.5/10 — approved: True

╭──────────────────────────────────────────────────────────╮
│  INTELLIGENCE REPORT: OPENAI                              │
╰──────────────────────────────────────────────────────────╯

╭─ Executive Summary ──────────────────────────────────────╮
│ OpenAI holds the strongest consumer AI brand globally    │
│ with 200M weekly ChatGPT users, but faces intensifying   │
│ competition from Google DeepMind and Anthropic at the    │
│ API layer. The $13B Microsoft partnership provides        │
│ critical compute infrastructure, though the ongoing      │
│ corporate restructuring introduces governance risk.       │
╰──────────────────────────────────────────────────────────╯

COMPANY PROFILE
  Industry       Artificial Intelligence
  Founded        2015
  HQ             San Francisco, CA
  Business Model API + Consumer Products

  Products: GPT-4o, ChatGPT, DALL-E 3, Sora, Whisper

  Recent News:
    • OpenAI launches GPT-4o with multimodal capabilities (2024)
    • Microsoft deepens OpenAI partnership with $13B investment
    • OpenAI restructuring to for-profit PBC

COMPETITIVE LANDSCAPE
  Market Position: Dominant consumer AI brand, strong API market share

  ┌─────────────────────────────────────────────────────────┐
  │ Direct Competitors                                       │
  ├─────────────┬──────────────────┬──────────┬────────────┤
  │ Competitor  │ Positioning      │ Share    │ Threat     │
  ├─────────────┼──────────────────┼──────────┼────────────┤
  │ Anthropic   │ Safety-focused   │ ~15%     │ HIGH       │
  │ Google DM   │ Research+Gemini  │ ~20%     │ HIGH       │
  │ Meta AI     │ Open-source LLMs │ ~10%     │ MEDIUM     │
  └─────────────┴──────────────────┴──────────┴────────────┘

FINANCIAL SIGNALS
  Funding Stage   Series C+
  Key Investors   Microsoft, Thrive Capital, Tiger Global
  Revenue         $3.4B ARR (2024 est.)
  Valuation       $157B (2024)

KEY OPPORTUNITIES
  • Agentic AI products (Operator, deep research) driving enterprise stickiness
  • Enterprise API market growing faster than consumer segment
  • Multimodal capabilities opening new industry verticals

KEY RISKS
  • Google's distribution advantage via Chrome/Android/Search
  • Model commoditization compressing API margins
  • Regulatory scrutiny in EU and increasing US oversight

STRATEGIC RECOMMENDATIONS
  • Double down on enterprise sales motion to defend against commodity pressure
  • Accelerate agentic product development before Google closes the gap
  • Resolve governance uncertainty to unlock institutional investment

  Confidence Score: 85%   Tokens used: 4,832   Review: 8.5/10
```

---

## Project Structure

```
market-intel-agents/
├── main.py                    # CLI entry point
├── requirements.txt
├── .env.example
│
├── src/
│   ├── agents/
│   │   ├── base.py            # BaseAgent: tool-use loop, message handling
│   │   ├── orchestrator.py    # OrchestratorAgent: supervisor & coordinator
│   │   ├── researcher.py      # ResearchAgent: company profile & news
│   │   ├── competitor.py      # CompetitorAgent: competitive landscape
│   │   ├── financial.py       # FinancialAgent: funding & revenue signals
│   │   ├── writer.py          # ReportWriterAgent: report synthesis
│   │   └── reviewer.py        # ReviewerAgent: QA & quality scoring
│   │
│   ├── models/
│   │   └── schemas.py         # Pydantic v2 data models
│   │
│   ├── tools/
│   │   └── search_tools.py    # Tool definitions + mock/real search dispatch
│   │
│   └── utils/
│       └── display.py         # Rich console output
│
├── examples/
│   └── demo.py                # Run all 3 demo companies
│
└── tests/
    └── test_agents.py         # Unit tests with mock client
```

---

## Extending the Pipeline

### Add a real search API

Replace the mock functions in `src/tools/search_tools.py`:

```python
# swap mock for Firecrawl, Tavily, or Serper:
import requests

def search_company_info(company: str, aspect: str = "general") -> dict:
    resp = requests.post("https://api.firecrawl.dev/v0/search", json={
        "query": f"{company} company {aspect}",
        "limit": 5,
    }, headers={"Authorization": f"Bearer {os.getenv('FIRECRAWL_API_KEY')}"})
    return resp.json()
```

No agent code changes needed — the tool interface is stable.

### Add a new specialist agent

1. Create `src/agents/your_agent.py` inheriting from `BaseAgent`
2. Add a new task type to the orchestrator's `agents` dict
3. Register a new tool type in `TOOL_DEFINITIONS` if needed

### Use a different LLM

Change the `MODEL` class variable in `BaseAgent` or pass `model=` to the constructor. Any Anthropic model with tool_use support works.

---

## Cost Estimate

| Run Type | Approximate Cost |
|----------|-----------------|
| Single company, Haiku only | ~$0.002 |
| Single company, default (Haiku + Sonnet) | ~$0.01–0.03 |
| Demo (3 companies) | ~$0.05–0.10 |

Costs vary with output verbosity. The pipeline uses ~3,000–6,000 tokens per company.

---

## Tech Stack

- **[Anthropic Claude](https://anthropic.com)** — claude-haiku-4-5 (fast agents) + claude-sonnet-4-6 (synthesis)
- **[Pydantic v2](https://docs.pydantic.dev)** — structured data models and validation
- **[Rich](https://rich.readthedocs.io)** — terminal output formatting
- **asyncio** — parallel agent execution
- **python-dotenv** — environment configuration

---

## License

MIT
