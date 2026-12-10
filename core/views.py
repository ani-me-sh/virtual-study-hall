from django.core.paginator import Paginator
from django.shortcuts import render

from rooms.models import Room


def home(request):
    rooms = Room.objects.filter(is_private=False).select_related('owner')
    page_obj = Paginator(rooms, 12).get_page(request.GET.get('page'))
    return render(request, 'core/home.html', {'page_obj': page_obj})
