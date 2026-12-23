from text import K, TEXT
from reuse import reuse
base_code, LESSON = reuse(3, TEXT)

def code(o):
    base_code(o)
    # Help contacts are on every page from the first day.
    o.replace(K.T + "base.html", "  </main>\n", '''  </main>

  <footer class="container small text-secondary border-top py-3">
    This journal is not medical care. If you feel unsafe or need someone to talk to in India:
    Tele-MANAS <a href="tel:14416">14416</a> (free, day and night), emergency
    <a href="tel:112">112</a>.
  </footer>
''')

LESSON["build"].append("Add a footer with the help numbers Tele-MANAS 14416 and 112.")
LESSON["expected"].append("Every page ends with the help numbers")
LESSON["done"].append("The help numbers are on both pages")
LESSON["extra"] = "Find the counselling contact of your own college and add it to the footer."
