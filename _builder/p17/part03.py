from text import K, TEXT
from reuse import reuse
base_code, LESSON = reuse(3, TEXT, ("exercise",))

def code(o):
    base_code(o)
    # The safety note is on every page from the first day.
    o.replace(K.T + "base.html", "  </main>\n", '''  </main>

  <footer class="container small text-secondary border-top py-3">
    <strong>Stop if you feel pain</strong>, dizzy or very short of breath. In an emergency in India call
    <a href="tel:112">112</a>. This app is not medical advice. If you are ill, injured or pregnant,
    ask a doctor before you start.
  </footer>
''')

LESSON["build"].append("Add a footer with the safety note: stop if you feel pain.")
LESSON["expected"].append("Every page ends with the safety note")
LESSON["done"].append("The safety note is on both pages")
