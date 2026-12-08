from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),  # <--- adiciona a app api
]
# Servir media pelo Django apenas no desenvolvimento local. Em produção os
# FileField usam o URL assinado do storage configurado em STORAGES.
if settings.DEBUG and not settings.USE_SUPABASE_STORAGE:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
