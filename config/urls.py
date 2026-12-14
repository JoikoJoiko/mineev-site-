from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from content.views import home
from content.media import serve_media

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, view=serve_media, document_root=settings.MEDIA_ROOT)
