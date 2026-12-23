"""The look of Project 18: a dark cinema with film posters. build.py calls apply(n, o) after the code of part n."""
T = "movies/templates/movies/"
CSS = "movies/static/movies/style.css"

STYLE = '''
/* The app is a dark cinema hall: red curtain, warm lights and posters on the wall. */
:root {
  --brand: #c1121f;
  --brand-dark: #6a040f;
  --soft: #2a1a1d;
  --light: #ffcf56;
  --hall: #120d10;
}

body {
  min-height: 100vh;
  background: radial-gradient(circle at 50% 0, #4a1016, var(--hall) 40rem) no-repeat var(--hall);
  color: #f3e9e0;
  font-family: "Poppins", sans-serif;
}

h1, h2, h3, .navbar-brand { font-family: "Bebas Neue", sans-serif; letter-spacing: .04em; }
a { color: var(--light); }

/* The menu hangs under a red curtain */
.navbar {
  border-top: 16px solid var(--brand);
  border-image: repeating-linear-gradient(90deg, #7d0a14 0 14px, #c1121f 14px 34px) 16;
}
.navbar .navbar-brand { color: var(--light); font-size: 1.9rem; }

.btn-brand { background: var(--brand); color: white; }
.btn-brand:hover { background: #e01e2d; color: white; }

.card { background: #211a1e; border: 1px solid #46343a; border-radius: .5rem; }
.table.bg-white { background: #211a1e !important; }
.text-secondary { color: #c4b2aa !important; }
.text-danger, .btn-outline-danger { color: #ff8a8a !important; }

/* The lit sign above the cinema door */
.marquee {
  padding: 3rem 2rem; border: 10px dotted var(--light); border-radius: 1rem;
  background: #fff8e7; color: #1b1215; text-align: center;
  box-shadow: 0 0 60px rgb(255 207 86 / 35%);
}
'''
HOME_CSS = '''
/* Three steps on one strip of film */
.film {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin: 2.5rem 0 0; padding: 2.2rem 1rem; list-style: none;
  background: repeating-linear-gradient(90deg, #f3e9e0 0 16px, transparent 16px 34px) 0 .6rem / 100% 12px repeat-x,
    repeating-linear-gradient(90deg, #f3e9e0 0 16px, transparent 16px 34px) 0 calc(100% - .6rem) / 100% 12px repeat-x, black;
}
.film li { padding: 1.5rem 1rem; background: #2b2024; }
@media (max-width: 767px) { .film { grid-template-columns: 1fr; } }
'''
FONTS = "".join(f'  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/{f}.css">\n' for f in ["bebas-neue@5/400", "poppins@5/400", "poppins@5/600"])
HOME = '''
{% extends "movies/base.html" %}

{% block content %}
<section class="marquee mt-3">
  <h1 class="display-2 mb-1">The right film for your mood</h1>
  <p class="lead">Say how you feel and how much time you have. Get films with a clear reason for each one.</p>
  <a class="btn btn-brand btn-lg" href="{% url 'about' %}">How it works</a>
</section>

<ol class="film">
  {% for step in steps %}
  <li>
    <h2 class="h3">Scene {{ forloop.counter }}: {{ step.title }}</h2>
    <p class="mb-0">{{ step.text }}</p>
  </li>
  {% endfor %}
</ol>
{% endblock %}
'''
POSTER_CSS = '''
/* A poster drawn only with CSS. The genre decides the colours. */
.poster {
  --one: #8d99ae; --two: #2b2d42;
  min-height: 21rem; overflow: hidden; border: 5px solid #0a0708; color: white; text-shadow: 0 1px 4px black;
  background: radial-gradient(circle at 75% 18%, var(--one) 0 4.2rem, transparent 4.3rem), linear-gradient(160deg, var(--one), var(--two) 65%);
}
.poster .card-body { display: flex; flex-direction: column; justify-content: flex-end; background: linear-gradient(transparent 15%, rgb(0 0 0 / 80%) 60%); }
.poster h2 { font-size: 2rem; line-height: 1; }
.poster p { font-size: .85rem; margin-bottom: .4rem; }
.poster .badge { align-self: flex-start; margin-bottom: auto; }
.genre-action { --one: #f77f00; --two: #6a040f; }
.genre-adventure { --one: #e9c46a; --two: #1b4332; }
.genre-animation { --one: #f72585; --two: #3a0ca3; }
.genre-comedy { --one: #ffb703; --two: #9d0208; }
.genre-drama { --one: #778da9; --two: #0d1b2a; }
.genre-family { --one: #80ed99; --two: #1d3557; }
.genre-horror { --one: #6c757d; --two: #100000; }
.genre-music { --one: #c77dff; --two: #240046; }
.genre-mystery { --one: #457b9d; --two: #10002b; }
.genre-romance { --one: #ff8fa3; --two: #590d22; }
.genre-science-fiction { --one: #00f5d4; --two: #03045e; }
'''
RESULT_CSS = '''
/* One result row: a small poster, the reasons and the score like a big cinema ticket number */
.pick-row { flex-direction: row; gap: 1.25rem; align-items: stretch; }
.pick-row .poster { width: 5.5rem; min-height: 8rem; flex-shrink: 0; }
.pick-row .poster { background: radial-gradient(circle at 70% 25%, var(--one) 0 1.3rem, transparent 1.4rem), linear-gradient(160deg, var(--one), var(--two) 65%); }
.score { color: var(--light); font: 400 2.8rem/1 "Bebas Neue", sans-serif; }
.pick-row:first-of-type { border-color: var(--light); }
@media (max-width: 575px) { .pick-row { gap: .75rem; } .pick-row .poster { width: 3rem; } }
'''


def result(links):
    """The result list. Part 14 adds films from TMDB, which have a link and no length."""
    link = "{% if item.link %}{{ item.link }}{% else %}{% url 'movie_detail' item.id %}{% endif %}" if links else "{% url 'movie_detail' item.id %}"
    minutes = "{% if item.minutes %}| {{ item.minutes }} min{% endif %}\n          {% if item.link %}| {{ item.year|default:'' }}{% endif %}" if links else "| {{ item.minutes }} min"
    return '''{% for item in result.items %}
<div class="card card-body mb-3 pick-row">
  <div class="poster genre-{{ item.genre|slugify }}" aria-hidden="true"></div>
  <div class="flex-grow-1">
    <a class="fw-semibold fs-5" href="''' + link + '''">{{ item.title }}</a>
    <div class="small">
          {{ item.genre }} | {{ item.language }} ''' + minutes + '''
    </div>
    <ul class="small mb-0 mt-2">{% for reason in item.reasons %}<li>{{ reason }}</li>{% endfor %}</ul>
  </div>
  <strong class="score" aria-label="Score {{ item.score }} percent">{{ item.score }}%</strong>
</div>
{% empty %}
<div class="alert alert-info">No film fits. Choose another mood, genre or language.</div>
{% endfor %}
'''


def apply(n, o):
    if n == 4:
        o.write(CSS, STYLE + HOME_CSS)
        o.replace(T + "base.html", '  <link rel="stylesheet" href="{% static \'movies/style.css\' %}">\n', FONTS + '  <link rel="stylesheet" href="{% static \'movies/style.css\' %}">\n')
        o.replace(T + "base.html", '<html lang="en">', '<html lang="en" data-bs-theme="dark">')
        o.write(T + "home.html", HOME)
    if n == 7:
        o.append(CSS, POSTER_CSS)
        o.replace(T + "movie_list.html", '  <div class="col-md-6">\n    <div class="card h-100">', '  <div class="col-sm-6 col-lg-3">\n    <div class="card h-100 poster genre-{{ movie.get_genre_display|slugify }}">')
        o.replace(T + "movie_list.html", '<p class="text-secondary mb-2">', "<p>")
        o.replace(T + "movie_list.html", "truncatewords:18", "truncatewords:10")
        o.replace(T + "movie_detail.html", '<div class="card mt-3">\n  <div class="card-body">', '''<div class="row g-4 mt-1">
  <div class="col-md-4"><div class="card poster genre-{{ movie.get_genre_display|slugify }}"><div class="card-body">
    <h2>{{ movie.title }}</h2></div></div></div>
  <div class="col-md-8">''')
    if n == 13:
        o.write(T + "_result.html", result(False))
        o.append(CSS, RESULT_CSS)
    if n == 14:
        text = (o.root / T / "_result.html").read_text()
        o.write(T + "_result.html", text[:text.index("{% for item in")] + result(True))
    if n == 17:
        o.replace("movies/static/movies/dashboard.js", 'const BRAND = "#be123c";\n', 'const BRAND = "#ffcf56";\nChart.defaults.color = "#f3e9e0"; // light text on the dark page\nChart.defaults.borderColor = "#46343a";\n')


LESSONS = {
    4: dict(
        outcomes=["Store CSS as a static file", "Load it in the base template", "Design a cinema sign and a strip of film"],
        goal="Add your own CSS file and make the app look like a dark cinema.",
        code=[("movies/static/movies/style.css", ":root", 7, "Our colours", ["Colours are saved once in `:root`.", "Use them anywhere with `var(--brand)`."]),
              ("movies/static/movies/style.css", ".marquee {", 5, "The sign with lights", ["A thick dotted border looks like small light bulbs.", "`box-shadow` makes the warm light around the sign."]),
              ("movies/templates/movies/home.html", '<ol class="film">', 8, "Steps on a strip of film", ["`forloop.counter` gives 1, 2, 3 for the scene number.", "CSS draws the holes of the film strip."])],
        build=["Create `movies/static/movies/style.css`.", "Add `{% load static %}` at the top of `base.html`.", "Add `data-bs-theme=\"dark\"` to the html tag, so Bootstrap uses dark colours.", "Link the fonts and your CSS after the Bootstrap link.", "Redesign `home.html` with a lit sign and a strip of film."],
        expected=["The page is dark, with a red curtain above the menu", "The headline is on a cinema sign with yellow lights", "Three scenes are on one strip of film"],
        task=["Create a CSS file inside the app's static folder.", "Load it in the base template.", "Design a cinema sign with lights for the headline.", "Show the three steps as scenes on a strip of film."],
        done=["Your own colours and fonts are visible", "On a small mobile screen, the scenes are below each other"]),
}
