import io, math, wave
import kit
from kit import F, M, T, U, V
from text import K

SAMPLE = '''
Hello everyone. Today we will learn about the water cycle. The water cycle is the movement of water between the land, the sea and the air. The sun heats water in seas, rivers and lakes. Some of the water changes into water vapour. This change is called evaporation. Plants also give out water vapour from their leaves, and this is called transpiration. Warm air carries the water vapour up into the sky. High in the sky the air is cold, so the vapour changes into tiny drops of water. This change is called condensation. Many tiny drops together make a cloud. When the drops become heavy, water falls as rain, snow or hail. We call this precipitation. Some rain water flows into rivers and returns to the sea. Some water goes into the soil and becomes groundwater. Then the sun heats the water again, and the water cycle continues. The water cycle is important because it brings fresh water to people, animals and plants.
'''


def tone(path):
    """A short made-up melody, so there is always an audio file for testing uploads."""
    rate, data = 8000, bytearray()
    for note in (262, 330, 392, 523, 392, 330, 262):
        for i in range(int(rate * 0.4)):
            fade = min(1, i / 400, (rate * 0.4 - i) / 400)
            data.append(int(128 + 60 * fade * math.sin(2 * math.pi * note * i / rate)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(1); w.setframerate(rate); w.writeframes(bytes(data))


def code(o):
    o = K.ops(o)
    o.append("config/settings.py", '''
# Uploaded files. We never serve this folder publicly because recordings are private.
MEDIA_ROOT = BASE_DIR / 'media'
''')
    o.replace(M, '''    transcript = models.TextField(help_text="The words of the lecture as text")
''', '''    transcript = models.TextField(blank=True, help_text="The words of the lecture as text")
    audio = models.FileField(upload_to="audio/", blank=True, help_text="MP3 or WAV, up to 14 MB")
''')
    o.run("manage.py", "makemigrations", "lectures", "-n", "audio")
    o.write("lectures/services/__init__.py", "")
    o.write("lectures/services/audio.py", '''
"""Checks an uploaded audio file."""

# Gemini accepts requests up to 20 MB, and audio grows by one third when we send it.
MAX_AUDIO_SIZE = 14 * 1024 * 1024


def audio_type(name, start):
    """Looks at the file name and at the first bytes. Returns the type or None."""
    name = name.lower()
    if name.endswith(".wav") and start[:4] == b"RIFF" and start[8:12] == b"WAVE":
        return "audio/wav"
    is_mp3 = start[:3] == b"ID3" or (len(start) > 1 and start[0] == 0xFF and start[1] >= 0xE0)
    if name.endswith(".mp3") and is_mp3:
        return "audio/mp3"
    return None


def check_audio(file):
    """Returns an error message, or an empty text when the file is fine."""
    if file.size > MAX_AUDIO_SIZE:
        return "The file is bigger than 14 MB."
    start = file.read(12)
    file.seek(0)  # go back to the start so Django can save the full file
    if not audio_type(file.name, start):
        return "Please upload a real MP3 or WAV file."
    return ""
''')
    o.replace(F, "from .models import Lecture\n", "from .models import Lecture\nfrom .services.audio import check_audio\n")
    o.append(F, '''

class AudioForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Lecture
        fields = ["title", "subject", "audio", "transcript"]
        widgets = {"transcript": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["audio"].required = True
        self.fields["transcript"].help_text = "Optional. Paste the text if you already have it."

    def clean_audio(self):
        audio = self.cleaned_data["audio"]
        error = check_audio(audio)
        if error:
            raise forms.ValidationError(error)
        return audio
''')
    o.replace(V, "import LectureForm, SignUpForm\n", "import AudioForm, LectureForm, SignUpForm\n")
    o.replace(V, "from django.shortcuts", "from django.http import FileResponse, Http404\nfrom django.shortcuts")
    o.replace(V, '''        lecture.delete()
''', '''        if lecture.audio:
            lecture.audio.delete(save=False)  # remove the file from the disk too
        lecture.delete()
''')
    o.append(V, '''

@login_required
def lecture_upload(request):
    form = AudioForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        lecture = form.save(commit=False)
        lecture.owner = request.user
        lecture.save()
        messages.success(request, "Audio uploaded.")
        return redirect("lecture_detail", pk=lecture.pk)
    context = {
        "form": form, "heading": "Upload lecture audio", "button": "Upload",
        "note": "Record a lecture only when the teacher allows it.",
    }
    return render(request, "lectures/form.html", context)


@login_required
def lecture_audio(request, pk):
    """Sends the audio file, but only to its owner."""
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    if not lecture.audio:
        raise Http404
    return FileResponse(lecture.audio.open("rb"))
''')
    o.replace(U, '''    path("lectures/<int:pk>/",''', '''    path("lectures/upload/", views.lecture_upload, name="lecture_upload"),
    path("lectures/<int:pk>/audio/", views.lecture_audio, name="lecture_audio"),
    path("lectures/<int:pk>/",''')
    o.replace(T + "lecture_detail.html", '''    {{ lecture.transcript|linebreaks }}
''', '''    {% if lecture.audio %}
      <audio class="w-100 mb-3" controls src="{% url 'lecture_audio' lecture.pk %}"></audio>
    {% endif %}
    {% if lecture.transcript %}
      {{ lecture.transcript|linebreaks }}
    {% else %}
      <p class="alert alert-warning">No transcript yet. Press Edit and paste the words of the lecture.</p>
    {% endif %}
''')
    kit.nav_block(o, "Upload audio", "lecture_upload")
    o.write("samples/sample_lecture.txt", SAMPLE)
    tone(o.root / "samples/sample_tone.wav")
    o.changed["samples/sample_tone.wav"] = "new"


LESSON = dict(
    title="Upload lecture audio safely",
    goal="Upload an MP3 or WAV file, check that it is real audio, and play it only for its owner.",
    outcomes=["Accept audio uploads", "Check a file by its first bytes", "Serve a private file through a view"],
    analogy="A courier desk does not trust only the label on a box. It also looks inside. We check the file name, the size and the first bytes, not only the ending .mp3.",
    concepts=[("request.FILES", "Uploaded files arrive here, not in request.POST."),
              ("File signature", "The first bytes that show the real type. A WAV file starts with RIFF."),
              ("Private media", "The file has no public address. A view checks the owner first.")],
    code=[("lectures/services/audio.py", "def check_audio", 9, "Check size and type", ["Big files are refused first.", "We read only 12 bytes, because the signature is at the start.", "`seek(0)` goes back, so the full file is saved."]),
          ("lectures/views.py", "def lecture_audio", 6, "Play it only for the owner", ["The search includes `owner=request.user`.", "`FileResponse` sends the file to the browser."]),
          ("lectures/forms.py", "    def clean_audio", 6, "Show a friendly error", ["The service finds the problem.", "The form shows it beside the field."])],
    run=kit.RUN, open="http://127.0.0.1:8000/lectures/upload/",
    build=["Set `MEDIA_ROOT` in settings.", "Add the `audio` field and migrate.", "Write `services/audio.py`.", "Create `AudioForm` and the upload view.", "Add the `lecture_audio` view and the player.", "Test with `samples/sample_tone.wav`. It has music only, no speech.", "Paste `samples/sample_lecture.txt` as the transcript."],
    expected=["The uploaded lecture shows an audio player", "A text file renamed to `.mp3` is refused", "Files are saved inside `media/audio/`"],
    mistakes=[("`This field is required` for the file", "Add `enctype=\"multipart/form-data\"` to the form tag."),
              ("The saved audio does not play", "Call `file.seek(0)` after reading the first bytes."),
              ("Another user can open the audio", "Do not serve the media folder. Use a view that checks the owner.")],
    task=["Add an audio field to Lecture.", "Accept only real MP3 and WAV files up to 14 MB.", "Play the audio on the detail page.", "Delete the file from the disk when the lecture is deleted."],
    done=["The sample audio plays on the page", "A renamed text file is refused", "Another user gets a 404 for your audio"],
    extra="Also accept .ogg files. Their first bytes are OggS.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why do we check the first bytes?", "Anyone can rename a file, so the name alone is not proof."),
          ("Why do we not serve the media folder publicly?", "Recordings can contain private voices.")])
