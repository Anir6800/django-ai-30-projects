"""Turns an uploaded resume into plain text."""
from pypdf import PdfReader

MAX_PAGES = 10


class ResumeError(Exception):
    """A problem we can explain to the user."""


def read_resume(uploaded_file):
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        text = _read_pdf(uploaded_file)
    elif name.endswith(".txt"):
        text = uploaded_file.read().decode("utf-8", errors="ignore")
    else:
        raise ResumeError("Please upload a PDF or TXT file.")
    uploaded_file.seek(0)  # go back to the start so Django can save the file

    text = text.replace("\x00", "").strip()
    if len(text) < 30:
        raise ResumeError("No text found. A scanned photo saved as PDF will not work.")
    return text


def _read_pdf(uploaded_file):
    try:
        pages = PdfReader(uploaded_file).pages
        if len(pages) > MAX_PAGES:
            raise ResumeError(f"Please upload a resume of {MAX_PAGES} pages or less.")
        return "\n".join(page.extract_text() or "" for page in pages)
    except ResumeError:
        raise
    except Exception as error:  # damaged or password-protected files
        raise ResumeError("This PDF cannot be read. Try another file.") from error
