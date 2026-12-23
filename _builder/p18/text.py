from common import Kit

COLOR = "#be123c"
K = Kit(app="movies", brand="Movie Mood", e="movie", E="Film", Model="Movie", Form="MovieForm",
        es="movies", Es="Films", an="a film", color=COLOR)
TEXT = {
    "name": "Movie Mood Recommendation App", "brand": "Movie Mood", "app": "movies",
    "headline": "The right film for your mood",
    "subline": "Say how you feel and how much time you have. Get films with a clear reason for each one.",
    "subline_short": "Find a film for your mood and time.",
    "about_short": "Find a film for tonight.",
    "about_long": "This app asks for your mood, genre, language and time.\n   It gives every film a score and tells you why.",
    "step1": "Choose a mood", "step1_text": "Funny, exciting, relaxing or more.",
    "step2": "Set your limits", "step2_text": "Genre, language and free time.",
    "step3_long": "Get films with reasons", "step3": "Get films", "step3_text": "See a score and the reasons.",
    "entity": "movie", "form": "MovieForm", "jobs_word": "films",
    "color": COLOR, "color_dark": "#881337", "color_soft": "#fff1f2", "color_border": "#fecdd3",
    "tests": "17 tests", "demo_steps": "sign up, mark one film as watched, pick films for a mood, open the dashboard, open the API",
    "private_note": "Watch history is personal data. Use made-up ratings for a college demo.",
    "uploads_note": "SQLite data, including films and ratings,",
    "more": {
        "dark teal": "dark red", "light teal box": "light pink box", "add the link to your resume": "add the link to your CV",
        "# Leave the key empty to use demo mode.\nGEMINI_API_KEY=\nGEMINI_MODEL=gemini-3.5-flash-lite": "# Optional token from themoviedb.org. Leave it empty to use the sample films.\nTMDB_TOKEN=",
        "| `GEMINI_API_KEY` | your key, or leave it out for demo mode |": "| `TMDB_TOKEN` | your TMDB token, or leave it out for sample films |",
    },
}
