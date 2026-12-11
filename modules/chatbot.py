
import re

from modules.ai_client import get_ai_response


def retrieve_relevant_chunks(question, chunks, top_k=4):

    stop_words = {
        "what", "is", "are", "the", "a", "an",
        "in", "of", "to", "and", "for", "how",
        "why", "can", "does", "explain", "describe"
    }

    question_words = {
        word.lower()
        for word in re.findall(r"\b\w+\b", question)
        if word.lower() not in stop_words
    }

    scored_chunks = []

    for chunk in chunks:

        chunk_words = {
            word.lower()
            for word in re.findall(r"\b\w+\b", chunk["text"])
        }

        score = len(question_words & chunk_words)

        scored_chunks.append((score, chunk))

    scored_chunks.sort(
        key=lambda item: item[0],
        reverse=True
    )

    relevant = [
        chunk
        for score, chunk in scored_chunks[:top_k]
        if score > 0
    ]

    return relevant


def answer_question(question, chunks):

    relevant_chunks = retrieve_relevant_chunks(
        question,
        chunks
    )

    if not relevant_chunks:
        return (
            "I couldn't find a relevant section in the "
            "uploaded PDF for this question."
        )

    context = "\n\n".join(
        f"Page {chunk['page']}:\n{chunk['text']}"
        for chunk in relevant_chunks
    )

    prompt = f"""
    Answer the student's question using the PDF content below.

    Instructions:
    - Explain in simple student-friendly language.
    - Be accurate and informative.
    - Do not invent information.
    - If the answer is not supported by the PDF, say so.
    - Mention relevant page numbers when possible.

    PDF CONTENT:
    {context}

    STUDENT QUESTION:
    {question}
    """

    return get_ai_response(
        prompt,
        "You are StudyMate AI, an academic tutor. "
        "Answer using the supplied document context."
    )
