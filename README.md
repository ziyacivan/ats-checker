# ATS Checker API

A production-grade AI-powered ATS (Applicant Tracking System) resume checker built with **[djangosdk](https://docs.djangosdk.com)** — a Django-native AI SDK. This project was created as a real-world showcase to demonstrate the capabilities of `djangosdk` with a meaningful, practical use case.

---

## What It Does

Submit a resume and a job description. The API returns a detailed ATS compatibility report:

- **Score** (0–100) — overall ATS match rating
- **Matched keywords** — terms present in both the resume and job description
- **Missing keywords** — important terms from the job description not found in the resume
- **Strengths** — resume aspects that are competitive for this role
- **Suggestions** — actionable, one-sentence improvements to raise the score
- **Formatting issues** — ATS-hostile formatting detected (tables, multi-column layouts, graphics, etc.)
- **Summary** — a concise human-readable assessment

---

## djangosdk Features Showcased

This project deliberately exercises the core pillars of `djangosdk`:

| Feature | Where used |
|---|---|
| **`Agent` class** | `ats/agents.py` — `ATSAgent` subclasses `Agent` with a custom system prompt, provider, and model |
| **`@tool` decorator** | `ats/tools.py` — `extract_keywords_from_job_description` is a `@tool` the agent calls automatically |
| **Structured output** | `ats/schemas.py` — `ATSResult` is a Pydantic `BaseModel`; set as `output_schema` on the agent so responses are validated instances |
| **Tool-calling loop** | The agent calls the keyword extraction tool first, then produces the final structured analysis — the full loop is handled by `djangosdk` transparently |
| **DRF class-based views** | `ats/views.py` — `ATSCheckView` extends DRF's `APIView`; file uploads and text input are both supported |
| **Gemini provider** | `config/settings.py` — configured via `AI_SDK["PROVIDERS"]["gemini"]`; model `gemini-2.5-flash` |
| **`AgentResponse`** | The view reads `response.structured` (Pydantic instance) and `response.usage` (token counts) |

### Tool-Calling Flow

```
POST /api/v1/ats/check/
         │
         ▼
   ATSCheckView (DRF APIView)
         │  validates input, builds prompt
         ▼
      ATSAgent.handle(prompt)
         │
         ├─► [Tool call] extract_keywords_from_job_description(job_description)
         │        returns structured JSON of required skills, bullet points, keywords
         │
         └─► [Final response] ATSResult (Pydantic)
                  score, matched_keywords, missing_keywords,
                  strengths, suggestions, formatting_issues, summary
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| AI SDK | [djangosdk](https://pypi.org/project/djangosdk/) `0.1.7+` |
| LLM | Google Gemini 2.5 Flash (`gemini/gemini-2.5-flash`) |
| Framework | Django 6.x |
| REST API | Django REST Framework |
| Package manager | [uv](https://docs.astral.sh/uv/) |
| Structured output | Pydantic v2 |

---

## Getting Started

### Prerequisites

- Python 3.11+
- A [Google AI Studio](https://aistudio.google.com/) API key (free tier available)
- [uv](https://docs.astral.sh/uv/) installed

### Installation

```bash
git clone https://github.com/ziyacivan/ats-checker.git
cd ats-checker

uv venv && source .venv/bin/activate
uv sync

cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```

### Run

```bash
python manage.py migrate
python manage.py runserver
```

### Usage

**JSON body:**
```bash
curl -X POST http://localhost:8000/api/v1/ats/check/ \
  -H "Content-Type: application/json" \
  -d '{
    "resume": "Jane Smith | Python Developer | 5 years Django, REST APIs, PostgreSQL, Docker, Git. Built microservices at Acme Corp.",
    "job_description": "Senior Python Developer — Django, REST API, PostgreSQL, Docker, Kubernetes, CI/CD, AWS. 3+ years required."
  }'
```

**File upload (multipart/form-data):**

Send `resume` as a `.txt` or `.pdf` file and `job_description` as a text field.

### Example Response

```json
{
  "score": 74,
  "matched_keywords": ["Python", "Django", "REST API", "PostgreSQL", "Docker", "Git"],
  "missing_keywords": ["Kubernetes", "CI/CD", "AWS"],
  "strengths": [
    "Strong Django and REST API experience directly matches the role",
    "PostgreSQL expertise aligns with data requirements"
  ],
  "suggestions": [
    "Add 'Kubernetes' to your Skills section under Container Orchestration.",
    "Mention any CI/CD tools used (GitHub Actions, Jenkins, etc.).",
    "Include AWS services you have worked with, even if indirectly."
  ],
  "formatting_issues": [],
  "summary": "Strong candidate with a solid Django and backend foundation. Missing cloud and orchestration keywords (Kubernetes, AWS, CI/CD) lower the ATS score. Adding these terms where accurate would push the score above 85.",
  "usage": {
    "prompt_tokens": 512,
    "completion_tokens": 310,
    "total_tokens": 822
  }
}
```

---

## Project Structure

```
ats-checker/
├── config/
│   ├── settings.py       # AI_SDK configuration (Gemini provider)
│   └── urls.py           # Root URL config → /api/v1/ats/
├── ats/
│   ├── agents.py         # ATSAgent — djangosdk Agent subclass
│   ├── schemas.py        # ATSResult — Pydantic output schema
│   ├── tools.py          # @tool: extract_keywords_from_job_description
│   ├── views.py          # ATSCheckView — DRF APIView
│   ├── serializers.py    # Request/response DRF serializers
│   └── urls.py           # /check/ endpoint
├── manage.py
└── pyproject.toml
```

---

## Configuration Reference

All AI settings live in `config/settings.py` under the `AI_SDK` dict:

```python
AI_SDK = {
    "DEFAULT_PROVIDER": "gemini",
    "DEFAULT_MODEL": "gemini-2.5-flash",
    "PROVIDERS": {
        "gemini": {
            "api_key": config("GEMINI_API_KEY"),
        },
    },
}
```

See the [djangosdk Configuration docs](https://docs.djangosdk.com/getting-started/configuration) for the full reference.

---

## About djangosdk

[djangosdk](https://github.com/ziyacivan/djangosdk) is a Django-native AI SDK that provides a unified, agent-centric abstraction over 12+ AI providers, built on top of [litellm](https://github.com/BerriAI/litellm).

- **Docs:** https://docs.djangosdk.com
- **PyPI:** https://pypi.org/project/djangosdk/
- **GitHub:** https://github.com/ziyacivan/djangosdk

---

## License

MIT
