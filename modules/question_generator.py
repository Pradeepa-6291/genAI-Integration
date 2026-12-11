
import json
import re

from modules.ai_client import get_ai_response


def extract_json(response):

    # Remove optional Markdown code fences.
    response = re.sub(
        r"```(?:json)?",
        "",
        response,
        flags=re.IGNORECASE
    ).replace("```", "").strip()

    match = re.search(r"\[[\s\S]*\]", response)

    if not match:
        raise ValueError("AI did not return valid JSON.")

    return json.loads(match.group())


def generate_mcqs(text, number=5, difficulty="Medium"):

    prompt = f"""
    Generate exactly {number} multiple-choice questions
    from this study material.

    Difficulty: {difficulty}

    Return only a JSON array in this format:

    [
      {{
        "question": "Question here",
        "options": {{
          "A": "Option A",
          "B": "Option B",
          "C": "Option C",
          "D": "Option D"
        }},
        "answer": "A",
        "explanation": "Explanation here"
      }}
    ]

    Rules:
    - Generate questions only from the given material.
    - Each question must have four options.
    - Only one option must be correct.
    - The answer must be A, B, C or D.
    - Do not include Markdown code fences.

    STUDY MATERIAL:
    {text[:16000]}
    """

    response = get_ai_response(
        prompt,
        "You are an accurate academic question generator."
    )

    questions = extract_json(response)

    if len(questions) != number:
        raise ValueError(
            f"Expected {number} questions but received "
            f"{len(questions)}. Please try again."
        )

    for question in questions:

        if not all(
            key in question
            for key in [
                "question",
                "options",
                "answer",
                "explanation"
            ]
        ):
            raise ValueError("Invalid question format.")

        if set(question["options"].keys()) != {"A", "B", "C", "D"}:
            raise ValueError("Each question needs four options.")

        if question["answer"] not in {"A", "B", "C", "D"}:
            raise ValueError("Invalid correct answer.")

    return questions


def generate_flashcards(text):

    prompt = f"""
    Generate 10 flashcards from this study material.

    Return only JSON in this format:

    [
      {{
        "front": "Question or concept",
        "back": "Answer or explanation"
      }}
    ]

    Make the cards useful for quick revision.

    STUDY MATERIAL:
    {text[:16000]}
    """

    response = get_ai_response(prompt)

    cards = extract_json(response)

    for card in cards:
        if "front" not in card or "back" not in card:
            raise ValueError("Invalid flashcard format.")

    return cards


def generate_exam_questions(text):

    prompt = f"""
    Generate examination questions from the study material.

    Include:
    - Five 2-mark questions with answers.
    - Five 5-mark questions with answer outlines.
    - Three 10-mark questions with detailed answer outlines.

    Organize them under separate headings.

    Use only the provided study material.

    STUDY MATERIAL:
    {text[:16000]}
    """

    return get_ai_response(
        prompt,
        "You are an experienced university examination tutor."
    )
