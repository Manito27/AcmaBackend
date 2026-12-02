from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AdministradorViewSet,
    CertificadoViewSet,
    LoginView,
    UtenteCertificadoViewSet,
    UtenteViewSet,
)

router = DefaultRouter()
router.register(r"utentes", UtenteViewSet, basename="utente")
router.register(r"administradores", AdministradorViewSet, basename="administrador")
router.register(r"certificados", CertificadoViewSet, basename="certificado")
router.register(
    r"utente-certificados",
    UtenteCertificadoViewSet,
    basename="utente-certificado",
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("", include(router.urls)),
]