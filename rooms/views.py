from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RoomForm
from .models import Room, make_slug


def room_detail(request, slug):
    room = get_object_or_404(Room.objects.select_related('owner'), slug=slug)
    # Until memberships exist, only the owner may see a private room.
    if room.is_private and room.owner != request.user:
        raise Http404
    return render(request, 'rooms/detail.html', {'room': room})


@login_required
def create_room(request):
    if not request.user.email_verified:
        messages.warning(request, 'Confirm your email before creating a room.')
        return redirect('accounts:profile')
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            room = form.save(commit=False)
            room.owner = request.user
            room.slug = make_slug(room.name)
            room.save()
            messages.success(request, f'Room "{room.name}" created.')
            return redirect(room)
    else:
        form = RoomForm()
    return render(request, 'rooms/form.html', {'form': form, 'title': 'New room'})
