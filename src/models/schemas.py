from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ResearchDepth(str, Enum):
    QUICK = "quick"
    STANDARD = "standard"
    DEEP = "deep"


class ResearchTask(BaseModel):
    task_id: str
    agent_type: str
    query: str
    priority: int = Field(default=1, ge=1, le=5)


class ResearchPlan(BaseModel):
    company: str
    focus: str
    tasks: list[ResearchTask]
    rationale: str


class CompanyProfile(BaseModel):
    name: str
    industry: str
    founded: Optional[str] = None
    headquarters: Optional[str] = None
    business_model: str
    key_products: list[str]
    recent_news: list[str]
    strengths: list[str]
    challenges: list[str]
    sources_searched: list[str]


class Competitor(BaseModel):
    name: str
    positioning: str
    key_differentiators: list[str]
    estimated_market_share: Optional[str] = None
    threat_level: str  # low / medium / high


class CompetitiveAnalysis(BaseModel):
    direct_competitors: list[Competitor]
    indirect_competitors: list[str]
    market_position: str
    competitive_advantages: list[str]
    competitive_threats: list[str]
    market_dynamics: str


class FinancialSignals(BaseModel):
    funding_stage: Optional[str] = None
    known_investors: list[str]
    revenue_signals: str
    growth_indicators: list[str]
    burn_rate_signals: Optional[str] = None
    valuation_estimates: Optional[str] = None
    financial_health_summary: str


class IntelligenceReport(BaseModel):
    company: str
    research_focus: str
    executive_summary: str
    company_profile: CompanyProfile
    competitive_landscape: CompetitiveAnalysis
    financial_signals: FinancialSignals
    key_opportunities: list[str]
    key_risks: list[str]
    strategic_recommendations: list[str]
    confidence_score: float = Field(ge=0.0, le=1.0)
    data_gaps: list[str]
    generated_at: str


class ReviewFeedback(BaseModel):
    overall_quality: str  # excellent / good / needs_improvement
    score: float = Field(ge=0.0, le=10.0)
    strengths: list[str]
    gaps: list[str]
    suggested_improvements: list[str]
    approved: bool
