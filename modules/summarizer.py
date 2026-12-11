
from modules.ai_client import get_ai_response


def generate_summary(text):

    prompt = f"""
    You are an expert academic tutor.

    Summarize the following study material.

    Include:
    1. Chapter overview
    2. Important concepts
    3. Key definitions
    4. Important points
    5. Exam preparation notes
    6. Short conclusion

    Use clear headings and bullet points.
    Explain difficult concepts in simple language.

    STUDY MATERIAL:
    {text[:18000]}
    """

    return get_ai_response(
        prompt,
        "You are a helpful academic study assistant. "
        "Use only the supplied material."
    )
