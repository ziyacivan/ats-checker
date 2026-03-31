from pydantic import BaseModel, Field


class ATSResult(BaseModel):
    score: int = Field(..., ge=0, le=100, description="ATS compatibility score 0-100")
    matched_keywords: list[str] = Field(
        default_factory=list,
        description="Keywords present in both the resume and the job description",
    )
    missing_keywords: list[str] = Field(
        default_factory=list,
        description="Important keywords from the job description not found in the resume",
    )
    strengths: list[str] = Field(
        default_factory=list,
        description="Resume strengths relevant to this specific role",
    )
    suggestions: list[str] = Field(
        default_factory=list,
        description="Actionable one-sentence improvements to increase the ATS score",
    )
    formatting_issues: list[str] = Field(
        default_factory=list,
        description=(
            "ATS-hostile formatting detected such as tables, multi-column layouts, "
            "text boxes, graphics, or non-standard section headings"
        ),
    )
    summary: str = Field(
        ...,
        description="One-paragraph human-readable assessment of the overall ATS compatibility",
    )
