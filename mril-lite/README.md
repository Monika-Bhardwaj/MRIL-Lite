# Meta-Review Intelligence Layer (MRIL-Lite)

MRIL-Lite is an AI-powered pre-review system that accepts a manuscript, extracts claims, simulates multiple reviewer personas (Theoretical, Experimental, Impact), and aggregates a structured quantitative risk report.

## Setup

1. Create a virtual environment and install dependencies:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Set your Google Gemini API key:
Create a `.env` file in the root directory:
```
GEMINI_API_KEY=your_api_key_here
```

3. Run the Backend API (FastAPI):
```bash
uvicorn app.main:app --reload --port 8000
```

4. Run the Frontend App (Streamlit):
```bash
streamlit run frontend/streamlit_app.py
```

## Architecture

*   **`schemas/`**: Pydantic models for structured output.
*   **`core/`**: Deep reasoning logic (claim extraction, reviewer personas, risk engine).
*   **`app/`**: FastAPI backend exposing `/evaluate`.
*   **`frontend/`**: Streamlit application UI.
