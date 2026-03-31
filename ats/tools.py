import json
import re

from djangosdk.tools.decorator import tool


@tool
def extract_keywords_from_job_description(job_description: str) -> str:
    """
    Parses a job description and extracts structured information: bullet points,
    required qualifications, preferred qualifications, and detected skill keywords.
    Returns a JSON string. Call this BEFORE scoring the resume to ensure no
    important keyword or requirement is missed during the analysis.
    """
    lines = [line.strip() for line in job_description.splitlines() if line.strip()]

    bullet_lines = [line for line in lines if re.match(r"^[-•*\u2022]|\d+\.", line)]

    required_section: list[str] = []
    preferred_section: list[str] = []
    current_section = None

    for line in lines:
        lower = line.lower()
        if any(kw in lower for kw in ("required", "must have", "minimum")):
            current_section = "required"
        elif any(kw in lower for kw in ("preferred", "nice to have", "bonus", "plus")):
            current_section = "preferred"

        if re.match(r"^[-•*\u2022]|\d+\.", line):
            if current_section == "required":
                required_section.append(line)
            elif current_section == "preferred":
                preferred_section.append(line)

    tech_pattern = re.compile(
        r"\b("
        r"Python|Django|Flask|FastAPI|Node\.?js|React|Vue|Angular|TypeScript|JavaScript|"
        r"Java|Go|Rust|C\+\+|C#|Ruby|PHP|Swift|Kotlin|Scala|"
        r"PostgreSQL|MySQL|MongoDB|Redis|Elasticsearch|SQLite|"
        r"Docker|Kubernetes|AWS|GCP|Azure|Terraform|Ansible|"
        r"CI/CD|GitHub|GitLab|Jenkins|Linux|REST|GraphQL|gRPC|"
        r"Machine Learning|Deep Learning|TensorFlow|PyTorch|Pandas|NumPy|"
        r"Agile|Scrum|Jira|Confluence"
        r")\b",
        re.IGNORECASE,
    )
    detected_skills = list({m.group() for m in tech_pattern.finditer(job_description)})

    return json.dumps(
        {
            "total_lines": len(lines),
            "bullet_points_found": len(bullet_lines),
            "required_qualifications": required_section[:15],
            "preferred_qualifications": preferred_section[:15],
            "detected_tech_keywords": sorted(detected_skills),
        },
        ensure_ascii=False,
    )
