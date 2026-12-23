import kit
from text import K

def code(o): kit.part08(K.ops(o))

LESSON = K.lesson(kit.L08,
    expected=["The form shows Language, Level, Phrase and Meaning", "Saving opens the new phrase's page", "An empty phrase is not accepted"],
    extra="Show the total number of phrases above the form.")
