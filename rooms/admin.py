from django.contrib import admin

from .models import Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'topic', 'owner', 'is_private', 'created_at']
    list_filter = ['is_private', 'topic']
    search_fields = ['name', 'slug', 'owner__username']
    prepopulated_fields = {'slug': ['name']}
    autocomplete_fields = ['owner']
