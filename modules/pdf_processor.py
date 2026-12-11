
import fitz


def extract_pdf_text(uploaded_file):

    document = fitz.open(
        stream=uploaded_file.getvalue(),
        filetype="pdf"
    )

    pages = []

    for page_number, page in enumerate(document):

        text = page.get_text("text")

        if text.strip():
            pages.append({
                "page": page_number + 1,
                "text": text.strip()
            })

    document.close()

    if not pages:
        raise ValueError(
            "No readable text found in this PDF. "
            "It may require OCR."
        )

    return pages


def split_into_chunks(pages, chunk_size=3000):

    chunks = []

    for page in pages:

        text = page["text"]

        for start in range(0, len(text), chunk_size):

            chunk = text[start:start + chunk_size]

            chunks.append({
                "page": page["page"],
                "text": chunk
            })

    return chunks


def get_full_text(pages):

    return "\n\n".join(
        f"Page {page['page']}:\n{page['text']}"
        for page in pages
    )
