from django.contrib import admin

from .models import Post, Suggestion, Topic


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ["name", "hashtags"]
    search_fields = ["name", "hashtags"]


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "mood", "owner", "created_at"]
    list_filter = ["mood", "topic"]
    search_fields = ["title", "caption", "hashtags"]


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ["post", "mood", "source", "created_at"]
    list_filter = ["source", "mood"]
