"""
Mock search tools that simulate web/database lookups.
Swap in real search APIs (Firecrawl, Tavily, Serper) by replacing
the _fetch_* internals without changing agent code.
"""
from __future__ import annotations
import json
import random
from typing import Any

MOCK_COMPANY_DATA: dict[str, dict] = {
    "openai": {
        "industry": "Artificial Intelligence",
        "founded": "2015",
        "hq": "San Francisco, CA",
        "model": "API + Consumer Products",
        "products": ["GPT-4o", "ChatGPT", "DALL-E 3", "Sora", "Whisper", "API Platform"],
        "news": [
            "OpenAI launches GPT-4o with multimodal capabilities (2024)",
            "Microsoft deepens OpenAI partnership with $13B investment",
            "OpenAI restructuring to for-profit PBC under pressure from investors",
            "Sam Altman briefly ousted then reinstated as CEO (Nov 2023)",
            "OpenAI faces multiple copyright lawsuits from publishers",
        ],
        "strengths": ["First-mover advantage in consumer AI", "Massive compute investment", "Strong enterprise adoption"],
        "challenges": ["High infrastructure costs", "Increasing competition", "Safety/regulatory scrutiny"],
        "competitors": [
            {"name": "Anthropic", "pos": "Safety-focused AI", "threat": "high", "share": "~15%"},
            {"name": "Google DeepMind", "pos": "Research + Gemini", "threat": "high", "share": "~20%"},
            {"name": "Meta AI", "pos": "Open-source LLMs", "threat": "medium", "share": "~10%"},
            {"name": "Mistral AI", "pos": "European open-source", "threat": "medium", "share": "~5%"},
        ],
        "funding": "Series C+",
        "investors": ["Microsoft", "Thrive Capital", "Tiger Global", "a16z"],
        "revenue": "$3.4B ARR (2024 est.)",
        "growth": ["200M weekly ChatGPT users", "150% YoY API revenue growth", "1M+ enterprise customers"],
    },
    "anthropic": {
        "industry": "Artificial Intelligence / AI Safety",
        "founded": "2021",
        "hq": "San Francisco, CA",
        "model": "API-first, B2B SaaS",
        "products": ["Claude 3.5 Sonnet", "Claude API", "Claude.ai", "Workspaces", "Computer Use"],
        "news": [
            "Anthropic raises $7.3B from Amazon and Google at $61.5B valuation",
            "Claude 3.5 Sonnet tops LMSys leaderboard (2024)",
            "Anthropic launches computer use capability for Claude",
            "Anthropic publishes Constitutional AI research",
            "Amazon integrates Claude into AWS Bedrock",
        ],
        "strengths": ["Safety research leadership", "Strong API performance", "Interpretability research", "Enterprise trust"],
        "challenges": ["OpenAI brand recognition gap", "Consumer mindshare", "Compute costs"],
        "competitors": [
            {"name": "OpenAI", "pos": "Consumer AI + API", "threat": "high", "share": "~40%"},
            {"name": "Google DeepMind", "pos": "Gemini Pro/Ultra", "threat": "high", "share": "~20%"},
            {"name": "Cohere", "pos": "Enterprise NLP", "threat": "medium", "share": "~5%"},
            {"name": "AI21 Labs", "pos": "Enterprise LLMs", "threat": "low", "share": "~3%"},
        ],
        "funding": "Series E",
        "investors": ["Amazon", "Google", "Spark Capital", "Salesforce Ventures"],
        "revenue": "$850M ARR (2024 est.)",
        "growth": ["5x API usage growth YoY", "Dominant in enterprise coding tasks", "Growing Amazon Bedrock deployment"],
    },
    "stripe": {
        "industry": "FinTech / Payments Infrastructure",
        "founded": "2010",
        "hq": "San Francisco / Dublin",
        "model": "Transaction fees + SaaS",
        "products": ["Payments", "Billing", "Connect", "Radar (fraud)", "Atlas", "Terminal", "Stripe AI"],
        "news": [
            "Stripe processes $1T in payments in 2023",
            "Stripe lays off 14% of workforce, refocuses on payments core",
            "Stripe acquires Lemon Squeezy for creator economy",
            "Stripe raises at $65B valuation in secondary market",
            "Stripe launches stablecoin payment rails globally",
        ],
        "strengths": ["Unmatched developer experience", "Global coverage (135+ countries)", "Product breadth", "Network effects"],
        "challenges": ["Delayed IPO narrative", "Competition from Adyen/Braintree", "Enterprise sales motion"],
        "competitors": [
            {"name": "Adyen", "pos": "Enterprise unified payments", "threat": "high", "share": "~18%"},
            {"name": "Braintree/PayPal", "pos": "Consumer + SMB", "threat": "medium", "share": "~15%"},
            {"name": "Square/Block", "pos": "SMB + hardware", "threat": "medium", "share": "~12%"},
            {"name": "Checkout.com", "pos": "Mid-market global", "threat": "medium", "share": "~8%"},
        ],
        "funding": "Private (pre-IPO)",
        "investors": ["Sequoia", "Andreessen Horowitz", "General Catalyst", "Fidelity"],
        "revenue": "$15B+ gross revenue, ~$3.5B net (2023 est.)",
        "growth": ["TPV $1T milestone", "40%+ YoY revenue growth (2022)", "Expanding financial services"],
    },
}

# Normalize all keys to lowercase
_DB = {k.lower(): v for k, v in MOCK_COMPANY_DATA.items()}


def search_company_info(company: str, aspect: str = "general") -> dict[str, Any]:
    """Return structured company data. aspect: general | news | products | financials"""
    key = company.lower().strip()
    data = _DB.get(key)
    if not data:
        # Generic fallback for unknown companies
        data = {
            "industry": "Technology",
            "founded": "Unknown",
            "hq": "Unknown",
            "model": "SaaS / B2B",
            "products": [f"{company} Core Platform", f"{company} API", f"{company} Analytics"],
            "news": [f"{company} announces new product launch", f"{company} raises Series B funding"],
            "strengths": ["Innovation", "Market timing", "Technical team"],
            "challenges": ["Market competition", "Scaling infrastructure", "Customer acquisition"],
        }

    if aspect == "news":
        return {"company": company, "news": data.get("news", []), "sources": ["TechCrunch", "Crunchbase", "Bloomberg"]}
    elif aspect == "products":
        return {"company": company, "products": data.get("products", []), "model": data.get("model", "Unknown")}
    elif aspect == "financials":
        return {
            "company": company,
            "funding": data.get("funding", "Unknown"),
            "investors": data.get("investors", []),
            "revenue": data.get("revenue", "Undisclosed"),
            "growth": data.get("growth", []),
        }
    else:
        return {
            "company": company,
            "industry": data.get("industry", ""),
            "founded": data.get("founded", ""),
            "hq": data.get("hq", ""),
            "business_model": data.get("model", ""),
            "products": data.get("products", []),
            "strengths": data.get("strengths", []),
            "challenges": data.get("challenges", []),
        }


def search_competitors(company: str, industry: str = "") -> dict[str, Any]:
    """Return competitor data for the company."""
    key = company.lower().strip()
    data = _DB.get(key, {})
    competitors = data.get("competitors", [
        {"name": "Competitor A", "pos": "Market leader", "threat": "high", "share": "30%"},
        {"name": "Competitor B", "pos": "Challenger brand", "threat": "medium", "share": "20%"},
        {"name": "Competitor C", "pos": "Niche player", "threat": "low", "share": "10%"},
    ])
    return {"company": company, "competitors": competitors, "market_size": "~$50B TAM"}


def search_market_trends(industry: str) -> dict[str, Any]:
    """Return current trends for a given industry."""
    trends_db = {
        "ai": [
            "Shift from GPT-4 level to reasoning models (o1/o3 class)",
            "Enterprise AI adoption accelerating past POC phase",
            "Agentic AI becoming the dominant deployment pattern",
            "Model commoditization driving infrastructure/tooling value",
            "Multimodal (vision + audio) becoming table stakes",
        ],
        "fintech": [
            "Embedded finance becoming mainstream in SaaS",
            "Stablecoin payment rails gaining regulatory clarity",
            "Real-time payments (FedNow) disrupting ACH incumbents",
            "AI-native fraud detection replacing rule-based systems",
            "B2B payments modernization still massive greenfield",
        ],
        "payments": [
            "BNPL consolidation after rapid growth phase",
            "Cross-border payments compression from fintechs",
            "Merchant acquiring moving to software-led models",
            "Stablecoin rails threatening traditional correspondent banking",
        ],
    }

    industry_key = industry.lower()
    for key in trends_db:
        if key in industry_key:
            return {"industry": industry, "trends": trends_db[key], "outlook": "Strong growth expected 2024-2027"}

    return {
        "industry": industry,
        "trends": ["Digital transformation accelerating", "AI integration across all verticals", "Consolidation in mature segments"],
        "outlook": "Mixed, sector-dependent",
    }


TOOL_DEFINITIONS = [
    {
        "name": "search_company_info",
        "description": "Search for detailed information about a company including its business model, products, news, strengths and challenges. Use aspect='general'|'news'|'products'|'financials'.",
        "input_schema": {
            "type": "object",
            "properties": {
                "company": {"type": "string", "description": "Company name to research"},
                "aspect": {
                    "type": "string",
                    "enum": ["general", "news", "products", "financials"],
                    "description": "Aspect of company to focus on",
                },
            },
            "required": ["company"],
        },
    },
    {
        "name": "search_competitors",
        "description": "Find competitors and competitive intelligence for a given company.",
        "input_schema": {
            "type": "object",
            "properties": {
                "company": {"type": "string", "description": "Company name"},
                "industry": {"type": "string", "description": "Industry vertical for broader context"},
            },
            "required": ["company"],
        },
    },
    {
        "name": "search_market_trends",
        "description": "Get current market trends and dynamics for a given industry or sector.",
        "input_schema": {
            "type": "object",
            "properties": {
                "industry": {"type": "string", "description": "Industry or sector to analyze (e.g. 'AI', 'fintech', 'payments')"}
            },
            "required": ["industry"],
        },
    },
]


def execute_tool(name: str, inputs: dict) -> str:
    """Dispatch tool calls to the right function and return JSON string."""
    if name == "search_company_info":
        result = search_company_info(**inputs)
    elif name == "search_competitors":
        result = search_competitors(**inputs)
    elif name == "search_market_trends":
        result = search_market_trends(**inputs)
    else:
        result = {"error": f"Unknown tool: {name}"}
    return json.dumps(result, indent=2)
