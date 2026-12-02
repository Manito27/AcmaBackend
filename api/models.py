from django.conf import settings
from django.db import models


class Utente(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="utente",
    )
    nome = models.CharField(max_length=100)
    apelido = models.CharField(max_length=100)
    nuit = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    endereco = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.nome} {self.apelido}"


class Administrador(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="administrador",
    )
    nome = models.CharField(max_length=100)
    apelido = models.CharField(max_length=100)
    email = models.EmailField()
    contacto = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        nome_completo = f"{self.nome} {self.apelido}".strip()
        return nome_completo or self.user.username


class Certificado(models.Model):
    id = models.BigAutoField(primary_key=True)
    titulo = models.CharField(max_length=200)
    descricao = models.TextField(blank=True, null=True)
    data_emissao = models.DateField()
    validade = models.DateField(blank=True, null=True)
    arquivos = models.FileField(upload_to="documentos/", null=True, blank=True)

    def __str__(self):
        return self.titulo


class UtenteCertificado(models.Model):
    utente = models.ForeignKey(Utente, on_delete=models.CASCADE, related_name="certificados")
    certificado = models.ForeignKey(
        Certificado,
        on_delete=models.CASCADE,
        related_name="utentes",
    )
    data_atribuicao = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ("utente", "certificado")

    def __str__(self):
        return f"{self.utente} — {self.certificado}"
