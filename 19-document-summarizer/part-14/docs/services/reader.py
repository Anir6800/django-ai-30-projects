"""Turns an uploaded PDF, Word or text file into plain text."""
import logging
import re
import zipfile

from docx import Document as WordFile
from pypdf import PdfReader

MAX_SIZE = 4 * 1024 * 1024  # 4 MB
MAX_PAGES = 30
MAX_LETTERS = 60000
MAX_UNZIPPED = 20 * 1024 * 1024


# pypdf prints a warning for every damaged PDF. Our page already explains the problem.
logging.getLogger("pypdf").setLevel(logging.CRITICAL)


class ReadError(Exception):
    """A problem we can explain to the user."""


def read_document(file):
    if file.size > MAX_SIZE:
        raise ReadError("The file is bigger than 4 MB.")
    ending = file.name.lower().rsplit(".", 1)[-1]
    readers = {"pdf": read_pdf, "docx": read_docx, "txt": read_txt}
    if ending not in readers:
        raise ReadError("Please upload a PDF, DOCX or TXT file.")
    try:
        text = readers[ending](file).replace("\x00", "").strip()
    except ReadError:
        raise
    except Exception as error:  # damaged, renamed or password-protected files
        raise ReadError("This file cannot be read. Try another file.") from error
    file.seek(0)  # go back to the start so Django can save the file
    if len(text.split()) < 50:
        raise ReadError("We found fewer than 50 words. A scanned photo has no text to read.")
    if len(text) > MAX_LETTERS:
        raise ReadError("The document is too long. Please upload one chapter.")
    return text


def read_pdf(file):
    pages = PdfReader(file).pages
    if len(pages) > MAX_PAGES:
        raise ReadError(f"Please upload a PDF of {MAX_PAGES} pages or less.")
    return join_lines("\n".join(page.extract_text() or "" for page in pages))


def join_lines(text):
    """A PDF cuts every line at the page edge. We join the long lines again."""
    result = ""
    for line in text.splitlines():
        line = line.strip()
        # A short line, or a line with a full stop, is the end of a paragraph.
        ends = len(line) < 60 or line.endswith((".", "!", "?"))
        result += line + ("\n" if ends else " ")
    return re.sub(r"\n{3,}", "\n\n", result)


def read_docx(file):
    # A DOCX file is a zip. A small zip can hide a huge file, so we check first.
    with zipfile.ZipFile(file) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNZIPPED:
            raise ReadError("This Word file is too big inside.")
    file.seek(0)
    parts = [part.text for part in WordFile(file).paragraphs]
    return "\n\n".join(part for part in parts if part.strip())


def read_txt(file):
    return file.read().decode("utf-8-sig")
