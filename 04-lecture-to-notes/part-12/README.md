# Part 12: Upload lecture audio safely

**Project:** Voice Lecture-to-Notes Converter | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Upload an MP3 or WAV file, check that it is real audio, and play it only for its owner.

After this part you can:

- Accept audio uploads
- Check a file by its first bytes
- Serve a private file through a view

## The idea in simple words

A courier desk does not trust only the label on a box. It also looks inside. We check the file name, the size and the first bytes, not only the ending .mp3.

- **request.FILES:** Uploaded files arrive here, not in request.POST.
- **File signature:** The first bytes that show the real type. A WAV file starts with RIFF.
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

Open http://127.0.0.1:8000/lectures/upload/ in your browser.

## Build it yourself, step by step

1. Set `MEDIA_ROOT` in settings.
2. Add the `audio` field and migrate.
3. Write `services/audio.py`.
4. Create `AudioForm` and the upload view.
5. Add the `lecture_audio` view and the player.
6. Test with `samples/sample_tone.wav`. It has music only, no speech.
7. Paste `samples/sample_lecture.txt` as the transcript.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `lectures/forms.py` | changed |
| `lectures/migrations/0003_audio.py` | new |
| `lectures/models.py` | changed |
| `lectures/services/__init__.py` | new |
| `lectures/services/audio.py` | new |
| `lectures/templates/lectures/base.html` | changed |
| `lectures/templates/lectures/lecture_detail.html` | changed |
| `lectures/urls.py` | changed |
| `lectures/views.py` | changed |
| `samples/sample_lecture.txt` | new |
| `samples/sample_tone.wav` | new |

## Code explained

### Check size and type

`lectures/services/audio.py`

```python
def check_audio(file):
    """Returns an error message, or an empty text when the file is fine."""
    if file.size > MAX_AUDIO_SIZE:
        return "The file is bigger than 14 MB."
    start = file.read(12)
    file.seek(0)  # go back to the start so Django can save the full file
    if not audio_type(file.name, start):
        return "Please upload a real MP3 or WAV file."
    return ""
```

- Big files are refused first.
- We read only 12 bytes, because the signature is at the start.
- `seek(0)` goes back, so the full file is saved.

### Play it only for the owner

`lectures/views.py`

```python
def lecture_audio(request, pk):
    """Sends the audio file, but only to its owner."""
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    if not lecture.audio:
        raise Http404
    return FileResponse(lecture.audio.open("rb"))
```

- The search includes `owner=request.user`.
- `FileResponse` sends the file to the browser.

### Show a friendly error

`lectures/forms.py`

```python
def clean_audio(self):
    audio = self.cleaned_data["audio"]
    error = check_audio(audio)
    if error:
        raise forms.ValidationError(error)
    return audio
```

- The service finds the problem.
- The form shows it beside the field.

## Expected output

- The uploaded lecture shows an audio player
- A text file renamed to `.mp3` is refused
- Files are saved inside `media/audio/`

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `This field is required` for the file | Add `enctype="multipart/form-data"` to the form tag. |
| The saved audio does not play | Call `file.seek(0)` after reading the first bytes. |
| Another user can open the audio | Do not serve the media folder. Use a view that checks the owner. |

## Quick quiz

1. Where does Django put uploaded files in a request?

   <details><summary>Answer</summary>request.FILES</details>

2. Why do we check the first bytes?

   <details><summary>Answer</summary>Anyone can rename a file, so the name alone is not proof.</details>

3. Why do we not serve the media folder publicly?

   <details><summary>Answer</summary>Recordings can contain private voices.</details>

---

Next: [Part 13](../part-13/README.md)
