from django.contrib import admin

from .models import Administrador, Certificado, Utente, UtenteCertificado


@admin.register(Utente)
class UtenteAdmin(admin.ModelAdmin):
    list_display = ("nome", "apelido", "nuit", "email", "user")
    search_fields = ("nome", "apelido", "nuit", "email", "user__username")
    list_select_related = ("user",)


@admin.register(Administrador)
class AdministradorAdmin(admin.ModelAdmin):
    list_display = ("nome", "apelido", "email", "contacto", "user")
    search_fields = (
        "nome",
        "apelido",
        "email",
        "contacto",
        "user__username",
    )
    list_select_related = ("user",)


@admin.register(Certificado)
class CertificadoAdmin(admin.ModelAdmin):
    list_display = ("titulo", "data_emissao", "validade")
    search_fields = ("titulo", "descricao")
    list_filter = ("data_emissao", "validade")


@admin.register(UtenteCertificado)
class UtenteCertificadoAdmin(admin.ModelAdmin):
    list_display = ("utente", "certificado", "data_atribuicao")
    list_select_related = ("utente", "certificado")
    list_filter = ("data_atribuicao",)
    search_fields = ("utente__nome", "utente__apelido", "certificado__titulo")
