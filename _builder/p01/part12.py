T = "analyzer/templates/analyzer/"

def make_pdf(path):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(path), pagesize=A4, invariant=1)
    y = 800
    for i, line in enumerate(SAMPLE.strip().splitlines()):
        c.setFont("Helvetica-Bold" if i == 0 or line.isupper() else "Helvetica", 16 if i == 0 else 11)
        c.drawString(60, y, line); y -= 20
    c.save()

SAMPLE = '''
Asha Sample
Computer Engineering student (this is a made-up person)

SKILLS
Python, HTML5, CSS, Bootstrap, JavaScript, SQL, Git, Excel

PROJECTS
College Event Website: built with HTML, CSS and Bootstrap.
Library Fine Calculator: a Python program that uses SQLite.

EDUCATION
B.E. in Computer Engineering, 2027

STRENGTHS
Teamwork, communication
'''

def code(o):
    M, V, F = "analyzer/models.py", "analyzer/views.py", "analyzer/forms.py"
    o.append("requirements.txt", "pypdf>=5.0\n")
    o.append("config/settings.py", '''
# Uploaded files. We never serve this folder publicly because resumes are private.
MEDIA_ROOT = BASE_DIR / 'media'
''')
    o.append(M, '''

class Resume(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resumes"
    )
    title = models.CharField(max_length=120, help_text="Example: My fresher resume")
    file = models.FileField(upload_to="resumes/", help_text="PDF or TXT, up to 2 MB")
    text = models.TextField(editable=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "analyzer", "-n", "resume")
    o.write("analyzer/services/__init__.py", "")
    o.write("analyzer/services/resume_reader.py", '''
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

    text = text.replace("\\x00", "").strip()
    if len(text) < 30:
        raise ResumeError("No text found. A scanned photo saved as PDF will not work.")
    return text


def _read_pdf(uploaded_file):
    try:
        pages = PdfReader(uploaded_file).pages
        if len(pages) > MAX_PAGES:
            raise ResumeError(f"Please upload a resume of {MAX_PAGES} pages or less.")
        return "\\n".join(page.extract_text() or "" for page in pages)
    except ResumeError:
        raise
    except Exception as error:  # damaged or password-protected files
        raise ResumeError("This PDF cannot be read. Try another file.") from error
''')
    o.replace(F, "import JobDescription\n", "import JobDescription, Resume\nfrom .services.resume_reader import ResumeError, read_resume\n\nMAX_UPLOAD_SIZE = 2 * 1024 * 1024  # 2 MB\n")
    o.append(F, '''

class ResumeForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Resume
        fields = ["title", "file"]

    def clean_file(self):
        file = self.cleaned_data["file"]
        if file.size > MAX_UPLOAD_SIZE:
            raise forms.ValidationError("The file is bigger than 2 MB.")
        try:
            self.instance.text = read_resume(file)
        except ResumeError as error:
            raise forms.ValidationError(str(error))
        return file
''')
    o.replace(V, "import JobForm, SignUpForm\nfrom .models import JobDescription\n", "import JobForm, ResumeForm, SignUpForm\nfrom .models import JobDescription, Resume\n")
    o.append(V, '''

@login_required
def resume_list(request):
    return render(request, "analyzer/resume_list.html", {"resumes": request.user.resumes.all()})


@login_required
def resume_upload(request):
    form = ResumeForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        resume = form.save(commit=False)
        resume.owner = request.user
        resume.save()
        messages.success(request, "Resume uploaded and read.")
        return redirect("resume_detail", pk=resume.pk)
    context = {"form": form, "heading": "Upload a resume", "button": "Upload"}
    return render(request, "analyzer/form.html", context)


@login_required
def resume_detail(request, pk):
    resume = get_object_or_404(Resume, pk=pk, owner=request.user)
    return render(request, "analyzer/resume_detail.html", {"resume": resume})


@login_required
def resume_delete(request, pk):
    resume = get_object_or_404(Resume, pk=pk, owner=request.user)
    if request.method == "POST":
        resume.file.delete(save=False)  # remove the file from the disk too
        resume.delete()
        messages.success(request, "Resume deleted.")
        return redirect("resume_list")
    return render(request, "analyzer/confirm_delete.html", {"object": resume})
''')
    o.replace("analyzer/urls.py", '''name="job_delete"),
''', '''name="job_delete"),
    path("resumes/", views.resume_list, name="resume_list"),
    path("resumes/upload/", views.resume_upload, name="resume_upload"),
    path("resumes/<int:pk>/", views.resume_detail, name="resume_detail"),
    path("resumes/<int:pk>/delete/", views.resume_delete, name="resume_delete"),
''')
    o.write(T + "resume_list.html", '''
{% extends "analyzer/base.html" %}

{% block title %}My resumes | Skill-Gap Analyzer{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My resumes</h1>
  <a class="btn btn-brand" href="{% url 'resume_upload' %}">Upload resume</a>
</div>
<div class="list-group">
  {% for resume in resumes %}
  <a class="list-group-item list-group-item-action d-flex justify-content-between"
     href="{% url 'resume_detail' resume.pk %}">
    <span>{{ resume.title }}</span>
    <small class="text-secondary">{{ resume.uploaded_at|date:"d M Y" }}</small>
  </a>
  {% empty %}
  <p>You have not uploaded a resume yet.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "resume_detail.html", '''
{% extends "analyzer/base.html" %}

{% block title %}{{ resume.title }} | Skill-Gap Analyzer{% endblock %}

{% block content %}
<a href="{% url 'resume_list' %}">Back to my resumes</a>
<div class="card mt-3">
  <div class="card-body">
    <h1 class="h3">{{ resume.title }}</h1>
    <p class="text-secondary">This is the text the app can read from your file:</p>
    <div class="bg-light rounded p-3">{{ resume.text|linebreaksbr }}</div>
    <a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'resume_delete' resume.pk %}">Delete</a>
  </div>
</div>
{% endblock %}
''')
    o.replace(T + "base.html", '''">Jobs</a></li>
''', '''">Jobs</a></li>
          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'resume_list' %}">Resumes</a></li>
          {% endif %}
''')
    o.replace("analyzer/admin.py", "import JobDescription, Skill", "import JobDescription, Resume, Skill")
    o.append("analyzer/admin.py", '''

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "uploaded_at"]
''')
    o.write("samples/sample_resume.txt", SAMPLE)
    make_pdf(o.root / "samples/sample_resume.pdf")
    o.changed["samples/sample_resume.pdf"] = "new"

LESSON = dict(
    title="Upload a resume and read its text",
    goal="Upload a PDF or text resume, check it safely and take the text out of it.",
    outcomes=["Accept file uploads", "Check file type and size", "Extract text from a PDF"],
    analogy="Uploading is like airport security. We check the size and type of the bag first, and only then open it to see what is inside.",
    concepts=[("request.FILES", "Uploaded files arrive here, not in request.POST."),
              ("PDF parser", "A library that reads text from a PDF. We use pypdf."),
              ("Service file", "A plain Python file for logic, so views stay short.")],
    code=[("analyzer/services/resume_reader.py", "def read_resume", 14, "Get text from the file", ["The file type decides how we read it.", "`seek(0)` goes back to the start of the file.", "Very little text usually means a scanned photo."]),
          ("analyzer/forms.py", "def clean_file", 9, "Check the upload", ["Big files are refused.", "Reading errors become friendly form errors."]),
          ("analyzer/views.py", "def resume_upload", 8, "The upload view", ["Remember to pass `request.FILES`.", "The owner is always the logged-in user."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/resumes/upload/",
    build=["Run `pip install pypdf` and add it to `requirements.txt`.", "Set `MEDIA_ROOT` in settings.", "Create the `Resume` model and migrate.", "Write `services/resume_reader.py`.", "Create the form, views, URLs and templates.", "Test with `samples/sample_resume.pdf`."],
    expected=["Uploading the sample PDF shows its text", "A photo file is refused with a clear message", "Files are saved inside `media/resumes/`"],
    mistakes=[("`This field is required` for the file", "Add `enctype=\"multipart/form-data\"` to the form tag."),
              ("PDF gives no text", "It is a scanned photo. Use a PDF made from Word or Google Docs."),
              ("The saved file is empty", "Call `uploaded_file.seek(0)` after reading.")],
    task=["Create a Resume model with a file field.", "Accept only PDF and TXT files up to 2 MB.", "Extract the text and show it on a page.", "Delete the file from the disk when the resume is deleted."],
    done=["The sample PDF text is visible on the page", "A .jpg file is refused", "Other users cannot open your resume"],
    extra="Support .docx files using the python-docx library.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why limit the file size?", "Very large files can slow down or fill the server."),
          ("Why do we not serve the media folder publicly?", "Resumes contain private details such as phone numbers.")])
