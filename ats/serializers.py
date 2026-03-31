from rest_framework import serializers


class ATSCheckRequestSerializer(serializers.Serializer):
    resume = serializers.CharField(
        min_length=50,
        help_text="Plain text content of the resume (minimum 50 characters).",
    )
    job_description = serializers.CharField(
        min_length=50,
        help_text="Plain text content of the job description (minimum 50 characters).",
    )


class ATSResultSerializer(serializers.Serializer):
    score = serializers.IntegerField(min_value=0, max_value=100)
    matched_keywords = serializers.ListField(child=serializers.CharField())
    missing_keywords = serializers.ListField(child=serializers.CharField())
    strengths = serializers.ListField(child=serializers.CharField())
    suggestions = serializers.ListField(child=serializers.CharField())
    formatting_issues = serializers.ListField(child=serializers.CharField())
    summary = serializers.CharField()
    usage = serializers.DictField(required=False, default=dict)
