from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def root(request):
    return JsonResponse({'status': 'ok', 'api': '/api/', 'admin': '/admin/'})


urlpatterns = [
    path('', root, name='root'),
    path('admin/', admin.site.urls),
    path('api/', include('store.urls')),
]
