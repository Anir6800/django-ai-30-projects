"""Adds sample films. All films are invented for this course. Safe to run many times."""
from django.core.management.base import BaseCommand

from movies.models import Movie

# title | genre | moods | language | minutes | year | description
MOVIES = """
The Umbrella Inspector | comedy | funny, relaxing | hi | 104 | 2019 | A lazy officer must find who is stealing every umbrella in Mumbai one week before the rains.
Laddoo Heist | comedy | funny, exciting | hi | 115 | 2022 | Five cousins plan to take back their grandmother's secret recipe from a rich sweet shop owner.
Last Local to Karjat | drama | emotional, thoughtful | hi | 128 | 2021 | Two strangers miss the same train every night and slowly become family for each other.
The Kite Maker's Daughter | family | inspiring, emotional | hi | 98 | 2018 | A girl enters the city kite contest to save her father's small workshop.
Midnight at Lantern Haveli | horror | scary, exciting | hi | 110 | 2020 | Four students spend one night in an old house where the lamps light up by themselves.
Two Tickets to Shimla | romance | romantic, funny | hi | 122 | 2017 | Two people book the same train seat by mistake and must share a very long journey.
Signal Lost at Sector 7 | science | exciting, thoughtful | hi | 135 | 2023 | A young engineer receives a radio message that was sent from her own future.
The Slow Robot | animation | funny, inspiring | en | 88 | 2021 | The slowest robot in a factory shows the others why careful work is important.
Nine Doors of Mr Finch | mystery | thoughtful, exciting | en | 119 | 2016 | A clock maker leaves nine locked doors and only one key to his curious neighbour.
The Rain Cafe | romance | romantic, relaxing | en | 96 | 2019 | A small cafe opens only when it rains, and the same two guests always come.
Orbit of Glass | science | thoughtful, emotional | en | 142 | 2022 | The last person on a space station must decide which memories to send home.
The Cellar Whistler | horror | scary | en | 94 | 2015 | A family hears a song from the cellar, and each night it is a little closer.
Thunder Over Madurai | action | exciting | ta | 148 | 2020 | A retired stunt driver returns for one more race through the night city.
Grandpa's Secret Recipe | family | funny, relaxing | ta | 112 | 2018 | A grandfather opens a food stall and tells a different story about his sauce every day.
Strings of the Old Veena | music | emotional, inspiring | ta | 126 | 2017 | A shy student repairs a broken veena and finds the courage to play on stage.
The Lighthouse Riddle | mystery | exciting, scary | ta | 117 | 2023 | The light goes out every full moon, and a new keeper wants to know why.
Bullock Cart Grand Prix | comedy | funny, inspiring | te | 121 | 2021 | A village builds the fastest bullock cart in the district with parts from old scooters.
River of Red Stones | adventure | exciting, inspiring | te | 139 | 2019 | A geology student follows an old map up a river that nobody has crossed.
Letters Never Posted | romance | romantic, emotional | te | 130 | 2016 | A postman finds forty years of love letters and decides to deliver them.
Backwater Detective Club | mystery | funny, exciting | ml | 108 | 2022 | Three retired teachers in Alappuzha solve small crimes from their houseboat.
The Quiet Ferry | drama | relaxing, thoughtful | ml | 101 | 2018 | A ferry driver listens to the stories of his passengers during one long summer.
Monsoon Goalkeeper | drama | inspiring, exciting | ml | 116 | 2020 | A girl who is afraid of the ball becomes the goalkeeper of her school team.
Tramline Serenade | music | romantic, relaxing | bn | 106 | 2017 | A tram conductor in Kolkata writes songs for the passengers of the last tram.
The Tea Garden Map | adventure | exciting, funny | bn | 99 | 2021 | Two sisters follow a map that they found inside an old tea box.
"""


class Command(BaseCommand):
    help = "Add sample films"

    def handle(self, *args, **options):
        for line in MOVIES.strip().splitlines():
            parts = [part.strip() for part in line.split("|")]
            title, genre, moods, language, minutes, year, text = parts
            Movie.objects.get_or_create(title=title, owner=None, defaults={
                "genre": genre, "moods": moods, "language": language,
                "minutes": minutes, "year": year, "description": text,
            })
        genres = Movie.objects.values("genre").order_by("genre").distinct().count()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Movie.objects.count()} films, {genres} genres"
        ))
