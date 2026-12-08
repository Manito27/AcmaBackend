# Backend Django e Supabase

O Django continua a expor a API REST usada pelo frontend. A integração preparada usa o PostgreSQL gerido pelo Supabase através do ORM do Django. As tabelas e autenticação atuais do Django continuam a ser criadas pelas migrações do próprio projeto; Supabase Auth não está ativado nesta configuração.

## Desenvolvimento local

1. Crie e ative um ambiente virtual Python.
2. Instale as dependências com `pip install -r requirements.txt`.
3. Se ainda não tiver um `.env` local, copie `.env.example` para `.env` e defina `SECRET_KEY`.
4. Com `DATABASE_URL` vazio e `DEBUG=True`, o Django usa `db.sqlite3` localmente.
5. Execute `python manage.py migrate` e depois `python manage.py runserver`.

Não sobrescreva um `.env` local que já contenha as suas configurações.

## Ligar o PostgreSQL do Supabase

1. No Supabase, abra **Connect** e copie a URI do banco de dados.
2. Defina essa URI como `DATABASE_URL` no `.env` local ou nas variáveis do serviço que executa Django.
3. Mantenha `DB_SSL_REQUIRE=True`.
4. Para um backend Django persistente, use a ligação direta. Se o servidor só tiver IPv4 e o projeto não tiver o add-on IPv4, use a URI **Session pooler**. Use **Transaction pooler** apenas para runtimes curtos/serverless; nesse modo a configuração já desativa os cursores do servidor do Django.
5. Execute `python manage.py migrate` para criar as tabelas Django no projeto Supabase. Crie o administrador com `python manage.py createsuperuser`.

Copie a URI completa do painel, incluindo o host e utilizador indicados para o método escolhido. Codifique caracteres especiais da palavra-passe como URL encoding antes de montar uma URI manualmente. Não coloque essa URI no frontend.

As migrações criam o esquema no Supabase, mas não copiam os registos de `db.sqlite3` nem os ficheiros da pasta `media`. A transferência dos dados atuais deve ser planeada separadamente antes de apontar produção para o novo banco.

### Modos de ligação

| `DB_POOLER_MODE` | Quando usar |
| --- | --- |
| `direct` | Backend persistente com conectividade IPv6 ou add-on IPv4; recomendado para migrações. |
| `session` | Backend persistente numa rede apenas IPv4, sem add-on IPv4. |
| `transaction` | Runtime serverless/curto que precisa do pooler de transações. |

## Ficheiros em Supabase Storage

O campo `Certificado.arquivos` e os restantes `FileField`/`ImageField` usam o storage definido em `STORAGES`. Localmente, sem credenciais, continuam a usar `MEDIA_ROOT`. Quando as cinco variáveis `AWS_*` estão completas o storage S3 do Supabase é activado automaticamente; também pode activá-lo explicitamente com `USE_SUPABASE_STORAGE=True`. No Render, a aplicação recusa iniciar sem storage persistente configurado, porque o disco local do serviço é efémero.

1. No painel Supabase, abra **Storage** e active a ligação **S3** nas definições do Storage.
2. Crie o bucket `documentos` como **privado** (ou indique outro nome em `AWS_STORAGE_BUCKET_NAME`).
3. Na configuração S3, crie/consulte as Access Keys e copie o endpoint e a região apresentados pelo Supabase.
4. Configure no `.env` local ou no ambiente do Render: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_ENDPOINT_URL` e `AWS_S3_REGION_NAME`.
5. No Render, defina também `USE_SUPABASE_STORAGE=True` e `DEBUG=False`.

As chaves S3 são de servidor, têm acesso amplo ao Storage e não respeitam RLS; nunca as coloque no React nem as envie em respostas API. O Django cria URLs S3 assinados por 5 minutos e não torna o bucket público. Os endpoints de certificados actuais usam `AllowAny`; por isso não é possível garantir que só utilizadores autenticados recebam os URLs sem alterar as permissões, alteração fora do âmbito autorizado desta tarefa.

Os nomes armazenados na base de dados são caminhos relativos (por exemplo, `documentos/ficheiro.pdf`) e não precisam de migration de esquema. Activar o novo backend não copia automaticamente os ficheiros antigos. Os ficheiros que ainda existirem em `media/` podem ser enviados de novo pelo formulário actual; ficheiros que só existiam no disco efémero do Render precisam de ser recuperados de uma cópia e carregados novamente. Não foi encontrada a factura `factura-ML26120761A260_2.pdf` nem o certificado citado na pasta local do projecto.

Para copiar os documentos locais que ainda existam e estejam referenciados pela tabela de certificados, configure o `DATABASE_URL` correcto, active o storage e execute primeiro `python manage.py migrate_media_to_supabase` (simulação). Revise os caminhos e depois execute `python manage.py migrate_media_to_supabase --execute`. O comando mantém os nomes, não altera os registos e informa ficheiros que já não existem localmente. Para desenvolvimento local sem storage, mantenha `USE_SUPABASE_STORAGE=False`; o Django serve os ficheiros locais apenas com `DEBUG=True`. Para testar a ligação real, use um bucket de teste e configure as variáveis acima. Não é necessária migration do banco para mudar o backend de ficheiros.

## Segurança e produção

- Defina `DEBUG=False`, `SECRET_KEY`, `ALLOWED_HOSTS` e `DATABASE_URL` explicitamente no ambiente de produção. Sem `DATABASE_URL`, o Django recusa iniciar com `DEBUG=False`.
- `.env` é configuração local e não deve ser versionado. Use variáveis secretas do serviço de deploy para produção.
- A aplicação usa a autenticação Django existente. Esta ligação ao PostgreSQL não migra contas para Supabase Auth nem cria automaticamente políticas RLS para os endpoints REST.
- Revise as permissões dos endpoints da API antes de expor dados reais no novo banco.

## Referências

- [Conexões PostgreSQL do Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres)
- [Supabase Storage compatível com S3](https://supabase.com/docs/guides/storage/s3/compatibility)
- [Autenticação S3 do Supabase](https://supabase.com/docs/guides/storage/s3/authentication)
- [Backend S3 do django-storages](https://django-storages.readthedocs.io/en/latest/backends/amazon-S3.html)
