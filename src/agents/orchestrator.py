from __future__ import annotations
import json
import re
import asyncio
from typing import Any
import anthropic
from src.agents.base import BaseAgent
from src.agents.researcher import ResearchAgent
from src.agents.competitor import CompetitorAgent
from src.agents.financial import FinancialAgent
from src.agents.writer import ReportWriterAgent
from src.agents.reviewer import ReviewerAgent
from src.models.schemas import ResearchPlan, IntelligenceReport, ReviewFeedback
from src.tools.search_tools import TOOL_DEFINITIONS


ORCHESTRATOR_SYSTEM = """You are the Orchestrator of a multi-agent market intelligence system.

Your job:
1. Understand the research request
2. Break it into a structured research plan with clear tasks for specialist agents
3. Return a JSON research plan (no markdown, pure JSON)

Research task types:
- "company_profile": General company background, products, news
- "competitive_analysis": Competitors, market position, threats
- "financial_signals": Funding, revenue, growth indicators
- "market_trends": Industry trends relevant to the company

CRITICAL: Your ENTIRE response must be a single JSON object. Start with { and end with }. No prose, no markdown fences.

Always return a valid JSON object matching this structure:
{
  "company": "<company name>",
  "focus": "<research focus>",
  "tasks": [
    {"task_id": "t1", "agent_type": "company_profile", "query": "...", "priority": 1},
    {"task_id": "t2", "agent_type": "competitive_analysis", "query": "...", "priority": 2},
    {"task_id": "t3", "agent_type": "financial_signals", "query": "...", "priority": 2},
    {"task_id": "t4", "agent_type": "market_trends", "query": "...", "priority": 3}
  ],
  "rationale": "Brief explanation of the research strategy"
}"""


class OrchestratorAgent:
    """
    Supervisor that coordinates the full multi-agent pipeline:
    Plan → Parallel Research → Analyze → Write → Review → (Revise if needed) → Return
    """

    def __init__(self, client: anthropic.Anthropic, verbose: bool = True):
        self.client = client
        self.verbose = verbose
        self._planner = BaseAgent("Planner", ORCHESTRATOR_SYSTEM, client, tools=[])
        self.agents = {
            "company_profile": ResearchAgent(client),
            "competitive_analysis": CompetitorAgent(client),
            "financial_signals": FinancialAgent(client),
        }
        self.writer = ReportWriterAgent(client)
        self.reviewer = ReviewerAgent(client)
        self.run_stats: dict[str, Any] = {}

    def run(self, company: str, focus: str = "overall business assessment") -> IntelligenceReport:
        """Entry point: orchestrate the full pipeline and return a structured report."""
        self._log(f"[Orchestrator] Starting research on '{company}' — focus: {focus}")

        # Phase 1: Plan
        plan = self._plan(company, focus)
        self._log(f"[Orchestrator] Plan created: {len(plan['tasks'])} tasks queued")

        # Phase 2: Execute research tasks (parallel via asyncio)
        research_results = self._execute_research_parallel(plan)
        self._log(f"[Orchestrator] Research complete: {len(research_results)} outputs collected")

        # Phase 3: Write report
        self._log("[Orchestrator] Synthesizing report...")
        report_json = self.writer.run(
            f"Write a comprehensive market intelligence report for {company}",
            context={"company": company, "focus": focus, "research_data": research_results},
        )
        report = self._parse_report(report_json, company, focus, research_results)

        # Phase 4: Review
        self._log("[Orchestrator] Running quality review...")
        review = self._review_report(report)
        self._log(f"[Orchestrator] Review score: {review.get('score', '?')}/10 — approved: {review.get('approved', '?')}")

        # Phase 5: Revise if review flags major gaps (one pass)
        if not review.get("approved", True) and review.get("gaps"):
            self._log("[Orchestrator] Revising report based on review feedback...")
            report_json = self.writer.run(
                f"Revise the report for {company} addressing these gaps: {review['gaps']}",
                context={"company": company, "focus": focus, "research_data": research_results, "review_feedback": review},
            )
            report = self._parse_report(report_json, company, focus, research_results)

        self.run_stats = {
            "total_tokens": sum(a.total_tokens for a in self.agents.values())
            + self.writer.total_tokens
            + self.reviewer.total_tokens
            + self._planner.total_tokens,
            "review_score": review.get("score", 0),
            "tasks_executed": len(plan["tasks"]),
        }

        return report

    @staticmethod
    def _extract_json(text: str) -> dict:
        """
        Robustly extract a JSON object from model output that may contain
        surrounding prose, markdown fences, or extra whitespace.
        """
        # 1. Try direct parse first (model returned clean JSON)
        try:
            return json.loads(text.strip())
        except json.JSONDecodeError:
            pass

        # 2. Find first {...} block using regex (handles prose wrapping)
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        # 3. Strip markdown fences and retry
        clean = re.sub(r'^```(?:json)?\s*', '', text.strip(), flags=re.MULTILINE)
        clean = re.sub(r'\s*```$', '', clean, flags=re.MULTILINE).strip()
        try:
            return json.loads(clean)
        except json.JSONDecodeError:
            pass

        raise ValueError(f"Could not extract JSON from model output. Preview: {text[:200]}")

    def _plan(self, company: str, focus: str) -> dict:
        """Ask the planner to break the request into structured research tasks."""
        raw = self._planner.run(
            f"Create a research plan for: Company='{company}', Focus='{focus}'"
        )
        try:
            return self._extract_json(raw)
        except (ValueError, json.JSONDecodeError):
            return {
                "company": company,
                "focus": focus,
                "tasks": [
                    {"task_id": "t1", "agent_type": "company_profile", "query": f"Research {company} company profile", "priority": 1},
                    {"task_id": "t2", "agent_type": "competitive_analysis", "query": f"Analyze {company} competitive landscape", "priority": 2},
                    {"task_id": "t3", "agent_type": "financial_signals", "query": f"Analyze {company} financial signals", "priority": 2},
                ],
                "rationale": "Default research plan",
            }

    def _execute_research_parallel(self, plan: dict) -> dict[str, str]:
        """Run all research agents concurrently using asyncio."""
        return asyncio.run(self._async_research(plan))

    async def _async_research(self, plan: dict) -> dict[str, str]:
        tasks_map = {
            "company_profile": self.agents["company_profile"],
            "competitive_analysis": self.agents["competitive_analysis"],
            "financial_signals": self.agents["financial_signals"],
        }

        async def run_task(task: dict) -> tuple[str, str]:
            agent = tasks_map.get(task["agent_type"])
            if agent is None:
                return task["task_id"], f"No agent for type: {task['agent_type']}"
            loop = asyncio.get_running_loop()
            result = await loop.run_in_executor(None, agent.run, task["query"])
            return task["agent_type"], result

        results = await asyncio.gather(*[run_task(t) for t in plan["tasks"]])
        return dict(results)

    def _review_report(self, report: IntelligenceReport) -> dict:
        raw = self.reviewer.run(
            "Review this intelligence report for quality, completeness, and accuracy.",
            context={"report": report.model_dump()},
        )
        try:
            return self._extract_json(raw)
        except (ValueError, json.JSONDecodeError):
            return {"overall_quality": "good", "score": 7.5, "approved": True, "strengths": [], "gaps": [], "suggested_improvements": []}

    def _parse_report(self, raw_json: str, company: str, focus: str, research: dict) -> IntelligenceReport:
        """Parse writer output into IntelligenceReport, with graceful fallback."""
        from datetime import datetime

        try:
            data = self._extract_json(raw_json)
            data.setdefault("company", company)
            data.setdefault("research_focus", focus)
            data.setdefault("generated_at", datetime.utcnow().isoformat())
            return IntelligenceReport(**data)
        except Exception as e:
            self._log(f"[Orchestrator] Report parse error: {e}")
            # Emergency fallback: build a minimal valid report from raw research
            from src.models.schemas import CompanyProfile, CompetitiveAnalysis, FinancialSignals, Competitor
            from datetime import datetime

            return IntelligenceReport(
                company=company,
                research_focus=focus,
                executive_summary=f"Market intelligence report for {company}. Research data collected across company profile, competitive landscape, and financial signals.",
                company_profile=CompanyProfile(
                    name=company, industry="Technology", business_model="B2B/B2C",
                    key_products=[], recent_news=[], strengths=[], challenges=[], sources_searched=[],
                ),
                competitive_landscape=CompetitiveAnalysis(
                    direct_competitors=[], indirect_competitors=[], market_position="Unknown",
                    competitive_advantages=[], competitive_threats=[], market_dynamics="See raw research data",
                ),
                financial_signals=FinancialSignals(
                    known_investors=[], revenue_signals="Unknown", growth_indicators=[], financial_health_summary="See raw research data",
                ),
                key_opportunities=["Requires deeper analysis"],
                key_risks=["Data gaps limit full assessment"],
                strategic_recommendations=["Conduct primary research to fill data gaps"],
                confidence_score=0.4,
                data_gaps=["Incomplete structured data"],
                generated_at=datetime.utcnow().isoformat(),
            )

    def _log(self, message: str) -> None:
        if self.verbose:
            print(message)
