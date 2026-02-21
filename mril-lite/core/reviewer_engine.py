import os
import time
import json
from groq import Groq
from typing import List
from schemas.report_schema import Claim, ReviewerAnalysisItem, SinglePersonaReviewOutput
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None

PERSONAS = {
    "A": {
        "name": "Theoretical Rigor",
        "focus": "Logical soundness, proof completeness, assumption validity"
    },
    "B": {
        "name": "Experimental Rigor",
        "focus": "Empirical validation, dataset quality, reproducibility"
    },
    "C": {
        "name": "Impact & Novelty",
        "focus": "Differentiation, significance, practical value"
    }
}

def simulate_reviewer(persona_id: str, claims: List[Claim]) -> SinglePersonaReviewOutput:
    persona = PERSONAS[persona_id]
    
    claims_json = [claim.model_dump() for claim in claims]
    claims_str = json.dumps(claims_json)
    
    prompt = f"""
    You are Reviewer {persona_id} - {persona['name']}.
    Your focus is: {persona['focus']}
    
    Evaluate each of the following claims independently based on your focus area.
    
    For each claim provide:
    - weakness
    - severity (1-5, where 5 is most severe)
    - rejection_risk (0.0-1.0, where 1.0 is highest risk)
    - suggested_fix (specific, actionable)
    
    Return strictly valid JSON matching this schema exactly:
    {{
        "claim_reviews": [
            {{
                "claim_id": "string",
                "reviews": [
                    {{
                        "reviewer": "A",
                        "focus_area": "string",
                        "weakness": "string",
                        "severity": 3,
                        "rejection_risk": 0.5,
                        "suggested_fix": "string"
                    }}
                ]
            }}
        ]
    }}
    No commentary. JSON only.
    
    Claims to review:
    {claims_str}
    """
    
    if not client:
        raise Exception("Missing GROQ_API_KEY configuration.")
        
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an expert reviewer. You strictly output JSON."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.2
    )
    
    content = response.choices[0].message.content
    return SinglePersonaReviewOutput.model_validate_json(content)

def run_all_reviewers(claims: List[Claim]) -> List[ReviewerAnalysisItem]:
    if not claims:
        return []
        
    responses = {}
    
    # Run sequentially for simplicity and stability in MVP
    for persona_id in PERSONAS.keys():
        # Retry mechanism for 429 Quota limits
        max_retries = 3
        for attempt in range(max_retries):
            try:
                reviewer_output = simulate_reviewer(persona_id, claims)
                responses[persona_id] = reviewer_output.claim_reviews
                break
            except Exception as e:
                if "429" in str(e).lower() or "rate" in str(e).lower():
                    if attempt < max_retries - 1:
                        time.sleep(5 * (attempt + 1))  # Exponential backoff
                        continue
                raise e # Re-raise if not 429 or max retries hit
        
        # Add a small delay between successful calls to prevent bursting the API
        time.sleep(2)
        
    # Aggregate into the final List[ReviewerAnalysisItem] schema format
    # which groups all reviews by claim_id
    aggregated: dict[str, ReviewerAnalysisItem] = {}
    
    for claim in claims:
        aggregated[claim.id] = ReviewerAnalysisItem(claim_id=claim.id, reviews=[])
        
    for persona_id, review_list in responses.items():
        for review_item in review_list:
            if review_item.claim_id in aggregated:
                # Add the reviewer ID explicitly, although the model might not have
                for r in review_item.reviews:
                    r.reviewer = persona_id
                aggregated[review_item.claim_id].reviews.extend(review_item.reviews)
                
    return list(aggregated.values())
