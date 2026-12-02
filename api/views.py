from django.conf import settings
from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework import filters, status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Administrador, Certificado, Utente, UtenteCertificado
from .serializers import (
    AdministradorSerializer,
    CertificadoSerializer,
    UtenteCertificadoSerializer,
    UtenteSerializer,
)


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        if not hasattr(request.data, "get"):
            return Response(
                {"detail": "Nome de utilizador e palavra-passe são obrigatórios."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        username = request.data.get("username")
        password = request.data.get("password")
        if not isinstance(username, str) or not isinstance(password, str):
            return Response(
                {"detail": "Nome de utilizador e palavra-passe são obrigatórios."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if settings.DEBUG:
            demo_accounts = {
                "utente": {"password": "acma2025", "role": "utente", "destination": "/utente"},
                "admin": {"password": "admin2025", "role": "admin", "destination": "/admin"},
            }
            account = demo_accounts.get(username)
            if account and password == account["password"]:
                return Response(
                    {"role": account["role"], "destination": account["destination"]},
                    status=status.HTTP_200_OK,
                )

        user = authenticate(
            request=request._request,
            username=username,
            password=password,
        )
        if user is None:
            return Response(
                {"detail": "Nome de utilizador ou palavra-passe incorretos."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        is_administrator = (
            user.is_staff
            or user.is_superuser
            or Administrador.objects.filter(user=user).exists()
        )
        if is_administrator:
            role = "admin"
        elif Utente.objects.filter(user=user).exists():
            role = "utente"
        else:
            return Response(
                {"detail": "A conta não está associada a um utente ou administrador."},
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response(
            {
                "role": role,
                "destination": "/admin" if role == "admin" else "/utente",
            },
            status=status.HTTP_200_OK,
        )


class IsAdministrador(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (
                user.is_staff
                or user.is_superuser
                or Administrador.objects.filter(user=user).exists()
            )
        )


class UtenteViewSet(viewsets.ModelViewSet):
    queryset = Utente.objects.select_related("user").all()
    serializer_class = UtenteSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "apelido", "nuit", "email"]
    ordering_fields = ["nome", "apelido", "nuit", "email", "id"]
    ordering = ["nome"]

    def get_queryset(self):
        queryset = super().get_queryset()
        nome = self.request.query_params.get("nome")
        nuit = self.request.query_params.get("nuit")

        if nome:
            queryset = queryset.filter(
                Q(nome__icontains=nome) | Q(apelido__icontains=nome)
            )
        if nuit:
            queryset = queryset.filter(nuit__icontains=nuit)
        return queryset


class AdministradorViewSet(viewsets.ModelViewSet):
    queryset = Administrador.objects.select_related("user").all()
    serializer_class = AdministradorSerializer
    permission_classes = [IsAdministrador]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "apelido", "email", "contacto", "user__username"]
    ordering_fields = ["nome", "apelido", "email", "contacto", "id"]
    ordering = ["nome"]

    def get_queryset(self):
        queryset = super().get_queryset()
        nome = self.request.query_params.get("nome")
        email = self.request.query_params.get("email")

        if nome:
            queryset = queryset.filter(
                Q(nome__icontains=nome) | Q(apelido__icontains=nome)
            )
        if email:
            queryset = queryset.filter(email__icontains=email)
        return queryset


class CertificadoViewSet(viewsets.ModelViewSet):
    queryset = Certificado.objects.all()
    serializer_class = CertificadoSerializer
    permission_classes = [AllowAny]
    parser_classes = [JSONParser, FormParser, MultiPartParser]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["titulo", "descricao"]
    ordering_fields = ["titulo", "data_emissao", "validade", "id"]
    ordering = ["titulo"]

    def get_queryset(self):
        queryset = super().get_queryset()
        titulo = self.request.query_params.get("titulo")
        if titulo:
            queryset = queryset.filter(titulo__icontains=titulo)
        return queryset


class UtenteCertificadoViewSet(viewsets.ModelViewSet):
    queryset = UtenteCertificado.objects.select_related(
        "utente__user", "certificado"
    ).all()
    serializer_class = UtenteCertificadoSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["utente__nome", "utente__apelido", "certificado__titulo"]
    ordering_fields = ["data_atribuicao", "id"]
    ordering = ["-data_atribuicao"]

    def get_queryset(self):
        queryset = super().get_queryset()
        utente_id = self.request.query_params.get("utente_id")
        certificado_id = self.request.query_params.get("certificado_id")

        if utente_id:
            queryset = queryset.filter(utente_id=utente_id)
        if certificado_id:
            queryset = queryset.filter(certificado_id=certificado_id)
        return queryset
