from text import TEXT
from reuse import reuse

reused, LESSON = reuse(20, TEXT)

def code(o):
    # Parts 1 to 19 had no secret settings, so .env arrives today.
    S = "config/settings.py"
    o.append("requirements.txt", "python-dotenv>=1.0\n")
    o.replace(S, "from pathlib import Path\n", "import os\nfrom pathlib import Path\n\nfrom dotenv import load_dotenv\n")
    o.replace(S, "BASE_DIR = Path(__file__).resolve().parent.parent\n", "BASE_DIR = Path(__file__).resolve().parent.parent\nload_dotenv(BASE_DIR / '.env')\n")
    reused(o)

LESSON["build"][0] = "Install `whitenoise`, `gunicorn` and `python-dotenv`."
LESSON["build"][1] = "Read `DEBUG`, `SECRET_KEY` and `ALLOWED_HOSTS` from the environment or a `.env` file."
