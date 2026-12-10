from django.urls import path

from . import views

app_name = 'rooms'

urlpatterns = [
    # 'new/' must come before '<slug:slug>/', or "new" would be read as a slug.
    path('new/', views.create_room, name='create'),
    path('<slug:slug>/', views.room_detail, name='detail'),
]
