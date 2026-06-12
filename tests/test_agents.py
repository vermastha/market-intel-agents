"""Unit tests — use mock Anthropic client to avoid API calls."""
from __future__ import annotations
import json
import sys
import os
import unittest
from unittest.mock import MagicMock, patch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.tools.search_tools import search_company_info, search_competitors, search_market_trends, execute_tool
from src.models.schemas import IntelligenceReport, CompanyProfile, CompetitiveAnalysis, FinancialSignals


class TestSearchTools(unittest.TestCase):
    def test_known_company_returns_data(self):
        result = search_company_info("openai")
        self.assertEqual(result["company"], "openai")
        self.assertIn("industry", result)
        self.assertIsInstance(result["products"], list)

    def test_unknown_company_returns_fallback(self):
        result = search_company_info("totally-unknown-xyz-corp")
        self.assertIn("industry", result)
        self.assertIsInstance(result["products"], list)

    def test_competitor_search(self):
        result = search_competitors("anthropic")
        self.assertIn("competitors", result)
        self.assertIsInstance(result["competitors"], list)
        self.assertGreater(len(result["competitors"]), 0)

    def test_market_trends_ai(self):
        result = search_market_trends("AI")
        self.assertIn("trends", result)
        self.assertGreater(len(result["trends"]), 0)

    def test_execute_tool_dispatch(self):
        result = execute_tool("search_company_info", {"company": "stripe", "aspect": "financials"})
        data = json.loads(result)
        self.assertIn("company", data)

    def test_execute_tool_unknown(self):
        result = execute_tool("nonexistent_tool", {})
        data = json.loads(result)
        self.assertIn("error", data)

    def test_aspect_news(self):
        result = search_company_info("stripe", aspect="news")
        self.assertIn("news", result)

    def test_aspect_products(self):
        result = search_company_info("openai", aspect="products")
        self.assertIn("products", result)


class TestSchemas(unittest.TestCase):
    def _make_report(self):
        from datetime import datetime
        return IntelligenceReport(
            company="TestCo",
            research_focus="test",
            executive_summary="Test summary.",
            company_profile=CompanyProfile(
                name="TestCo", industry="Tech", business_model="SaaS",
                key_products=["Product A"], recent_news=["News 1"],
                strengths=["Strong team"], challenges=["Competition"], sources_searched=[],
            ),
            competitive_landscape=CompetitiveAnalysis(
                direct_competitors=[], indirect_competitors=[],
                market_position="Challenger", competitive_advantages=["Speed"],
                competitive_threats=["Big Tech"], market_dynamics="Fast moving.",
            ),
            financial_signals=FinancialSignals(
                known_investors=["VC Fund A"], revenue_signals="$10M ARR estimated",
                growth_indicators=["50% YoY"], financial_health_summary="Healthy.",
            ),
            key_opportunities=["Market expansion"],
            key_risks=["Competition"],
            strategic_recommendations=["Focus on enterprise"],
            confidence_score=0.75,
            data_gaps=["Private financials"],
            generated_at=datetime.utcnow().isoformat(),
        )

    def test_report_serialization(self):
        report = self._make_report()
        data = report.model_dump()
        self.assertEqual(data["company"], "TestCo")
        self.assertIsInstance(data["competitive_landscape"]["direct_competitors"], list)

    def test_confidence_score_bounds(self):
        from pydantic import ValidationError
        data = self._make_report().model_dump()
        data["confidence_score"] = 1.5
        with self.assertRaises(ValidationError):
            IntelligenceReport.model_validate(data)


class TestBaseAgent(unittest.TestCase):
    def _make_mock_client(self, response_text: str):
        mock_content = MagicMock()
        mock_content.type = "text"
        mock_content.text = response_text

        mock_response = MagicMock()
        mock_response.stop_reason = "end_turn"
        mock_response.content = [mock_content]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50

        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        return mock_client

    def test_base_agent_run(self):
        from src.agents.base import BaseAgent
        client = self._make_mock_client("Hello from agent")
        agent = BaseAgent("TestAgent", "You are a test agent.", client, tools=[])
        result = agent.run("Say hello")
        self.assertEqual(result, "Hello from agent")

    def test_total_tokens(self):
        from src.agents.base import BaseAgent
        client = self._make_mock_client("response")
        agent = BaseAgent("TestAgent", "System.", client, tools=[])
        agent.run("query")
        self.assertEqual(agent.total_tokens, 150)

    def test_agent_with_context(self):
        from src.agents.base import BaseAgent
        client = self._make_mock_client("context-aware response")
        agent = BaseAgent("TestAgent", "System.", client, tools=[])
        result = agent.run("query", context={"key": "value"})
        self.assertIn("context-aware response", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
