from kit import K

k = K(app="parking", brand="Parking Finder", e="area", es="areas", E="ParkingArea", form="AreaForm", url="areas", Menu="Parking areas")

TEXT = {
    "name": "Smart Parking Slot Finder", "brand": "Parking Finder", "app": "parking",
    "headline": "Find a free parking slot before you arrive",
    "subline": "Choose your arrival time, see free slots on a map and book one in advance.",
    "subline_short": "See free slots on a map and book one in advance.",
    "about_short": "Find a free parking slot nearby.",
    "about_long": "This app shows parking areas on a map, finds slots that are free at your arrival time,\n   and predicts the busy hours from past data.",
    "step1": "Choose place and time", "step1_text": "Click the map and set your time.",
    "step2": "Compare parking areas", "step2_text": "See free slots, distance and price.",
    "step3_long": "Book a free slot", "step3": "Book a slot", "step3_text": "Your slot is kept for the time you choose.",
    "entity": "area", "form": "AreaForm", "jobs_word": "parking areas",
    "color": "#b45309", "color_dark": "#7c2d12", "color_soft": "#fff7ed", "color_border": "#fed7aa",
    "tests": "16 tests", "demo_steps": "sign up, search for tomorrow, book a car slot, open the busy hours, open the dashboard, open the API",
    "private_note": "Vehicle numbers are personal data. Use made-up numbers for a college demo.",
    "uploads_note": "SQLite data",
    "more": {
        "The menu is dark teal": "The menu is dark orange", "A light teal box": "A light orange box",
        "add the link to your resume": "add the link to your CV",
        # This project has no outside AI service, so it needs no key.
        "\n# Leave the key empty to use demo mode.\nGEMINI_API_KEY=\nGEMINI_MODEL=gemini-3.5-flash-lite\n": "",
        "   | `GEMINI_API_KEY` | your key, or leave it out for demo mode |\n": "",
        "No secret key or API key is in your GitHub repository": "No secret key is in your GitHub repository",
    },
}
