import kit
from kit import F, M, T, U, V
from text import K

# (heading or paragraph). Used to make the same sample as PDF, DOCX and TXT.
SAMPLE = [
    ("h", "Rainwater harvesting for schools"),
    ("p", "This is a sample document. Rainwater harvesting means collecting rain and storing it for later use. Many schools have large roofs, and a large roof can collect a lot of rain. In most schools this rainwater flows into the street and is lost."),
    ("h", "How the system works"),
    ("p", "Rain falls on the roof and flows into pipes. The first rain of the season washes dust from the roof, so this water is sent away. A filter removes leaves, sand and insects. After the filter, clean water goes into a storage tank. When the tank is full, extra rainwater goes into a deep pit in the ground. The pit helps the water reach the groundwater."),
    ("h", "How much water can be collected"),
    ("p", "One millimetre of rain on one square metre of roof gives one litre of water. A roof of 500 square metres and rain of 20 millimetres can give 10,000 litres of water. Some water is always lost, so a real system collects about 80 percent of this amount."),
    ("h", "Benefits and care"),
    ("p", "Schools can use the stored rainwater for toilets, gardens and cleaning. This saves drinking water and lowers the water bill. The stored water is not safe for drinking without treatment. The roof and the filter must be cleaned before the rainy season. The storage tank needs a cover, because open water attracts mosquitoes. Students can measure the rain every day and write the numbers in a table, so the system also becomes a science project."),
]


def make_txt(path):
    path.write_text("\n\n".join(text for _, text in SAMPLE) + "\n")


def make_docx(path):
    from docx import Document
    d = Document()
    for kind, text in SAMPLE:
        d.add_heading(text, 1) if kind == "h" else d.add_paragraph(text)
    d.core_properties.author = "Sample"
    d.save(str(path))


def make_pdf(path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate
    styles = getSampleStyleSheet()
    SimpleDocTemplate(str(path), pagesize=A4, invariant=1, title="Sample document").build(
        [Paragraph(text, styles["Heading2" if kind == "h" else "BodyText"]) for kind, text in SAMPLE])


def code(o):
    o = K.ops(o)
    o.append("requirements.txt", "pypdf>=5.0\npython-docx>=1.1\n")
    o.append("config/settings.py", '''
# Uploaded files. We never serve this folder publicly because documents are private.
MEDIA_ROOT = BASE_DIR / 'media'
''')
    o.replace(M, '''    text = models.TextField(help_text="All the words of the document")
''', '''    text = models.TextField(help_text="All the words of the document")
    file = models.FileField(upload_to="documents/", blank=True,
                            help_text="PDF, DOCX or TXT, up to 4 MB")
''')
    o.run("manage.py", "makemigrations", "docs", "-n", "file")
    o.write("docs/services/__init__.py", "")
    o.write("docs/services/reader.py", '''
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
        text = readers[ending](file).replace("\\x00", "").strip()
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
    return join_lines("\\n".join(page.extract_text() or "" for page in pages))


def join_lines(text):
    """A PDF cuts every line at the page edge. We join the long lines again."""
    result = ""
    for line in text.splitlines():
        line = line.strip()
        # A short line, or a line with a full stop, is the end of a paragraph.
        ends = len(line) < 60 or line.endswith((".", "!", "?"))
        result += line + ("\\n" if ends else " ")
    return re.sub(r"\\n{3,}", "\\n\\n", result)


def read_docx(file):
    # A DOCX file is a zip. A small zip can hide a huge file, so we check first.
    with zipfile.ZipFile(file) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNZIPPED:
            raise ReadError("This Word file is too big inside.")
    file.seek(0)
    parts = [part.text for part in WordFile(file).paragraphs]
    return "\\n\\n".join(part for part in parts if part.strip())


def read_txt(file):
    return file.read().decode("utf-8-sig")
''')
    o.replace(F, "from .models import Document\n", "from .models import Document\nfrom .services.reader import ReadError, read_document\n")
    o.append(F, '''

class UploadForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "category", "file"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["file"].required = True

    def clean_file(self):
        file = self.cleaned_data["file"]
        try:
            self.instance.text = read_document(file)
        except ReadError as error:
            raise forms.ValidationError(str(error))
        return file
''')
    o.replace(V, "import DocumentForm, SignUpForm\n", "import DocumentForm, SignUpForm, UploadForm\n")
    o.replace(V, "from django.shortcuts", "from django.http import FileResponse, Http404\nfrom django.shortcuts")
    o.replace(V, '''        document.delete()
''', '''        if document.file:
            document.file.delete(save=False)  # remove the file from the disk too
        document.delete()
''')
    o.append(V, '''

@login_required
def document_upload(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.owner = request.user
        document.save()
        messages.success(request, "Document uploaded.")
        return redirect("document_detail", pk=document.pk)
    context = {
        "form": form, "heading": "Upload a document", "button": "Upload",
        "note": "Only you can open the file. Do not upload identity cards or other secret papers.",
    }
    return render(request, "docs/form.html", context)


@login_required
def document_file(request, pk):
    """Sends the original file, but only to its owner."""
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    if not document.file:
        raise Http404
    return FileResponse(document.file.open("rb"), as_attachment=True)
''')
    o.replace(U, '''    path("documents/<int:pk>/",''', '''    path("documents/upload/", views.document_upload, name="document_upload"),
    path("documents/<int:pk>/file/", views.document_file, name="document_file"),
    path("documents/<int:pk>/",''')
    o.replace(T + "document_detail.html", '''    {{ document.text|linebreaks }}
''', '''    {% if document.file %}
      <p><a href="{% url 'document_file' document.pk %}">Download the original file</a></p>
    {% endif %}
    {{ document.text|linebreaks }}
''')
    kit.nav_block(o, "Upload", "document_upload")
    (o.root / "samples").mkdir(exist_ok=True)
    for name, make in [("txt", make_txt), ("docx", make_docx), ("pdf", make_pdf)]:
        make(o.root / f"samples/sample_document.{name}")
        o.changed[f"samples/sample_document.{name}"] = "new"


LESSON = dict(
    title="Upload PDF, Word and text files",
    goal="Accept a document, read its text safely, and keep the original file private.",
    outcomes=["Read text from PDF and DOCX files", "Refuse damaged, fake and very big files", "Serve a private file through a view"],
    analogy="An office clerk accepts letters, printed pages and forms. Each paper is different, but the clerk types all of them into the same register. Our reader changes three file types into one plain text.",
    concepts=[("Parser", "A library that understands a file type. We use pypdf and python-docx."),
              ("DOCX", "A Word file. It is really a zip file with text files inside."),
              ("Private media", "The file has no public address. A view checks the owner first.")],
    code=[("docs/services/reader.py", "readers = {", 9, "Choose the right reader", ["The file ending selects one function.", "Any strange file ends in a friendly error, not a crash."]),
          ("docs/services/reader.py", "def join_lines", 9, "Repair PDF lines", ["PDF lines end at the page edge, not at the end of a sentence.", "Short lines are often headings, so they stay alone."]),
          ("docs/services/reader.py", "def read_docx", 8, "Open a Word file safely", ["We check the unzipped size before reading.", "`seek(0)` goes back to the start of the file."])],
    run=kit.RUN, open="http://127.0.0.1:8000/documents/upload/",
    build=["Install `pypdf` and `python-docx`.", "Set `MEDIA_ROOT`, add the `file` field and migrate.", "Write `services/reader.py`.", "Create `UploadForm` and the upload view.", "Add the `document_file` view for downloads.", "Test the three files in the `samples` folder."],
    expected=["All three sample files give the same words", "A photo renamed to `.pdf` shows an error", "Uploaded files are saved in `media/documents/`"],
    mistakes=[("`No module named 'docx'`", "Install `python-docx`. The package `docx` is a different one."),
              ("`We found fewer than 50 words`", "The PDF is a scan. Use a PDF whose text you can select."),
              ("An old `.doc` file is refused", "Open it in Word and save it as `.docx`.")],
    task=["Add a file field to Document.", "Read text from PDF, DOCX and TXT files.", "Refuse files over 4 MB and files without text.", "Let only the owner download the original file."],
    done=["The sample PDF opens as clean text", "A renamed photo is refused", "Another user gets a 404 for your file"],
    extra="Also read the text inside Word tables. Tip: use document.tables.",
    quiz=[("Why is a renamed photo refused?", "The PDF library tries to read it and fails, so we show an error."),
          ("What is inside a DOCX file?", "A zip with XML text files."),
          ("Why do we check the size inside the zip?", "A tiny zip can become a huge file and fill the memory.")])
