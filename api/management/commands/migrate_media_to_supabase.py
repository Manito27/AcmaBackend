from pathlib import Path, PurePosixPath

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.core.files.storage import default_storage

from api.models import Certificado


class Command(BaseCommand):
    help = (
        "Copia os ficheiros locais referenciados por certificados para o storage "
        "activo, mantendo os caminhos guardados na base de dados."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--execute",
            action="store_true",
            help="Envia os ficheiros para o storage. Sem esta opção, apenas simula.",
        )

    def handle(self, *args, **options):
        if not settings.USE_SUPABASE_STORAGE:
            raise CommandError(
                "Active USE_SUPABASE_STORAGE=True e configure as credenciais S3 antes de executar."
            )

        media_root = Path(settings.MEDIA_ROOT).resolve()
        execute = options["execute"]
        copied = 0
        already_present = 0
        missing = 0

        for certificado in (
            Certificado.objects.filter(arquivos__isnull=False)
            .exclude(arquivos="")
            .iterator()
        ):
            stored_name = certificado.arquivos.name
            if not stored_name:
                continue
            relative_name = PurePosixPath(stored_name)
            if (
                relative_name.is_absolute()
                or ".." in relative_name.parts
                or "\\" in stored_name
            ):
                raise CommandError(
                    f"Caminho de ficheiro inválido no certificado {certificado.pk}."
                )

            source_path = media_root.joinpath(*relative_name.parts).resolve()
            if not source_path.is_relative_to(media_root):
                raise CommandError(
                    f"O caminho do certificado {certificado.pk} sai de MEDIA_ROOT."
                )
            if not source_path.is_file():
                self.stderr.write(f"Em falta localmente: {stored_name}")
                missing += 1
                continue

            if not execute:
                self.stdout.write(f"Pronto para copiar: {stored_name}")
                copied += 1
                continue

            if default_storage.exists(stored_name):
                self.stdout.write(f"Já existe no Supabase: {stored_name}")
                already_present += 1
                continue

            with source_path.open("rb") as source:
                saved_name = default_storage.save(stored_name, File(source))

            if saved_name != stored_name:
                # file_overwrite=False pode criar outro nome numa corrida. Remover
                # esse objecto evita deixar um ficheiro órfão com nome inesperado.
                default_storage.delete(saved_name)
                raise CommandError(
                    f"O storage tentou alterar o caminho {stored_name}; cópia interrompida."
                )

            self.stdout.write(f"Copiado: {stored_name}")
            copied += 1

        mode = "Cópia concluída" if execute else "Simulação concluída"
        self.stdout.write(
            self.style.SUCCESS(
                f"{mode}: {copied} para copiar, {already_present} já existentes, "
                f"{missing} ficheiros locais em falta. A base de dados não foi alterada."
            )
        )
