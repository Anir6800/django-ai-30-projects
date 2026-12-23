from common import *


def code(o):
    search_code(o, ["Q(name__icontains=query) | Q(body__icontains=query)"], "Search by name or text",
                [("complaint", "Complaint"), ("meeting", "Meeting"), ("leave", "Leave request"), ("question", "Question"), ("thanks", "Thank you note"), ("other", "Other")], "intent", '''
    if intent in dict(INTENTS):
        replies = replies.filter(intent=intent)
''', "Kind of email")
    o.replace(V, "import EmailTemplate, ReceivedEmail, Reply\n", "import INTENTS, EmailTemplate, ReceivedEmail, Reply\n")


LESSON = lesson16("meeting", "name and text", "intent = request.GET", 6, "Filter by kind of email", ["`dict(INTENTS)` makes sure that only a known kind is used.", "An empty value shows all results."], 11,
    task=["Add a search box to the Templates page.", "Search in name and text.", "Show 4 email templates on each page.", "Add a filter to the history page."])
code, LESSON = part(code, LESSON)
