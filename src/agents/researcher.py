from __future__ import annotations
import anthropic
from src.agents.base import BaseAgent
from src.tools.search_tools import TOOL_DEFINITIONS

RESEARCH_SYSTEM = """You are a Company Research Analyst specializing in gathering comprehensive intelligence about businesses.

Your task: Research a company thoroughly and produce a detailed structured summary.

Use your search tools to find:
- Company overview, founding story, business model
- Key products and services
- Recent news, announcements, milestones
- Strengths and competitive advantages
- Key challenges or headwinds

After gathering data, synthesize it into a clear, factual JSON report.
Do NOT make up facts. If you cannot find information, say "Unknown" or "Undisclosed".

Return a JSON object with these fields:
{
  "company": "<name>",
  "industry": "<industry>",
  "founded": "<year or Unknown>",
  "headquarters": "<location or Unknown>",
  "business_model": "<description>",
  "key_products": ["<product1>", ...],
  "recent_news": ["<news item 1>", ...],
  "strengths": ["<strength1>", ...],
  "challenges": ["<challenge1>", ...],
  "sources_searched": ["<source1>", ...]
}"""


class ResearchAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(
            name="ResearchAgent",
            system_prompt=RESEARCH_SYSTEM,
            client=client,
            tools=TOOL_DEFINITIONS,
        )

    def run(self, query: str, context=None) -> str:
        company = self._extract_company(query)
        return super().run(
            f"Research the company: {company}. Provide a comprehensive company profile.",
            context=context,
        )

    def _extract_company(self, query: str) -> str:
        for keyword in ["for ", "about ", "on ", "company: "]:
            if keyword in query.lower():
                return query.lower().split(keyword)[-1].strip().rstrip(".")
        return query.strip()
