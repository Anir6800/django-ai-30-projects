"""Adds sample categories and articles. Safe to run many times."""
from django.core.management.base import BaseCommand

from news.models import Article, Category

MORNING = "Sample Morning Paper (made-up)"
EVENING = "Sample Evening Paper (made-up)"

# (category, source, title, text). All people, places and events here are made up.
# The two bus stories describe the same event in two different styles.
ARTICLES = [
    ("City", MORNING, "New bus lane opens on College Road",
     "A bus lane opened on College Road on Monday. The lane is two kilometres long and runs from the railway station to the main college gate. "
     "The city office said that a bus trip on this road took 24 minutes before the change. "
     "On Monday morning the same trip took 17 minutes. Car trips took 3 minutes longer than before.\n\n"
     "Meera Sample, a student, said that she reached her first class on time. "
     "Shop owner Ravi Sample said that delivery vans now have fewer places to stop. "
     "The city office will study the lane for three months and publish the results. "
     "Residents can send their opinions to the office until the end of the month."),
    ("City", EVENING, "Shocking bus lane chaos destroys College Road",
     "A terrible bus lane has destroyed College Road, and everyone is furious. The so-called improvement opened on Monday and caused total chaos. "
     "Car drivers always lose in this city, and nobody in the city office ever listens to them. "
     "Sources say that shops will lose all their customers.\n\n"
     "Clearly, this disastrous plan was never about helping people. Drivers waited in a horrible line in the morning. "
     "The city office claims that bus trips became 7 minutes faster, but many people say the numbers are wrong. "
     "This shameful waste must stop immediately, because every single resident hates it. "
     "The office will study the lane for three months."),
    ("Science", MORNING, "Students build a low-cost air sensor",
     "Four engineering students have built a small sensor that measures dust in the air. The sensor costs about 900 rupees. "
     "It sends a reading to a phone every ten minutes. The students placed six sensors around the campus for four weeks.\n\n"
     "The readings were highest near the main road between 8 and 10 in the morning. "
     "The readings were lowest in the garden behind the library. "
     "The students compared their sensor with a laboratory instrument. The difference was about 12 percent. "
     "Their teacher said that the sensor is useful for comparing places, but it cannot replace the laboratory instrument. "
     "The team plans to test the sensor during the rainy season."),
    ("Business", EVENING, "Small shops try a shared delivery service",
     "Twelve small shops in the old market have started one shared delivery service. Customers order by phone, and two riders bring the goods from all twelve shops. "
     "The shops pay the riders together, so each shop spends less on delivery.\n\n"
     "In the first month the service delivered 640 orders. Shop owner Leela Sample said that the result was amazing. "
     "She said that older customers use the service most. Another owner said that late deliveries were a problem in the first week. "
     "Some people say that more shops will join next year. "
     "The group will decide in March if it can add a third rider. A delivery costs the customer 20 rupees."),
    ("Sports", MORNING, "Town team wins the final with a late goal",
     "The town football team won the district final on Sunday. The score was 2 to 1. "
     "The visiting team scored first in the 20th minute. The town team scored in the 55th minute and again in the 88th minute.\n\n"
     "Captain Sana Sample scored the last goal with a header. About 1,500 people watched the match at the college ground. "
     "The coach called it an incredible evening for young players. "
     "The coach of the visiting team said that his players were tired after two matches in one week. "
     "The town team will play in the state tournament in January. Tickets for the first match will cost 50 rupees."),
    ("Science", EVENING, "Miracle drink will change your life forever, experts say",
     "An amazing green drink is the perfect answer to every health problem, experts say. The miracle drink always gives energy, and nobody who tries it is ever tired again. "
     "Obviously, doctors do not want you to know this incredible secret.\n\n"
     "It is said that thousands of people have already changed their lives forever. The seller did not show any study or test results. "
     "One bottle costs 1,200 rupees. The seller claims that the drink works for everyone in only two days. "
     "A food science teacher said that the bottle contains mostly water, sugar and mint. "
     "The teacher said that no single drink can solve every health problem."),
]


class Command(BaseCommand):
    help = "Add sample categories and articles"

    def handle(self, *args, **options):
        for category_name, source, title, text in ARTICLES:
            category, _ = Category.objects.get_or_create(name=category_name)
            Article.objects.get_or_create(title=title, owner=None, defaults={
                "category": category, "source_name": source, "text": text,
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Category.objects.count()} categories, {Article.objects.count()} articles"
        ))
