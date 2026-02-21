from typing import List, Literal
from pydantic import BaseModel, Field

class ExecutiveSummary(BaseModel):
    acceptance_probability: float
    risk_level: Literal["Low", "Medium", "High"]
    primary_risk_drivers: List[str]

class Claim(BaseModel):
    id: str
    text: str
    type: Literal["Novelty", "Methodological", "Theoretical", "Experimental", "Comparative"]
    section: str

class ClaimsExtractionOutput(BaseModel):
    claims: List[Claim]

class Review(BaseModel):
    reviewer: Literal["A", "B", "C"]
    focus_area: str
    weakness: str
    severity: int = Field(ge=1, le=5)
    rejection_risk: float = Field(ge=0, le=1)
    suggested_fix: str

class ReviewerAnalysisItem(BaseModel):
    claim_id: str
    reviews: List[Review]

class SinglePersonaReviewOutput(BaseModel):
    claim_reviews: List[ReviewerAnalysisItem]

class RiskBreakdown(BaseModel):
    novelty_risk: float
    methodology_risk: float
    experimental_risk: float
    clarity_risk: float

class ActionItem(BaseModel):
    priority_rank: int
    claim_id: str
    recommended_action: str

class FinalReport(BaseModel):
    executive_summary: ExecutiveSummary
    claims: List[Claim]
    reviewer_analysis: List[ReviewerAnalysisItem]
    risk_breakdown: RiskBreakdown
    action_plan: List[ActionItem]
