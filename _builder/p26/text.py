from kit import Kit

K = Kit(app="exchange", brand="Skill Exchange", ent="skill", ents="skills", Model="Skill", Form="SkillForm", url="skills",
        label="skill", labels="skills", a_label="a skill", Label="Skill", Menu="Skills",
        browse="Browse skills", heading="Skills to teach and learn", color="#a21caf")

TEXT = {
    "name": "Online Skill Exchange", "brand": "Skill Exchange", "app": "exchange",
    "headline": "Teach one skill, learn another",
    "subline": "Find a student who can teach what you want to learn, and teach them something back.",
    "subline_short": "Find a student to swap skills with.",
    "about_short": "Swap skills with other students.",
    "about_long": "This app compares what you can teach and want to learn with other students,\n   and finds people who can swap skills with you. No money is needed.",
    "step1": "List your skills", "step1_text": "What you teach and what you want.",
    "step2": "Find a partner", "step2_text": "See who can swap both ways.",
    "step3_long": "Send a request and chat", "step3": "Start to learn", "step3_text": "Send a request and plan it in the chat.",
    "entity": "skill", "form": "SkillForm", "jobs_word": "skills",
    "color": "#a21caf", "color_dark": "#701a75", "color_soft": "#fdf4ff", "color_border": "#f0abfc",
    "tests": "18 tests", "demo_steps": "make a profile, open the matches, send a request, chat, open the dashboard, open the API",
    "private_note": "Profiles and chats are personal data. Use made-up names and messages for a college demo.",
    "uploads_note": "SQLite data, profiles and chats",
    "more": {
        "dark teal": "dark purple", "light teal": "light purple", "that does one job": "that does one task",
        "What is the job of": "What is the work of", "add the link to your resume": "add the link to your portfolio",
        "Resumes are personal data": "Profiles are personal data", "/jobs/": "/skills/",
    },
}
ALLOW = ("skill",)
