import os
import time
from groq import Groq
from schemas.report_schema import ClaimsExtractionOutput
from dotenv import load_dotenv

load_dotenv()

# Configure the API key using environment variable
api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None

def extract_claims(manuscript: str) -> ClaimsExtractionOutput:
    prompt = """
    Extract atomic claims from the following manuscript.
    Each claim must be:
    - Self-contained
    - Independently evaluable
    - Explicitly stated

    Classify into ONE of the following types:
    - Novelty
    - Methodological
    - Theoretical
    - Experimental
    - Comparative

    Return strictly valid JSON matching this schema exactly:
    {{
        "claims": [
            {{
                "id": "string",
                "text": "string",
                "type": "Novelty",
                "section": "string"
            }}
        ]
    }}
    No commentary. No explanation. JSON only.
    
    Manuscript:
    {manuscript}
    """
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            if not client:
                raise Exception("Missing GROQ_API_KEY configuration.")
                
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that strictly outputs JSON."},
                    {"role": "user", "content": prompt.format(manuscript=manuscript)}
                ],
                response_format={"type": "json_object"},
                temperature=0.1
            )
            content = response.choices[0].message.content
            return ClaimsExtractionOutput.model_validate_json(content)
        except Exception as e:
            if "429" in str(e).lower() or "rate" in str(e).lower():
                if attempt < max_retries - 1:
                    time.sleep(5 * (attempt + 1))
                    continue
            raise e
