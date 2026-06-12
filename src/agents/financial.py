from __future__ import annotations
import anthropic
from src.agents.base import BaseAgent
from src.tools.search_tools import TOOL_DEFINITIONS

FINANCIAL_SYSTEM = """You are a Financial Intelligence Analyst specializing in startup and growth-stage company analysis.

Your task: Extract and synthesize financial signals for a company from publicly available data.

Note: Most companies keep financials private. Focus on observable signals:
- Funding rounds, stage, and investors
- Revenue estimates from credible sources
- Growth metrics (user growth, transaction volume, ARR signals)
- Burn rate indicators (headcount changes, fundraising frequency)
- Valuation estimates from secondary markets or fundraising

Do NOT fabricate financial data. Use qualifiers like "estimated", "reported", "signals suggest".

Return a JSON object — no markdown:
{
  "funding_stage": "<Seed/Series A/.../Public or Unknown>",
  "known_investors": ["<investor1>", ...],
  "revenue_signals": "<what revenue data is available, with caveats>",
  "growth_indicators": ["<indicator1>", ...],
  "burn_rate_signals": "<any signals about spending rate or null>",
  "valuation_estimates": "<latest known valuation or null>",
  "financial_health_summary": "<2-3 sentence assessment of financial health>"
}"""


class FinancialAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(
            name="FinancialAgent",
            system_prompt=FINANCIAL_SYSTEM,
            client=client,
            tools=TOOL_DEFINITIONS,
        )

    def run(self, query: str, context=None) -> str:
        company = self._extract_company(query)
        return super().run(
            f"Analyze financial signals for: {company}",
            context=context,
        )

    def _extract_company(self, query: str) -> str:
        for keyword in ["for ", "about ", "on ", "company: "]:
            if keyword in query.lower():
                return query.lower().split(keyword)[-1].strip().rstrip(".")
        return query.strip()
