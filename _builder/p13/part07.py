from common import *

code, LESSON = part7(
    card='''
        <h2 class="h5 mb-1">{{ expense.note }}</h2>
        <p class="text-secondary mb-2">
          <strong class="text-dark">Rs. {{ expense.amount|floatformat:"2g" }}</strong>
          | {{ expense.get_category_display }} | {{ expense.date|date:"d M Y" }}
        </p>
''',
    detail='''
    <h1 class="h3">{{ expense.note }}</h1>
    <p class="fs-4">Rs. {{ expense.amount|floatformat:"2g" }}</p>
    <p class="text-secondary">{{ expense.get_category_display }} | {{ expense.date|date:"d M Y" }}</p>
''',
    n_text="eight expense cards", last_look="Read more opens one expense")
