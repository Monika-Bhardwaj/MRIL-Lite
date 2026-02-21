from typing import List, Tuple
from schemas.report_schema import Claim, ReviewerAnalysisItem, RiskBreakdown, ExecutiveSummary, ActionItem

def calculate_metrics(claims: List[Claim], reviewer_analysis: List[ReviewerAnalysisItem]) -> Tuple[ExecutiveSummary, RiskBreakdown, List[ActionItem]]:
    all_risks = []
    
    # Dictionaries to accumulate risk by claim type
    risk_by_type = {
        "Novelty": [],
        "Methodological": [],
        "Theoretical": [],
        "Experimental": [],
        "Comparative": []
    }
    
    # Build a lookup for claim type and calculate average risk per claim
    claim_type_map = {c.id: c.type for c in claims}
    claim_risk_map = {}
    
    # Collect all risks and populate risk_by_type
    for item in reviewer_analysis:
        claim_id = item.claim_id
        c_type = claim_type_map.get(claim_id, "Theoretical")
        
        if not item.reviews:
            continue
            
        claim_risks = [r.rejection_risk for r in item.reviews]
        avg_claim_risk = sum(claim_risks) / len(claim_risks) if claim_risks else 0.0
        
        claim_risk_map[claim_id] = avg_claim_risk
        all_risks.extend(claim_risks)
        
        if c_type in risk_by_type:
            risk_by_type[c_type].extend(claim_risks)
            
    # Calculate Overall Metrics
    overall_rejection_risk = sum(all_risks) / len(all_risks) if all_risks else 0.0
    acceptance_probability = max(0.0, 1.0 - overall_rejection_risk)
    
    if acceptance_probability > 0.7:
        risk_level = "Low"
    elif acceptance_probability >= 0.4:
        risk_level = "Medium"
    else:
        risk_level = "High"
        
    # Helpers for averaging safely
    def avg_safely(lst: List[float]) -> float:
        return sum(lst) / len(lst) if lst else 0.0

    # Map categories to the requested RiskBreakdown structure
    # theoretical and comparative risks are merged into clarity_risk as a fallback construct mapping
    theoretical_risks = risk_by_type["Theoretical"] + risk_by_type["Comparative"]
    
    risk_breakdown = RiskBreakdown(
        novelty_risk=avg_safely(risk_by_type["Novelty"]),
        methodology_risk=avg_safely(risk_by_type["Methodological"]),
        experimental_risk=avg_safely(risk_by_type["Experimental"]),
        clarity_risk=avg_safely(theoretical_risks)
    )
    
    # Primary Risk Drivers
    primary_drivers = []
    if risk_breakdown.novelty_risk > 0.5: primary_drivers.append("Low Novelty")
    if risk_breakdown.methodology_risk > 0.5: primary_drivers.append("Flawed Methodology")
    if risk_breakdown.experimental_risk > 0.5: primary_drivers.append("Weak Empirical Validation")
    if risk_breakdown.clarity_risk > 0.5: primary_drivers.append("Lack of Clarity or Logic")
    if not primary_drivers:
        primary_drivers.append("Minor issues across multiple areas")

    exec_summary = ExecutiveSummary(
        acceptance_probability=round(acceptance_probability, 2),
        risk_level=risk_level,
        primary_risk_drivers=primary_drivers
    )
    
    # Action Plan: Top 3 highest risk claims
    sorted_claims = sorted(claim_risk_map.items(), key=lambda x: x[1], reverse=True)
    top_claims_ids = [c[0] for c in sorted_claims[:3]]
    
    # Build recommended actions for these top claims based on reviewer critiques
    action_plan = []
    rank = 1
    for cid in top_claims_ids:
        # Find the most severe review for this claim to extract a suggested fix
        best_fix = "Review the claim details for necessary revisions."
        max_severity = -1
        for item in reviewer_analysis:
            if item.claim_id == cid:
                for r in item.reviews:
                    if r.severity > max_severity:
                        max_severity = r.severity
                        best_fix = r.suggested_fix
                        
        action_plan.append(ActionItem(
            priority_rank=rank,
            claim_id=cid,
            recommended_action=best_fix
        ))
        rank += 1
        
    return exec_summary, risk_breakdown, action_plan
