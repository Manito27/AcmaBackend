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

## Ficheiros em Supabase Storage (opcional)

O campo `Certificado.arquivos` usa armazenamento local por omissão. Para passar novos uploads para Supabase Storage:

1. Ative o protocolo S3 nas configurações de Storage do projeto Supabase.
2. Crie um bucket privado para documentos e gere as credenciais S3 nas configurações do Storage.
3. Preencha `SUPABASE_S3_ENDPOINT_URL`, `SUPABASE_S3_REGION`, `SUPABASE_S3_ACCESS_KEY_ID`, `SUPABASE_S3_SECRET_ACCESS_KEY` e `SUPABASE_STORAGE_BUCKET` no ambiente do Django.
4. Defina `USE_SUPABASE_STORAGE=True`.

O endpoint costuma ter o formato `https://<project-ref>.storage.supabase.co/storage/v1/s3`; confirme o endpoint e a região no painel. O backend usa URLs assinadas de curta duração para buckets privados. As credenciais S3 têm acesso amplo ao Storage: guarde-as apenas no servidor e nunca no React. Esta configuração não copia os ficheiros já existentes em `media/`.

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
