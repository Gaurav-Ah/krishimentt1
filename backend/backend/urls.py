"""
URL configuration for backend project.
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from django.views.decorators.cache import never_cache

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]

# Error handlers
handler404 = 'api.views.error_handlers.handler404'
handler500 = 'api.views.error_handlers.handler500'

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Serve the React frontend for any other route (must be last)
urlpatterns += [
    re_path(r'^(?P<path>.*)$', never_cache(TemplateView.as_view(template_name='index.html'))),
]
