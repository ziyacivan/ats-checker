import io

from pypdf import PdfReader
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .agents import ATSAgent
from .serializers import ATSCheckRequestSerializer, ATSResultSerializer


def _extract_text(upload) -> str:
    name = getattr(upload, "name", "") or ""
    raw = upload.read()
    if name.lower().endswith(".pdf") or raw[:4] == b"%PDF":
        reader = PdfReader(io.BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return raw.decode("utf-8", errors="ignore").replace("\x00", "")


class ATSCheckView(APIView):
    def post(self, request):
        # Resolve resume text: accept a file upload (any field name ending in 'resume'
        # or named 'resume_file') or a plain text field named 'resume'.
        resume_text = None

        resume_file = request.FILES.get("resume_file") or request.FILES.get("resume")
        if resume_file:
            resume_text = _extract_text(resume_file)

        # Build a mutable data dict to pass to the serializer
        data = {
            "resume": resume_text or request.data.get("resume", ""),
            "job_description": request.data.get("job_description", ""),
        }

        req_serializer = ATSCheckRequestSerializer(data=data)
        if not req_serializer.is_valid():
            return Response(req_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated = req_serializer.validated_data
        prompt = (
            f"RESUME:\n{validated['resume']}\n\n"
            f"JOB DESCRIPTION:\n{validated['job_description']}"
        )

        try:
            agent = ATSAgent()
            response = agent.handle(prompt)
        except Exception as exc:
            return Response(
                {"detail": f"AI provider error: {exc}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        result = response.structured.model_dump()
        result["usage"] = (
            {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }
            if response.usage
            else {}
        )

        out_serializer = ATSResultSerializer(data=result)
        out_serializer.is_valid(raise_exception=True)
        return Response(out_serializer.validated_data, status=status.HTTP_200_OK)
