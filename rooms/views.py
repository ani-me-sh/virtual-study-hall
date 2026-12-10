from django.http import Http404
from django.shortcuts import get_object_or_404, render

from .models import Room


def room_detail(request, slug):
    room = get_object_or_404(Room.objects.select_related('owner'), slug=slug)
    # Until memberships exist, only the owner may see a private room.
    if room.is_private and room.owner != request.user:
        raise Http404
    return render(request, 'rooms/detail.html', {'room': room})
