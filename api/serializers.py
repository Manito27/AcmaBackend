from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from .models import Administrador, Certificado, Utente, UtenteCertificado


class UserSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name")
        read_only_fields = fields


class UtenteSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        write_only=True,
        required=False,
        max_length=150,
        validators=[
            *User._meta.get_field("username").validators,
            UniqueValidator(queryset=User.objects.all(), message="Este username ja esta registado."),
        ],
    )
    password = serializers.CharField(write_only=True, required=False, min_length=8, trim_whitespace=False)
    user = UserSummarySerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="user",
        write_only=True,
        required=False,
    )

    class Meta:
        model = Utente
        fields = (
            "id",
            "user",
            "user_id",
            "username",
            "password",
            "nome",
            "apelido",
            "nuit",
            "email",
            "telefone",
            "endereco",
        )

    def validate(self, attrs):
        if self.instance is not None:
            if "username" in attrs or "password" in attrs:
                raise serializers.ValidationError(
                    "Username e password so podem ser definidos durante a inscricao."
                )
            return attrs

        user = attrs.get("user")
        has_credentials = "username" in attrs or "password" in attrs
        if user and has_credentials:
            raise serializers.ValidationError(
                "Indique um user_id existente ou crie a conta com username e password."
            )
        if not user and not (attrs.get("username") and attrs.get("password")):
            raise serializers.ValidationError(
                {"username": "Username e password sao obrigatorios para criar a conta."}
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        username = validated_data.pop("username", None)
        password = validated_data.pop("password", None)
        if username is not None:
            validated_data["user"] = User.objects.create_user(
                username=username,
                password=password,
                email=validated_data["email"],
                first_name=validated_data["nome"],
                last_name=validated_data["apelido"],
            )
        return super().create(validated_data)


class AdministradorSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="user",
        write_only=True,
    )

    class Meta:
        model = Administrador
        fields = ("id", "user", "user_id", "nome", "apelido", "email", "contacto")


class CertificadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certificado
        fields = "__all__"


class UtenteCertificadoSerializer(serializers.ModelSerializer):
    utente = UtenteSerializer(read_only=True)
    certificado = CertificadoSerializer(read_only=True)
    utente_id = serializers.PrimaryKeyRelatedField(
        queryset=Utente.objects.all(),
        source="utente",
        write_only=True,
    )
    certificado_id = serializers.PrimaryKeyRelatedField(
        queryset=Certificado.objects.all(),
        source="certificado",
        write_only=True,
    )

    class Meta:
        model = UtenteCertificado
        fields = (
            "id",
            "utente",
            "certificado",
            "utente_id",
            "certificado_id",
            "data_atribuicao",
        )
