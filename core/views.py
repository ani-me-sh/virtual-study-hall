from django.http import HttpResponse


def home(request):
    return HttpResponse('StudyHall is running', content_type='text/plain; charset=utf-8')
