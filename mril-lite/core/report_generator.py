from schemas.report_schema import FinalReport
from core.claim_extractor import extract_claims
from core.reviewer_engine import run_all_reviewers
from core.risk_engine import calculate_metrics

def generate_report(manuscript: str) -> FinalReport:
    """
    Main orchestration logic.
    1. Extract Claims
    2. Simulate reviewers
    3. Aggregate risk
    4. Compile FinalReport
    """
    
    # 1. Extraction
    extraction_output = extract_claims(manuscript)
    claims = extraction_output.claims
    
    # 2. Reviewer Simulation
    reviewer_analysis = run_all_reviewers(claims)
    
    # 3. Risk Aggregation
    exec_summary, risk_breakdown, action_plan = calculate_metrics(claims, reviewer_analysis)
    
    # 4. Compile
    return FinalReport(
        executive_summary=exec_summary,
        claims=claims,
        reviewer_analysis=reviewer_analysis,
        risk_breakdown=risk_breakdown,
        action_plan=action_plan
    )
