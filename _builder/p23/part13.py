import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, S = "services_app/models.py", "services_app/views.py", "services_app/management/commands/seed_demo.py"
    o.replace(M, "from django.db import models\n", "from django.core.validators import MaxValueValidator, MinValueValidator\nfrom django.db import models\n")
    o.append(M, '''
    def star_list(self):
        return [review.stars for review in self.reviews.all()]

    def average_stars(self):
        stars = self.star_list()
        return round(sum(stars) / len(stars), 1) if stars else None


class Review(models.Model):
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name="reviews")
    stars = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.CharField(max_length=200, blank=True)
    is_sample = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.stars} stars for {self.provider}"
''')
    o.migration("review")
    o.write("services_app/services/ranking.py", '''
"""Gives every provider a score from 0 to 100: near and well rated is best."""

DISTANCE_POINTS = 60
RATING_POINTS = 40


def fair_rating(stars):
    """Adds three imaginary 3-star reviews, so one single 5-star review does not win."""
    return (sum(stars) + 3 * 3) / (len(stars) + 3)


def score(km, max_km, stars):
    near = DISTANCE_POINTS * (1 - km / max_km)
    good = RATING_POINTS * (fair_rating(stars) - 1) / 4  # 1 star = 0 points, 5 stars = 40
    return {"near_points": round(near), "rating_points": round(good),
            "score": round(near) + round(good)}


def rank(results, max_km):
    for result in results:
        result.update(score(result["km"], max_km, result["provider"].star_list()))
    return sorted(results, key=lambda result: (-result["score"], result["km"]))
''')
    o.replace("services_app/services/nearby.py", '''    return sorted(results, key=lambda result: result["km"])
''', '''    return rank(results, max_km)
''')
    o.replace("services_app/services/nearby.py", "from .distance import distance_km\n", "from .distance import distance_km\nfrom .ranking import rank\n")
    o.replace("services_app/services/nearby.py", '.select_related("area", "owner")', '.select_related("area", "owner").prefetch_related("reviews")')
    o.replace(V, 'Provider.objects.select_related("area", "owner")', 'Provider.objects.select_related("area", "owner").prefetch_related("reviews")')
    o.replace("@T@nearby.html", '''    <span class="text-end">{{ result.km }} km<br><small>Rs {{ result.provider.rate }} per hour</small></span>
''', '''    <span class="text-end">
      <strong>Score {{ result.score }}</strong><br>
      <small>
        {{ result.km }} km ({{ result.near_points }} of 60) |
        {% with stars=result.provider.average_stars %}{% if stars %}{{ stars }} stars{% else %}No reviews{% endif %}{% endwith %}
        ({{ result.rating_points }} of 40) | Rs {{ result.provider.rate }} per hour
      </small>
    </span>
''')
    o.replace("@T@provider_list.html", '''</strong> per hour</p>
''', '''</strong> per hour,
          {% with stars=provider.average_stars %}{% if stars %}{{ stars }} stars{% else %}no reviews yet{% endif %}{% endwith %}
        </p>
''')
    o.replace("@T@provider_detail.html", '''  </div>
</div>
{% endblock %}''', '''  </div>
</div>
<div class="card card-body mt-3">
  <h2 class="h5">Reviews</h2>
  {% for review in provider.reviews.all %}
  <p class="mb-2">
    <strong>{{ review.stars }} of 5</strong> {{ review.comment }}
    {% if review.is_sample %}<span class="badge text-bg-secondary">Sample review</span>{% endif %}
  </p>
  {% empty %}
  <p class="mb-0">No reviews yet.</p>
  {% endfor %}
</div>
{% endblock %}''')
    o.replace(S, "import Area, Provider\n", "import Area, Provider, Review\n")
    o.replace(S, '''

class Command(BaseCommand):''', '''
# One group of stars for each provider. An empty group means no reviews yet.
STARS = [[5, 5, 4, 5], [5], [4, 4, 5], [3, 4], [5, 4, 5, 5, 4], [4, 4], [3, 2, 4], [4, 5, 4],
         [4, 5], [5, 5, 5, 4], [], [4, 3, 4], [5, 5, 4], [4], [5, 4, 4], [3, 3],
         [4, 4, 5, 4], [2, 3, 3], [5, 4], [4, 4], [5, 5, 5, 5, 4], [4, 5, 4], [3, 4, 4], []]
COMMENTS = {
    5: "Excellent work and on time.", 4: "Good work, fair price.",
    3: "Work was fine but came late.", 2: "The problem came back after a week.",
}


class Command(BaseCommand):''')
    o.replace(S, '''                Provider.objects.get_or_create(''', '''                provider, created = Provider.objects.get_or_create(''')
    o.replace(S, '''"phone": f"00000{number:05d}",
                })
''', '''"phone": f"00000{number:05d}",
                })
                if created or not provider.reviews.filter(is_sample=True).exists():
                    for stars in STARS[number - 1]:
                        Review.objects.create(provider=provider, stars=stars,
                                              comment=COMMENTS[stars], is_sample=True)
''')
    o.replace("services_app/admin.py", "import Area, Provider\n", "import Area, Provider, Review\n")
    o.append("services_app/admin.py", '''

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["provider", "stars", "comment", "is_sample"]
    list_filter = ["stars", "is_sample"]
''')

LESSON = k.t(dict(
    title="Main logic: rank by distance and rating",
    goal="Give every provider a score from 0 to 100, using distance and reviews.",
    outcomes=["Turn two facts into one score", "Make ratings fair with few reviews", "Show the user how the score was made"],
    analogy="Choosing a restaurant is the same. One is close but average, another is far but famous. In your head you give points for both and add them.",
    concepts=[("Weighted score", "Each fact gets a share of the points. Here distance has 60 and rating has 40."),
              ("Fair rating", "One 5-star review is not strong proof, so we mix in three imaginary 3-star reviews."),
              ("Transparency", "We show the points, so users understand the order.")],
    code=[("services_app/services/ranking.py", "def fair_rating", 3, "A fair rating", ["One 5-star review gives 3.5, not 5.", "Many good reviews move the number closer to 5."]),
          ("services_app/services/ranking.py", "def score", 5, "Points for near and good", ["0 km gives all 60 points. The maximum distance gives 0.", "1 star gives 0 points and 5 stars give 40."]),
          ("services_app/services/ranking.py", "def rank", 4, "Sort by score", ["The minus sign puts the highest score first.", "If two scores are equal, the nearer one wins."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/nearby/?category=electrician&max_km=10&lat=23.03&lng=72.578",
    build=["Create the `Review` model and migrate.", "Add sample reviews to `seed_demo.py` and run it.", "Write `services/ranking.py`.", "Use `rank` in `find_nearby`.", "Show the score and its points in the list.", "Show reviews on the provider page."],
    expected=["The electrician Bright Spark Electric is first with a score of 79", "Each result shows points for distance and rating", "Sample reviews have a clear Sample review badge"],
    mistakes=[("`ZeroDivisionError`", "A provider can have no reviews. The three imaginary reviews solve this."),
              ("The worst provider is first", "Sort with a minus sign: `-result[\"score\"]`."),
              ("The page makes too many database queries", "Add `prefetch_related(\"reviews\")`.")],
    task=["Create a Review model with stars from 1 to 5.", "Write a fair rating function.", "Calculate a score from distance and rating.", "Sort the results and show the points."],
    done=["A provider without reviews still gets a score", "You can explain the score of the first result on paper"],
    extra="Let the user choose what is more important: distance or rating.",
    quiz=[("What is the fair rating of one 5-star review?", "3.5, because (5 + 9) / 4 = 3.5."),
          ("How many points does a provider at 0 km get for distance?", "60."),
          ("Why do we show the points to the user?", "So the order is easy to understand and trust.")]))
