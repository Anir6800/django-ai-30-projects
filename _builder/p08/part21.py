from aikit import part21

code, LESSON = part21(
    app="travel", brand="Day Planner", title="Travel guide",
    does='''The app plans one day in a city within the user's time and budget.
Pages: Places (sample places in Ahmedabad, Jaipur and Mumbai, and the user's own places), Plan a trip (city, date, time, budget, interests and a start point on the map), My plans (saved plans), Dashboard (charts).
Travel time uses straight-line distance at 20 km per hour and Rs 15 per km. All prices and timings are estimates.
Topic: day trips, local travel, packing, food and safety for visitors in India.''',
    share="city, time, budget and stops of your last plans",
    models="Plan",
    facts='''
def my_facts(user):
    """The last plans of this user. We leave out the date and the start point."""
    lines = []
    for plan in Plan.objects.filter(trip__owner=user).select_related("trip")[:3]:
        trip = plan.trip
        stops = ", ".join(f"{stop['enter']} {stop['name']}" for stop in plan.stops) or "no stops"
        lines.append(f"{trip.city}, budget Rs {trip.budget}, cost Rs {plan.total_cost}: {stops}")
    return "\\n".join(lines) or "No plans yet."

''',
    ideas=["What should I pack for a day trip?", "How does the app make my plan?", "How can I spend less on a day trip?"],
    features=[dict(name="Day plan", sends="the city, your start and end time, budget, and the public details of matching places",
                   never="your name, the date or your start point",
                   checks="only places from our list, opening hours, end time and budget for every stop")])
