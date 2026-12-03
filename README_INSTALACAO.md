# Canastra HUB

Sistema web do **Canastra HUB** (IFMG – Campus Bambuí), desenvolvido em **Django** com banco **PostgreSQL**. Reúne hubs de inovação, vagas e currículos, eventos, treinamentos, reserva de salas, área administrativa e um módulo de *matching* (compatibilidade entre candidatos e vagas, e entre interesses e produtos).

Este documento ensina a instalar e rodar o projeto do zero. Todos os comandos abaixo existem no repositório (`manage.py`, `Dockerfile`, `docker-compose.yml`, `requirements.txt`, `.env.example`).

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Pré-requisitos](#2-pré-requisitos)
3. [Clonando o repositório](#3-clonando-o-repositório)
4. [Configuração do `.env`](#4-configuração-do-env)
5. [Caminho A: rodando com Docker](#5-caminho-a-rodando-com-docker)
6. [Caminho B: rodando localmente (sem Docker para o app)](#6-caminho-b-rodando-localmente)
7. [Integrações externas](#7-integrações-externas)
8. [E-mail semanal de vagas compatíveis](#8-e-mail-semanal-de-vagas-compatíveis)
9. [Testes e validação](#9-testes-e-validação)
10. [Solução de problemas](#10-solução-de-problemas)

---

## 1. Visão geral

| Item | Detalhe |
|---|---|
| Framework | Django (`>=4.2,<6.0`, ver `requirements.txt`) |
| Linguagem | Python 3.11 (versão usada no `Dockerfile`) |
| Banco de dados | PostgreSQL (imagem `postgres:15-alpine` no Docker) |
| Autenticação | Usuário próprio (`UsuarioBase`) com login por **e-mail** |
| Arquivos estáticos | `resources/static` (não é necessário `collectstatic` em desenvolvimento) |
| Uploads | pasta `media/` |
| Integrações | Google Apps Script (e-mail, agenda de salas, recuperação de senha) – **opcionais** para subir o sistema |

**Node.js não é necessário.** O arquivo `mailer.js` é código do Google Apps Script e roda na nuvem do Google, não na sua máquina.

## 2. Pré-requisitos

Instale conforme o caminho escolhido.

**Para os dois caminhos**

- [Git](https://git-scm.com/downloads)

**Caminho A (Docker)**

- [Docker Desktop](https://docs.docker.com/get-docker/) (inclui o `docker compose`)

**Caminho B (local)**

- [Python 3.11](https://www.python.org/downloads/) (ou um ambiente [conda](https://docs.conda.io/en/latest/) com Python 3.11)
- [PostgreSQL](https://www.postgresql.org/download/) instalado e em execução (o Docker usa a versão 15; recomenda-se a mesma)

Versões com as quais o projeto foi testado pela equipe: Git 2.55, conda 26.5, Python 3.11.9, Django 5.2.

> **Primeira instalação é demorada.** O `requirements.txt` inclui `chromadb` e `sentence-transformers` (usados no matching), que baixam muitos pacotes. Pode levar vários minutos e consumir alguns GB de disco.

## 3. Clonando o repositório

```bash
git clone <URL-DO-REPOSITORIO> Canastra-HUB
cd Canastra-HUB
git checkout main
```

Substitua `<URL-DO-REPOSITORIO>` pela URL do repositório no GitHub (botão **Code** da página do projeto).

## 4. Configuração do `.env`

O arquivo `.env` **não é versionado** (está no `.gitignore`) e guarda senhas e chaves. Crie-o a partir do modelo:

```bash
# Linux / macOS / Git Bash
cp .env.example .env

# Windows (cmd)
copy .env.example .env
```

Edite o `.env` e preencha, no mínimo:

| Variável | O que é | Observação |
|---|---|---|
| `SECRET_KEY` | Chave secreta do Django | Gere com o comando abaixo |
| `DEBUG` | `True` em desenvolvimento | Use `False` em produção |
| `ALLOWED_HOSTS` | Hosts aceitos, separados por vírgula | `*` no modelo (apenas desenvolvimento) |
| `DB_NAME` | Nome do banco | modelo: `db_canastra` |
| `DB_USER` | Usuário do PostgreSQL | modelo: `postgres` |
| `DB_PASSWORD` | Senha do PostgreSQL | **defina a sua** |
| `DB_HOST` | Endereço do banco | `localhost` (local) – o Docker sobrescreve para `db` |
| `DB_PORT` | Porta do banco | veja a tabela abaixo |

Gerar uma `SECRET_KEY`:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

**Qual `DB_PORT` usar?**

| Situação | `DB_HOST` | `DB_PORT` |
|---|---|---|
| Caminho B com PostgreSQL instalado na máquina | `localhost` | `5432` (padrão do PostgreSQL) |
| Caminho B usando só o banco do Docker (`docker compose up -d db`) | `localhost` | `5433` (porta publicada no `docker-compose.yml`) |
| Caminho A (tudo no Docker) | ignorado (o compose usa `db`) | ignorado (o compose usa a interna `5432`) |

As demais variáveis (e-mail, agenda, recuperação de senha, matching, e-mail semanal) são opcionais para subir o sistema; veja a seção [Integrações externas](#7-integrações-externas).

> **Nunca** faça commit do `.env`, nem cole senhas, tokens ou chaves em issues, chats ou no README.

## 5. Caminho A: rodando com Docker

Com o `.env` pronto (seção 4), na raiz do projeto:

```bash
docker compose up --build
```

O que sobe:

| Serviço | Função |
|---|---|
| `db` | PostgreSQL 15, publicado na porta **5433** da sua máquina |
| `web` | Executa `python manage.py migrate` e depois `runserver` na porta **8000** |
| `scheduler` | Agendador do e-mail semanal de vagas (`agendador_vagas_semanais`) |

Com os containers de pé, em **outro terminal** (na mesma pasta):

```bash
# dados iniciais do sistema (hubs, etc.)
docker compose exec web python manage.py inicializa_sistema

# usuário administrador (o comando pergunta os dados)
docker compose exec web python manage.py createsuperuser
```

Acesse: <http://localhost:8000>

Para parar: `Ctrl+C` no terminal do compose, ou `docker compose down` (mantém os dados do banco). `docker compose down -v` apaga também o volume do banco.

## 6. Caminho B: rodando localmente

### 6.1 Crie o banco

Crie um banco PostgreSQL vazio com o mesmo nome do `DB_NAME` do `.env` (modelo: `db_canastra`), por exemplo pelo **pgAdmin** ou, se o `psql` estiver no seu PATH:

```bash
psql -U postgres -c "CREATE DATABASE db_canastra;"
```

> No Windows, o `psql` costuma não estar no PATH. Use o pgAdmin ou o "SQL Shell (psql)" instalado junto com o PostgreSQL.

Alternativa: subir só o banco pelo Docker (`docker compose up -d db`) e usar `DB_HOST=localhost` e `DB_PORT=5433` no `.env`.

### 6.2 Ambiente virtual e dependências

**Com `venv`:**

```bash
python -m venv venv

# Windows (cmd)
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

**Ou com conda** (a equipe também usa):

```bash
conda create -n canastra python=3.11
conda activate canastra
pip install -r requirements.txt
```

### 6.3 Migrações, dados iniciais e administrador

```bash
python manage.py migrate
python manage.py inicializa_sistema
python manage.py createsuperuser
```

- `migrate` cria as tabelas.
- `inicializa_sistema` (em `sistema/management/commands`) carrega os dados iniciais.
- `createsuperuser` cria o administrador; o login do sistema é por **e-mail**.
- Não é necessário rodar `makemigrations` para instalar: as migrações já estão no repositório. Só use `makemigrations` se você alterar models.
- Não é necessário `collectstatic` em desenvolvimento (não há `STATIC_ROOT` configurado).

### 6.4 Iniciar o servidor

```bash
python manage.py runserver
```

Acesse: <http://localhost:8000>

## 7. Integrações externas

Todas usam **Google Apps Script** publicado como web app. **Sem elas o sistema sobe e funciona**, mas as funções abaixo ficam indisponíveis.

| Integração | Variáveis do `.env` | Obrigatória? | Sem ela |
|---|---|---|---|
| Banco PostgreSQL | `DB_*` | **Sim** | O sistema não inicia |
| Chave do Django | `SECRET_KEY` | **Sim** | Veja seção 4 |
| E-mail (Apps Script + Gmail) | `GAS_EMAIL_URL`, `GAS_API_SECRET`, `EMAIL_HUB_APROVACAO` | Não | Não são enviados e-mails (inclusive o semanal e os pedidos de aprovação de reservas) |
| Agenda das salas | `APPS_SCRIPT_URL`, `APPS_SCRIPT_TOKEN` | Não | Reservas não são sincronizadas com a agenda |
| Recuperação de senha | `RECUPERACAO_URL`, `RECUPERACAO_API_KEY` | Não | "Esqueci minha senha" não funciona |

Os valores reais (URLs e segredos) são fornecidos pela coordenação/responsável do projeto. O segredo de `GAS_API_SECRET` deve ser **idêntico** ao `API_SECRET` configurado nas propriedades do script de e-mail (`mailer.js`) no Google Apps Script.

## 8. E-mail semanal de vagas compatíveis

Envia aos candidatos um e-mail com vagas compatíveis (matching). Exige a integração de e-mail da seção 7.

Disparo manual (pode ser repetido na mesma semana sem duplicar envios):

```bash
python manage.py enviar_vagas_semanais
```

Só para alguns candidatos (e-mail ou id):

```bash
python manage.py enviar_vagas_semanais --usuario ana@exemplo.com --usuario 42
```

Simular sem enviar nem gravar nada:

```bash
python manage.py enviar_vagas_semanais --simular
```

No Docker:

```bash
docker compose exec web python manage.py enviar_vagas_semanais
```

Agendador contínuo, que dispara no dia/horário definidos no `.env` (é o serviço `scheduler` do `docker-compose.yml`):

```bash
python manage.py agendador_vagas_semanais
```

Configuração no `.env` (ver `.env.example`): `SITE_URL`, `VAGAS_EMAIL_DIA_SEMANA` (0=segunda … 6=domingo), `VAGAS_EMAIL_HORARIO` (HH:MM, horário de Brasília), `VAGAS_EMAIL_SCORE_MINIMO`, `VAGAS_EMAIL_LIMITE`, `VAGAS_EMAIL_TENTATIVAS`.

O resultado de cada envio (enviado/falha, vagas, tentativas, erro) fica em **"Envio vagas emails"** na área administrativa.

## 9. Testes e validação

Rodar a suíte de testes (Caminho B):

```bash
python manage.py test
```

No Docker:

```bash
docker compose exec web python manage.py test
```

O Django cria e apaga automaticamente um banco temporário `test_<DB_NAME>` (ex.: `test_db_canastra`). O usuário do PostgreSQL precisa ter permissão de criar bancos.

**Checklist de instalação bem-sucedida**

- [ ] `python manage.py migrate` termina sem erro
- [ ] `python manage.py inicializa_sistema` termina sem erro
- [ ] `python manage.py createsuperuser` cria o administrador
- [ ] <http://localhost:8000> abre a página inicial
- [ ] Login com o administrador criado funciona
- [ ] A página de hubs lista os hubs carregados
- [ ] `python manage.py test` termina com `OK`

## 10. Solução de problemas

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `could not connect to server` / `connection refused` | PostgreSQL parado ou `DB_HOST`/`DB_PORT` errados | Inicie o PostgreSQL; confira a tabela de portas da seção 4 |
| `password authentication failed` | `DB_USER`/`DB_PASSWORD` do `.env` não conferem | Corrija o `.env`; no Docker, a senha só vale na **primeira** criação do volume (`docker compose down -v` recria o banco, apagando os dados) |
| `database "db_canastra" does not exist` | Banco não criado | Crie o banco (seção 6.1) |
| `InconsistentMigrationHistory` ou `column ... does not exist` | Banco local de uma versão antiga do projeto | Em ambiente de desenvolvimento: recrie o banco vazio e rode `migrate` de novo |
| `ImproperlyConfigured` ao iniciar | Variável do `.env` ausente ou inválida (por exemplo, `VAGAS_EMAIL_*`) | Compare seu `.env` com o `.env.example` |
| `ModuleNotFoundError` | Ambiente virtual não ativado ou dependências não instaladas | Ative o ambiente e rode `pip install -r requirements.txt` |
| Erro ao instalar `psycopg2-binary` | Versão de Python sem pacote pronto | Use Python 3.11 |
| Porta 8000 ou 5433 em uso | Outro programa ocupando a porta | Feche o outro programa ou altere a porta (`runserver 8001` / `ports` no compose) |
| Aviso `fitz` / `DeprecationWarning` ao iniciar | Aviso da biblioteca `pymupdf` | Inofensivo; pode ser ignorado |
| `permission denied to create database` ao rodar testes | Usuário sem permissão de criar bancos | Use um usuário com `CREATEDB` |
| E-mails não chegam | Integração de e-mail não configurada | Veja a seção 7 e o log da planilha do Apps Script |
| Sessão expira rápido | Sessão configurada para 15 minutos (`SESSION_COOKIE_AGE=900`) | Comportamento esperado |

## Estrutura resumida

- `manage.py` – entrada dos comandos Django
- `requirements.txt` – dependências Python
- `.env.example` – modelo das variáveis de ambiente
- `Dockerfile` e `docker-compose.yml` – execução com Docker
- `resources/` – templates e arquivos estáticos
- `sistema/` – comando de dados iniciais
- `mailer.js` – código do Google Apps Script de e-mail (roda no Google, não aqui)