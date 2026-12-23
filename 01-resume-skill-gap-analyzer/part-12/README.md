# Part 12: Upload a resume and read its text

**Project:** AI Resume Skill-Gap Analyzer | **Day 12 of 21** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Upload a PDF or text resume, check it safely and take the text out of it.

After this part you can:

- Accept file uploads
- Check file type and size
- Extract text from a PDF

## The idea in simple words

Uploading is like airport security. We check the size and type of the bag first, and only then open it to see what is inside.

- **request.FILES:** Uploaded files arrive here, not in request.POST.
- **PDF parser:** A library that reads text from a PDF. We use pypdf.
- **Service file:** A plain Python file for logic, so views stay short.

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

Open http://127.0.0.1:8000/resumes/upload/ in your browser.

## Build it yourself, step by step

1. Run `pip install pypdf` and add it to `requirements.txt`.
2. Set `MEDIA_ROOT` in settings.
3. Create the `Resume` model and migrate.
4. Write `services/resume_reader.py`.
5. Create the form, views, URLs and templates.
6. Test with `samples/sample_resume.pdf`.

## Files in this part

| File | Status |
|---|---|
| `analyzer/admin.py` | changed |
| `analyzer/forms.py` | changed |
| `analyzer/migrations/0003_resume.py` | new |
| `analyzer/models.py` | changed |
| `analyzer/services/__init__.py` | new |
| `analyzer/services/resume_reader.py` | new |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/templates/analyzer/resume_detail.html` | new |
| `analyzer/templates/analyzer/resume_list.html` | new |
| `analyzer/urls.py` | changed |
| `analyzer/views.py` | changed |
| `config/settings.py` | changed |
| `requirements.txt` | changed |
| `samples/sample_resume.pdf` | new |
| `samples/sample_resume.txt` | new |

## Code explained

### Get text from the file

`analyzer/services/resume_reader.py`

```python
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
```

- The file type decides how we read it.
- `seek(0)` goes back to the start of the file.
- Very little text usually means a scanned photo.

### Check the upload

`analyzer/forms.py`

```python
def clean_file(self):
    file = self.cleaned_data["file"]
    if file.size > MAX_UPLOAD_SIZE:
        raise forms.ValidationError("The file is bigger than 2 MB.")
    try:
        self.instance.text = read_resume(file)
    except ResumeError as error:
        raise forms.ValidationError(str(error))
    return file
```

- Big files are refused.
- Reading errors become friendly form errors.

### The upload view

`analyzer/views.py`

```python
def resume_upload(request):
    form = ResumeForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        resume = form.save(commit=False)
        resume.owner = request.user
        resume.save()
        messages.success(request, "Resume uploaded and read.")
        return redirect("resume_detail", pk=resume.pk)
```

- Remember to pass `request.FILES`.
- The owner is always the logged-in user.

## Expected output

- Uploading the sample PDF shows its text
- A photo file is refused with a clear message
- Files are saved inside `media/resumes/`

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `This field is required` for the file | Add `enctype="multipart/form-data"` to the form tag. |
| PDF gives no text | It is a scanned photo. Use a PDF made from Word or Google Docs. |
| The saved file is empty | Call `uploaded_file.seek(0)` after reading. |

## Quick quiz

1. Where does Django put uploaded files in a request?

   <details><summary>Answer</summary>request.FILES</details>

2. Why limit the file size?

   <details><summary>Answer</summary>Very large files can slow down or fill the server.</details>

3. Why do we not serve the media folder publicly?

   <details><summary>Answer</summary>Resumes contain private details such as phone numbers.</details>

---

Next: [Part 13](../part-13/README.md)
