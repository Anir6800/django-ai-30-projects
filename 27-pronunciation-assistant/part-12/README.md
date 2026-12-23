# Part 12: Listen and speak in the browser

**Project:** AI Language Pronunciation Assistant | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Play a phrase with a computer voice and turn the student's speech into text.

After this part you can:

- Use the browser's text-to-speech
- Use the browser's speech recognition
- Always keep a typing option

## The idea in simple words

Think of a friend on the phone. First the friend says the phrase, then you repeat it, and the friend writes down what was heard. If the line is bad, you send a text message instead.

- **Speech synthesis:** The browser reads text aloud with a computer voice.
- **Speech recognition:** The browser turns your voice into text.
- **Language code:** hi-IN means Hindi in India. Both features need the right code.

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

Open http://127.0.0.1:8000/phrases/1/practice/ in your browser.

## Build it yourself, step by step

1. Create `PracticeForm`.
2. Write the `phrase_practice` view and URL.
3. Create `practice.html` with Listen, Speak and Check.
4. Write `speech.js`.
5. Test by typing first, then use Speak in Chrome or Edge.
6. Tell users: the browser may send their voice to its maker's servers.

## Files in this part

| File | Status |
|---|---|
| `speaking/forms.py` | changed |
| `speaking/static/speaking/speech.js` | new |
| `speaking/templates/speaking/phrase_detail.html` | changed |
| `speaking/templates/speaking/practice.html` | new |
| `speaking/urls.py` | changed |
| `speaking/views.py` | changed |

## Code explained

### Read the phrase aloud

`speaking/static/speaking/speech.js`

```text
function playPhrase() {
  const speech = new SpeechSynthesisUtterance(form.dataset.text);
  speech.lang = form.dataset.lang;
  speech.rate = 0.8; // a little slower than normal
  const short = form.dataset.lang.slice(0, 2);
  const hasVoice = speechSynthesis.getVoices().some((v) => v.lang.startsWith(short));
  message.textContent = hasVoice ? "" : "Your device may have no voice for this.";
  speechSynthesis.cancel(); // stop the old sound first
  speechSynthesis.speak(speech);
}
```

- The phrase and the language come from `data-` attributes.
- `rate = 0.8` speaks slowly, which is good for learners.
- We warn the user when there is no voice.

### Save what was heard

`speaking/static/speaking/speech.js`

```text
recorder.onresult = (event) => {
  document.getElementById("id_said").value = event.results[0][0].transcript;
  document.getElementById("id_by_voice").value = "true";
  message.textContent = "Done. Press Check.";
};
```

- The best guess is `results[0][0]`.
- The text goes into the same box used for typing.

### The practice view

`speaking/views.py`

```python
def phrase_practice(request, pk):
    phrase = get_object_or_404(Phrase.objects.visible_to(request.user), pk=pk)
    form = PracticeForm(request.POST or None)
    context = {"phrase": phrase, "form": form}
    if request.method == "POST" and form.is_valid():
        context["said"] = form.cleaned_data["said"]
    return render(request, "speaking/practice.html", context)
```

- The view receives only text, never sound.
- Voice and typing arrive in the same field.

## Expected output

- Listen reads the phrase aloud, if your device has the voice
- Speak fills the box, or a message asks you to type
- Check shows the text that was received

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The microphone does nothing | Allow the microphone. It needs `127.0.0.1`, `localhost` or an HTTPS address. |
| Hindi is read by an English voice | Install a Hindi voice in your computer's language settings. |
| `This browser has no speech recognition` | Type the words, or try Chrome or Edge. |

## Quick quiz

1. Why must typing always work?

   <details><summary>Answer</summary>Not every browser supports speech recognition, and some users cannot speak.</details>

2. Which feature reads text aloud?

   <details><summary>Answer</summary>Speech synthesis.</details>

3. Do we save the voice recording?

   <details><summary>Answer</summary>No. Our app receives and saves only text.</details>

---

Next: [Part 13](../part-13/README.md)
