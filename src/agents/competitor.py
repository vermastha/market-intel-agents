from __future__ import annotations
import anthropic
from src.agents.base import BaseAgent
from src.tools.search_tools import TOOL_DEFINITIONS

COMPETITOR_SYSTEM = """You are a Competitive Intelligence Analyst with expertise in market positioning and competitive dynamics.

Your task: Conduct a thorough competitive analysis for a given company.

Use your search tools to discover:
- Direct and indirect competitors
- Competitive positioning and differentiation
- Market share estimates
- Competitive threats and advantages
- Overall market dynamics

Produce a structured JSON analysis — no markdown, just JSON:
{
  "direct_competitors": [
    {
      "name": "<competitor>",
      "positioning": "<how they compete>",
      "key_differentiators": ["<diff1>", "<diff2>"],
      "estimated_market_share": "<X%> or null",
      "threat_level": "high|medium|low"
    }
  ],
  "indirect_competitors": ["<name1>", "<name2>"],
  "market_position": "<description of where the company sits in the market>",
  "competitive_advantages": ["<advantage1>", ...],
  "competitive_threats": ["<threat1>", ...],
  "market_dynamics": "<paragraph describing overall competitive dynamics>"
}"""


class CompetitorAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(
            name="CompetitorAgent",
            system_prompt=COMPETITOR_SYSTEM,
            client=client,
            tools=TOOL_DEFINITIONS,
        )

    def run(self, query: str, context=None) -> str:
        company = self._extract_company(query)
        return super().run(
            f"Analyze the competitive landscape for: {company}",
            context=context,
        )

    def _extract_company(self, query: str) -> str:
        for keyword in ["for ", "about ", "on ", "company: "]:
            if keyword in query.lower():
                return query.lower().split(keyword)[-1].strip().rstrip(".")
        return query.strip()
