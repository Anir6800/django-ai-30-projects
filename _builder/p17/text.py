from kit import Kit

K = Kit(app="fitness", brand="Workout Planner", ent="exercise", ents="exercises", Model="Exercise", Form="ExerciseForm", url="exercises",
        label="exercise", labels="exercises", a_label="an exercise", Label="Exercise", Menu="Exercises",
        browse="See the exercises", heading="Exercises", color="#c2410c")

TEXT = {
    "name": "AI Fitness Workout Generator", "brand": "Workout Planner", "app": "fitness",
    "headline": "Move a little, in a way that suits you",
    "subline": "Get a weekly plan for your time and level, with rest days and low-impact options.",
    "subline_short": "Get a weekly plan with rest days.",
    "about_short": "A weekly movement plan for you.",
    "about_long": "This app builds a simple weekly plan from your days, minutes, level and limits.\n   It is not medical advice and it makes no promises about weight or body shape.",
    "step1": "Tell us your limits", "step1_text": "Days, minutes, level and sore areas.",
    "step2": "Get a weekly plan", "step2_text": "With warm-up and rest days.",
    "step3_long": "Move at your own speed", "step3": "Move and note it", "step3_text": "Stop any time. Rest is part of the plan.",
    "entity": "exercise", "form": "ExerciseForm", "jobs_word": "exercises", "add_url": "/exercises/add/",
    "color": "#c2410c", "color_dark": "#7c2d12", "color_soft": "#fff7ed", "color_border": "#fdba74",
    "tests": "16 tests", "demo_steps": "sign up, make a profile, build a week, save it, mark a day as done, open the dashboard, open the API",
    "private_note": "Sore areas and injuries are health data. Use made-up answers for a college demo.",
    "uploads_note": "SQLite data, profiles and plans",
    "more": {
        "dark teal": "dark orange", "light teal": "light orange", "that does one job": "that does one task",
        "What is the job of": "What is the work of", "add the link to your resume": "add the link to your portfolio",
        "Resumes are personal data": "Limits and injuries are personal data", "/jobs/": "/exercises/",
    },
}
