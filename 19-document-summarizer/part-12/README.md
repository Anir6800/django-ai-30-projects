# Part 12: Upload PDF, Word and text files

**Project:** Smart Document Summarizer | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Accept a document, read its text safely, and keep the original file private.

After this part you can:

- Read text from PDF and DOCX files
- Refuse damaged, fake and very big files
- Serve a private file through a view

## The idea in simple words

An office clerk accepts letters, printed pages and forms. Each paper is different, but the clerk types all of them into the same register. Our reader changes three file types into one plain text.

- **Parser:** A library that understands a file type. We use pypdf and python-docx.
- **DOCX:** A Word file. It is really a zip file with text files inside.
- **Private media:** The file has no public address. A view checks the owner first.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/documents/upload/ in your browser.

## Build it yourself, step by step

1. Install `pypdf` and `python-docx`.
2. Set `MEDIA_ROOT`, add the `file` field and migrate.
3. Write `services/reader.py`.
4. Create `UploadForm` and the upload view.
5. Add the `document_file` view for downloads.
6. Test the three files in the `samples` folder.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `docs/forms.py` | changed |
| `docs/migrations/0003_file.py` | new |
| `docs/models.py` | changed |
| `docs/services/__init__.py` | new |
| `docs/services/reader.py` | new |
| `docs/templates/docs/base.html` | changed |
| `docs/templates/docs/document_detail.html` | changed |
| `docs/urls.py` | changed |
| `docs/views.py` | changed |
| `requirements.txt` | changed |
| `samples/sample_document.docx` | new |
| `samples/sample_document.pdf` | new |
| `samples/sample_document.txt` | new |

## Code explained

### Choose the right reader

`docs/services/reader.py`

```python
readers = {"pdf": read_pdf, "docx": read_docx, "txt": read_txt}
if ending not in readers:
    raise ReadError("Please upload a PDF, DOCX or TXT file.")
try:
    text = readers[ending](file).replace("\x00", "").strip()
except ReadError:
    raise
except Exception as error:  # damaged, renamed or password-protected files
    raise ReadError("This file cannot be read. Try another file.") from error
```

- The file ending selects one function.
- Any strange file ends in a friendly error, not a crash.

### Repair PDF lines

`docs/services/reader.py`

```python
def join_lines(text):
    """A PDF cuts every line at the page edge. We join the long lines again."""
    result = ""
    for line in text.splitlines():
        line = line.strip()
        # A short line, or a line with a full stop, is the end of a paragraph.
        ends = len(line) < 60 or line.endswith((".", "!", "?"))
        result += line + ("\n" if ends else " ")
    return re.sub(r"\n{3,}", "\n\n", result)
```

- PDF lines end at the page edge, not at the end of a sentence.
- Short lines are often headings, so they stay alone.

### Open a Word file safely

`docs/services/reader.py`

```python
def read_docx(file):
    # A DOCX file is a zip. A small zip can hide a huge file, so we check first.
    with zipfile.ZipFile(file) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNZIPPED:
            raise ReadError("This Word file is too big inside.")
    file.seek(0)
    parts = [part.text for part in WordFile(file).paragraphs]
    return "\n\n".join(part for part in parts if part.strip())
```

- We check the unzipped size before reading.
- `seek(0)` goes back to the start of the file.

## Expected output

- All three sample files give the same words
- A photo renamed to `.pdf` shows an error
- Uploaded files are saved in `media/documents/`

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `No module named 'docx'` | Install `python-docx`. The package `docx` is a different one. |
| `We found fewer than 50 words` | The PDF is a scan. Use a PDF whose text you can select. |
| An old `.doc` file is refused | Open it in Word and save it as `.docx`. |

## Quick quiz

1. Why is a renamed photo refused?

   <details><summary>Answer</summary>The PDF library tries to read it and fails, so we show an error.</details>

2. What is inside a DOCX file?

   <details><summary>Answer</summary>A zip with XML text files.</details>

3. Why do we check the size inside the zip?

   <details><summary>Answer</summary>A tiny zip can become a huge file and fill the memory.</details>

---

Next: [Part 13](../part-13/README.md)
