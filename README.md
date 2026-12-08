# Canastra-HUB

**Plataforma Web de Integração e Gestão de Oportunidades**

O Canastra-HUB é uma aplicação web desenvolvida para integrar usuários, empresas parceiras e prestadores de serviços, centralizando oportunidades, serviços e funcionalidades relacionados ao ecossistema institucional.

Este documento orienta a preparação do ambiente, a instalação, a configuração e a execução local do sistema. As instruções têm como referência principal o Windows, utilizando Anaconda, Python, Visual Studio Code, PostgreSQL e Git. Também é apresentada uma alternativa de execução com Docker.

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Tecnologias utilizadas](#2-tecnologias-utilizadas)
3. [Pré-requisitos](#3-pré-requisitos)
4. [Obtenção do código-fonte](#4-obtenção-do-código-fonte)
5. [Preparação do ambiente Python](#5-preparação-do-ambiente-python)
6. [Configuração do PostgreSQL](#6-configuração-do-postgresql)
7. [Variáveis de ambiente](#7-variáveis-de-ambiente)
8. [Instalação das dependências](#8-instalação-das-dependências)
9. [Banco de dados e migrations](#9-banco-de-dados-e-migrations)
10. [Execução do sistema](#10-execução-do-sistema)
11. [Integrações e serviços externos](#11-integrações-e-serviços-externos)
12. [Execução com Docker](#12-execução-com-docker)
13. [Testes e validação](#13-testes-e-validação)
14. [Solução de problemas](#14-solução-de-problemas)
15. [Estrutura de diretórios e boas práticas](#15-estrutura-de-diretórios-e-boas-práticas)

---

## 1. Visão geral

O Canastra-HUB é uma plataforma web que centraliza funcionalidades de integração, gestão e divulgação de oportunidades e serviços.

A aplicação oferece recursos para diferentes perfis de usuários, permitindo o gerenciamento de informações, oportunidades, empresas, eventos, treinamentos, agendamentos e serviços.

Entre as principais funcionalidades estão:

- Cadastro e gerenciamento de usuários;
- Gerenciamento de empresas e Hubs;
- Cadastro e divulgação de vagas;
- Gerenciamento de treinamentos;
- Gerenciamento de eventos;
- Agendamento de salas e espaços;
- Marketplace e interesses de compra;
- Sistema de compatibilidade (*matching*) entre oportunidades e perfis;
- Recomendações de vagas compatíveis;
- Autenticação e gerenciamento de contas;
- Envio de notificações e e-mails;
- Painel administrativo.

### 1.1. Arquitetura geral

A aplicação utiliza a arquitetura do Django, organizada em aplicações responsáveis por diferentes módulos do sistema.

De forma simplificada:

1. O usuário acessa a aplicação pelo navegador.
2. O Django recebe a requisição e identifica a rota correspondente.
3. A aplicação executa a lógica de negócio definida nas *views* e nos serviços.
4. Quando necessário, consulta ou modifica informações no PostgreSQL.
5. O Django retorna a página ou resposta ao navegador.
6. Para funcionalidades específicas, a aplicação pode se comunicar com serviços externos, como o Google Apps Script.

## 2. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem de programação principal |
| Django | Framework da aplicação web, rotas, modelos, autenticação e administração |
| PostgreSQL | Sistema gerenciador de banco de dados relacional |
| HTML | Estrutura das páginas |
| CSS | Estilização e apresentação visual |
| JavaScript | Interatividade das interfaces |
| python-dotenv | Leitura de configurações armazenadas no arquivo `.env` |
| Requests | Comunicação HTTP com serviços externos |
| psycopg2-binary | Driver de conexão entre Python e PostgreSQL |
| Pillow | Manipulação e processamento de imagens |
| ChromaDB | Armazenamento e consulta de dados vetoriais |
| Sentence Transformers | Processamento de representações semânticas |
| PyMuPDF | Leitura e manipulação de documentos PDF |
| Google Apps Script | Integração com serviços externos, especialmente e-mail e agenda |

As dependências Python estão declaradas no arquivo `requirements.txt`.

## 3. Pré-requisitos

As instruções a seguir consideram uma máquina Windows.

| Ferramenta | Utilização | Situação |
|---|---|---|
| Python 3.11.9 | Execução da aplicação | Versão adotada pelo tutorial da equipe |
| Anaconda | Gerenciamento do ambiente Python | Recomendado |
| Visual Studio Code | Edição e desenvolvimento | Recomendado |
| PostgreSQL | Banco de dados | Obrigatório |
| pgAdmin | Administração visual do banco | Opcional, recomendado |
| Git | Controle de versão e clonagem | Obrigatório |
| GitHub Desktop | Interface gráfica para Git | Opcional |
| Docker Desktop | Execução em contêineres | Opcional |

### 3.1. Anaconda Python

O Anaconda é utilizado para criar e gerenciar ambientes Python isolados, evitando que as bibliotecas de um projeto interfiram em outros projetos instalados na mesma máquina.

Download: https://www.anaconda.com/download

Após a instalação, abra o Anaconda Prompt ou PowerShell e verifique:

```powershell
conda --version
python --version
```

### 3.2. Visual Studio Code

O Visual Studio Code será utilizado para editar os arquivos do projeto, executar comandos e acompanhar o desenvolvimento.

Download: https://code.visualstudio.com/

Extensões recomendadas:

- Python;
- Pylance;
- PostgreSQL ou outra extensão de gerenciamento de banco de dados, caso desejado.

### 3.3. PostgreSQL e pgAdmin

O PostgreSQL é o banco de dados utilizado pelo Canastra-HUB. O ambiente Docker disponibilizado no repositório utiliza a imagem PostgreSQL 15. Para instalação manual, o tutorial da equipe recomenda PostgreSQL 16 ou superior.

Download: https://www.postgresql.org/download/

Durante a instalação, defina uma senha para o usuário administrador `postgres` e guarde essa informação para configurar posteriormente o arquivo `.env`.

O pgAdmin é uma ferramenta gráfica para administrar bancos PostgreSQL. Com ele, é possível criar bancos e usuários, consultar tabelas e registros, executar SQL e verificar a estrutura criada pelas migrations do Django.

Download: https://www.pgadmin.org/download/

### 3.4. Git e GitHub Desktop

O Git é utilizado para obter o código-fonte e controlar as alterações realizadas no projeto.

Download: https://git-scm.com/downloads

Verifique a instalação:

```powershell
git --version
```

O GitHub Desktop é opcional e oferece uma interface gráfica para clonar repositórios, alternar branches, visualizar alterações, criar commits e enviar alterações ao GitHub.

Download: https://desktop.github.com/

## 4. Obtenção do código-fonte

Repositório: https://github.com/vitorrmoraisss/Canastra-HUB

### 4.1. Clonagem pelo terminal

Abra o PowerShell, o Anaconda Prompt ou o terminal do VS Code. Escolha um diretório para armazenar o projeto e execute:

```powershell
cd C:\Users\SeuUsuario\Documents
git clone https://github.com/vitorrmoraisss/Canastra-HUB.git
cd Canastra-HUB
dir
```

O arquivo `manage.py` deve estar presente na raiz do projeto.

### 4.2. Clonagem pelo GitHub Desktop

1. Abra o GitHub Desktop.
2. Acesse **File**.
3. Selecione **Clone repository**.
4. Escolha a aba **URL**.
5. Informe `https://github.com/vitorrmoraisss/Canastra-HUB.git`.
6. Escolha o diretório onde deseja armazenar o projeto.
7. Clique em **Clone**.
8. Após a clonagem, abra a pasta do projeto no Visual Studio Code.

Caso o repositório não esteja acessível, verifique se sua conta possui permissão de acesso.

### 4.3. Seleção e atualização da branch

Para uma instalação inicial, utilize a branch principal:

```powershell
git switch main
git pull origin main
```

Caso esteja trabalhando em uma tarefa específica, consulte a equipe para identificar a branch correta.

> **Atenção:** branches diferentes podem possuir funcionalidades, modelos e migrations diferentes. Para evitar divergências, o código e o banco de dados devem corresponder à mesma versão do projeto.

## 5. Preparação do ambiente Python

Após obter o código-fonte, crie um ambiente Python exclusivo para o Canastra-HUB.

### 5.1. Verificar ambientes Conda existentes

```powershell
conda env list
```

Caso já exista um ambiente chamado `canastra`, verifique se ele corresponde à configuração atual do projeto antes de utilizá-lo.

### 5.2. Criar o ambiente virtual

Para criar um ambiente novo com Python 3.11.9:

```powershell
conda create -n canastra python=3.11.9
```

O Conda solicitará confirmação para instalar os pacotes necessários. Digite `y` e pressione Enter.

### 5.3. Ativar o ambiente

```powershell
conda activate canastra
```

Quando o ambiente estiver ativo, o terminal deverá apresentar `(canastra)` antes do caminho atual.

### 5.4. Atualizar o pip

```powershell
python -m pip install --upgrade pip
```

### 5.5. Abrir o projeto no Visual Studio Code

Com o terminal posicionado na raiz do projeto:

```powershell
code .
```

Caso o comando `code` não esteja disponível, abra o VS Code manualmente e selecione **File → Open Folder → Canastra-HUB**.

### 5.6. Configurar o interpretador Python no VS Code

1. Abra o VS Code.
2. Pressione `Ctrl + Shift + P`.
3. Digite **Python: Select Interpreter**.
4. Selecione o interpretador correspondente ao ambiente `canastra`.
5. Abra um novo terminal integrado.
6. Verifique se o terminal apresenta `(canastra)`.

Para conferir o interpretador utilizado:

```powershell
python --version
where.exe python
```

O caminho apresentado deve corresponder ao ambiente Conda `canastra`.

## 6. Configuração do PostgreSQL

Antes de executar as migrations do Django:

1. Instale o PostgreSQL.
2. Inicie o serviço do banco de dados.
3. Crie o banco `db_canastra`.
4. Configure o usuário e a senha no arquivo `.env`.

### 6.1. Criar o banco pelo pgAdmin

1. Abra o pgAdmin.
2. Expanda **Servers** e selecione o servidor PostgreSQL instalado.
3. Informe a senha do usuário `postgres`, caso solicitado.
4. Localize **Databases** e clique com o botão direito.
5. Selecione **Create → Database**.
6. No campo Database, informe `db_canastra`.
7. Em Owner, selecione o usuário que será utilizado pela aplicação.
8. Clique em **Save**.

O banco `db_canastra` deverá aparecer na lista de bancos de dados.

> Criar o banco não cria automaticamente as tabelas do sistema. As tabelas serão criadas posteriormente pelas migrations do Django.

### 6.2. Criar o banco pelo terminal PostgreSQL

No Windows, abra o SQL Shell (psql), instalado junto com o PostgreSQL. Informe os dados solicitados:

- Server: `localhost`;
- Database: `postgres`;
- Port: `5432`;
- Username: `postgres`;
- Password: senha definida na instalação.

Depois de conectar, execute:

```sql
CREATE DATABASE db_canastra;
```

Para verificar os bancos existentes:

```sql
\l
```

Para sair:

```sql
\q
```

A senha do usuário `postgres` é a senha configurada na instalação do PostgreSQL. Ela não deve ser presumida como `root`.

### 6.3. Usuários e permissões

A configuração local descrita no tutorial utiliza o usuário `postgres`. Para manter compatibilidade:

```env
DB_NAME=db_canastra
DB_USER=postgres
DB_PASSWORD=<SENHA_DO_POSTGRES>
DB_HOST=localhost
DB_PORT=5432
```

Em ambientes compartilhados, recomenda-se criar um usuário específico para a aplicação e conceder apenas as permissões necessárias.

## 7. Variáveis de ambiente

O Canastra-HUB utiliza variáveis de ambiente para armazenar informações de configuração. Essas informações ficam em um arquivo chamado `.env`, localizado na raiz do projeto.

> **Segurança:** o arquivo `.env` não deve ser enviado ao GitHub, pois pode conter senhas, tokens e chaves de integração.

### 7.1. Criar o arquivo .env

Na raiz do projeto existe um arquivo de exemplo chamado `.env.example`. Ele apresenta as variáveis utilizadas pelo projeto sem conter as credenciais reais.

No PowerShell, execute:

```powershell
Copy-Item .env.example .env
```

Depois, abra o arquivo `.env` no VS Code.

### 7.2. Configurar a chave secreta do Django

Gere uma chave própria para o ambiente local:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copie o resultado e substitua o valor de exemplo no `.env`:

```env
SECRET_KEY=<CHAVE_GERADA>
```

Não compartilhe essa chave nem a publique no repositório.

### 7.3. Configurar o ambiente de desenvolvimento

Para execução local:

```env
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
SITE_URL=http://localhost:8000
```

O `DEBUG=True` habilita recursos úteis durante o desenvolvimento, incluindo mensagens detalhadas de erro. Essa configuração não deve ser utilizada em produção.

### 7.4. Configurar o banco de dados

As variáveis devem corresponder ao banco criado no PostgreSQL:

```env
DB_NAME=db_canastra
DB_USER=postgres
DB_PASSWORD=<SENHA_DO_POSTGRES>
DB_HOST=localhost
DB_PORT=5432
```

### 7.5. Configurar integrações externas

As variáveis relacionadas aos serviços externos devem ser preenchidas conforme as credenciais disponibilizadas pela equipe.

**Serviço de e-mail:**

```env
GAS_EMAIL_URL=<URL_DO_SERVICO_DE_EMAIL>
GAS_API_SECRET=<SEGREDO_DO_SERVICO_DE_EMAIL>
```

**Agenda de salas:**

```env
APPS_SCRIPT_URL=<URL_DO_SERVICO_DE_AGENDA>
APPS_SCRIPT_TOKEN=<TOKEN_DO_SERVICO_DE_AGENDA>
```

Outras variáveis do projeto, como limites de currículo, *matching* e envio semanal de vagas, também estão documentadas no `.env.example`.

### 7.6. Conferir o arquivo .env

Antes de continuar, confira:

- [ ] O arquivo está na raiz do projeto.
- [ ] A variável `SECRET_KEY` possui uma chave válida.
- [ ] `DEBUG=True` está configurado para desenvolvimento local.
- [ ] `ALLOWED_HOSTS` contém `localhost` e `127.0.0.1`.
- [ ] As variáveis do banco correspondem ao PostgreSQL instalado.
- [ ] As credenciais externas foram configuradas quando necessárias.

Não cole o conteúdo completo do `.env` em chamados, mensagens públicas ou repositórios. Ao compartilhar um erro, oculte senhas e tokens.

## 8. Instalação das dependências

Com o ambiente Conda `canastra` ativado e o terminal posicionado na raiz do projeto, confirme que o arquivo `requirements.txt` está presente:

```powershell
dir
```

Atualize o pip e instale as dependências:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

O arquivo `requirements.txt` descrito no tutorial declara:

```text
Django>=4.2,<6.0
python-dotenv>=1.0.0
requests>=2.31.0
psycopg2-binary>=2.9.9
Pillow>=10.0.0
chromadb
sentence-transformers
pymupdf
```

A instalação pelo `requirements.txt` é o procedimento recomendado, pois utiliza as dependências declaradas no projeto.

### 8.1. Verificar a instalação do Django

```powershell
python -m django --version
```

### 8.2. Verificar as dependências

```powershell
python -m pip check
```

Se não houver problemas, o resultado esperado será:

```text
No broken requirements found.
```

## 9. Banco de dados e migrations

O Django utiliza migrations para controlar a evolução da estrutura do banco de dados. Uma migration representa uma alteração na estrutura do banco, como criação de tabelas, inclusão de campos ou alteração de relacionamentos.

O projeto possui migrations versionadas no repositório. Portanto, em uma instalação normal, não é necessário gerar migrations novas.

### 9.1. Verificar o estado das migrations

```powershell
python manage.py showmigrations
```

As migrations ainda não aplicadas aparecerão sem marcação de execução.

### 9.2. Aplicar as migrations

```powershell
python manage.py migrate
```

Esse comando aplica ao banco de dados as migrations existentes no projeto.

### 9.3. Conferir as migrations

Execute novamente:

```powershell
python manage.py showmigrations
```

As migrations aplicadas deverão aparecer marcadas com `[X]`.

### 9.4. Quando utilizar makemigrations?

O comando:

```powershell
python manage.py makemigrations
```

deve ser utilizado quando houver alterações nos modelos Python que precisem ser registradas em novas migrations.

Fluxo recomendado:

1. Uma pessoa desenvolvedora adiciona ou altera um campo em um modelo.
2. Executa `makemigrations` para gerar a migration correspondente.
3. Confere o arquivo gerado.
4. Versiona o arquivo no Git.
5. Aplica a alteração no banco com `migrate`.

Em uma instalação inicial, não execute `makemigrations` indiscriminadamente. Primeiro verifique se as migrations já estão disponíveis no repositório.

## 10. Execução do sistema

Após instalar as dependências, configurar o banco e aplicar as migrations, o sistema estará preparado para ser executado.

### 10.1. Verificar a configuração do Django

```powershell
python manage.py check
```

Resultado esperado:

```text
System check identified no issues (0 silenced).
```

### 10.2. Criar um usuário administrador

```powershell
python manage.py createsuperuser
```

O Django solicitará as informações necessárias para criar a conta administrativa.

### 10.3. Coletar arquivos estáticos

O projeto possui arquivos estáticos organizados em diretórios como `resources/static/`.

O comando de coleta é:

```powershell
python manage.py collectstatic
```

Ele reúne os arquivos estáticos em um diretório de destino configurado pelo Django. Para iniciar o servidor local em modo DEBUG, essa etapa normalmente não é necessária.

### 10.4. Iniciar o servidor

Certifique-se de que o terminal está na pasta que contém o arquivo `manage.py`. Execute:

```powershell
python manage.py runserver
```

A aplicação ficará disponível em:

- http://127.0.0.1:8000/
- http://localhost:8000/

### 10.5. Encerrar o servidor

No terminal onde o servidor foi iniciado, pressione `Ctrl + C`.

## 11. Integrações e serviços externos

Nem todas as integrações são necessárias para iniciar o servidor local. Entretanto, funcionalidades específicas podem depender de credenciais e serviços externos ativos.

### 11.1. Envio de e-mails

O projeto possui um serviço centralizado de envio de e-mails:

- `core/emails.py`: organiza os tipos de e-mail, assuntos e templates;
- `core/servico_email.py`: realiza a comunicação com o serviço externo.

O envio é realizado por meio de um Web App do Google Apps Script. As principais variáveis são:

```env
GAS_EMAIL_URL=<URL_DO_WEB_APP>
GAS_API_SECRET=<SEGREDO_DO_WEB_APP>
```

O segredo precisa corresponder ao valor configurado nas propriedades do serviço externo. Sem essas configurações, o servidor Django pode iniciar, mas o envio de e-mails não será realizado corretamente.

### 11.2. Agenda de salas

A aplicação possui integração com uma agenda externa, utilizada pelas funcionalidades de agendamento.

```env
APPS_SCRIPT_URL=<URL_DO_APPS_SCRIPT>
APPS_SCRIPT_TOKEN=<TOKEN_DO_APPS_SCRIPT>
```

As credenciais devem ser fornecidas pela equipe responsável pela integração.

### 11.3. Recuperação de senha e verificação de e-mail

O sistema possui fluxos de autenticação, verificação de e-mail e recuperação de senha. O serviço centralizado de e-mails possui tipos específicos para essas funcionalidades, incluindo `codigo_verificacao` e `recuperar_senha`.

Para testar os fluxos que dependem de envio de mensagens, é necessário que o serviço de e-mail esteja configurado e disponível.

### 11.4. E-mails semanais de vagas compatíveis

O módulo *matching* possui comandos para envio de recomendações de vagas aos usuários.

**Disparo manual:**

```powershell
python manage.py enviar_vagas_semanais
```

**Simular o processo sem enviar e-mails nem gravar registros:**

```powershell
python manage.py enviar_vagas_semanais --simular
```

**Direcionar o envio a um usuário específico:**

```powershell
python manage.py enviar_vagas_semanais --usuario usuario@exemplo.com
```

O README anterior do repositório também documenta a possibilidade de informar mais de um usuário (por e-mail ou ID), repetindo a opção `--usuario`.

**Agendador contínuo:**

```powershell
python manage.py agendador_vagas_semanais
```

Esse processo deve permanecer em execução para realizar os disparos programados.

As configurações relacionadas aos envios incluem:

```env
VAGAS_EMAIL_DIA_SEMANA=0
VAGAS_EMAIL_HORARIO=09:00
VAGAS_EMAIL_SCORE_MINIMO=0.5
VAGAS_EMAIL_LIMITE=5
VAGAS_EMAIL_TENTATIVAS=3
```

O dia da semana utiliza a seguinte convenção:

| Valor | Dia |
|---:|---|
| 0 | Segunda-feira |
| 1 | Terça-feira |
| 2 | Quarta-feira |
| 3 | Quinta-feira |
| 4 | Sexta-feira |
| 5 | Sábado |
| 6 | Domingo |

O horário utiliza o formato `HH:MM`, considerando o fuso configurado no projeto.

O README anterior do repositório informa ainda que os resultados de cada envio (enviado/falha, vagas, tentativas e erro) ficam disponíveis em **Envio vagas emails**, no painel administrativo.

## 12. Execução com Docker

O repositório também disponibiliza arquivos para execução utilizando Docker:

- `Dockerfile`;
- `docker-compose.yml`.

Essa alternativa permite executar a aplicação e o banco de dados em contêineres, reduzindo a necessidade de instalação manual de algumas dependências na máquina.

### 12.1. Instalar o Docker Desktop

Download: https://www.docker.com/products/docker-desktop/

Após a instalação, abra o Docker Desktop e aguarde a inicialização. Verifique no terminal:

```powershell
docker --version
docker compose version
```

### 12.2. Preparar o arquivo .env

Na raiz do projeto:

```powershell
Copy-Item .env.example .env
```

Configure as variáveis necessárias para a execução.

### 12.3. Construir e iniciar os serviços

```powershell
docker compose up --build
```

O arquivo `docker-compose.yml` define os seguintes serviços:

| Serviço | Finalidade |
|---|---|
| `db` | Banco de dados PostgreSQL |
| `web` | Aplicação Django |
| `scheduler` | Agendador de e-mails semanais |

O ambiente Docker descrito no tutorial utiliza PostgreSQL 15 e Python 3.11 na imagem da aplicação. O serviço web executa as migrations antes de iniciar o servidor, conforme a configuração do Compose.

A aplicação deverá ficar disponível em http://localhost:8000/.

### 12.4. Criar administrador no Docker

Em outro terminal, na pasta do projeto:

```powershell
docker compose exec web python manage.py createsuperuser
```

### 12.5. Consultar os logs

Para acompanhar os logs dos serviços:

```powershell
docker compose logs -f
```

Somente do serviço web:

```powershell
docker compose logs -f web
```

### 12.6. Encerrar os serviços

```powershell
docker compose down
```

Esse comando encerra os serviços sem solicitar a exclusão dos volumes persistentes.

> **Atenção:** evite executar `docker compose down -v` sem necessidade. A opção `-v` remove volumes e pode apagar dados persistidos do banco.

## 13. Testes e validação

Após concluir a instalação, verifique se o ambiente está funcionando corretamente.

### 13.1. Verificação geral do projeto

```powershell
python manage.py check
```

Resultado esperado:

```text
System check identified no issues (0 silenced).
```

### 13.2. Verificação das dependências

```powershell
python -m pip check
```

O comando verifica se existem dependências incompatíveis entre os pacotes instalados.

### 13.3. Verificação das migrations

```powershell
python manage.py showmigrations
python manage.py makemigrations --check --dry-run
```

O segundo comando verifica se existem alterações nos modelos ainda não transformadas em migrations, sem criar arquivos.

### 13.4. Executar os testes automatizados

Para executar a suíte de testes:

```powershell
python manage.py test
```

Para executar os testes de uma aplicação específica:

```powershell
python manage.py test core
```

Outros módulos podem ser verificados individualmente:

```powershell
python manage.py test administrador
python manage.py test matching
python manage.py test vagas
```

A disponibilidade e a cobertura dos testes dependem dos testes implementados em cada aplicação.

### 13.5. Checklist de validação

**Ambiente de desenvolvimento**

- [ ] Python instalado.
- [ ] Anaconda instalado.
- [ ] Ambiente Conda `canastra` criado e ativado.
- [ ] VS Code configurado com o interpretador correto.
- [ ] Git instalado.
- [ ] Repositório clonado.

**Dependências e configurações**

- [ ] Arquivo `.env` criado a partir do `.env.example`.
- [ ] Chave `SECRET_KEY` configurada.
- [ ] Dependências instaladas pelo `requirements.txt`.
- [ ] `python -m pip check` executado sem problemas.

**Banco de dados**

- [ ] PostgreSQL instalado e iniciado.
- [ ] Banco `db_canastra` criado.
- [ ] Credenciais do banco configuradas no `.env`.
- [ ] Migrations aplicadas.
- [ ] Tabelas verificadas no pgAdmin.

**Execução**

- [ ] `python manage.py check` executado sem problemas.
- [ ] Superusuário criado.
- [ ] Servidor iniciado com `python manage.py runserver`.
- [ ] Página inicial acessível no navegador.
- [ ] Login testado.
- [ ] Navegação entre os módulos principais testada.

**Integrações e testes**

- [ ] Serviço de e-mail configurado, quando necessário.
- [ ] Integração com agenda configurada, quando necessária.
- [ ] Testes automatizados executados.
- [ ] Funcionalidades que dependem de serviços externos verificadas.

## 14. Solução de problemas

### 14.1. Comando conda não reconhecido

**Erro:**

```text
conda : O termo 'conda' não é reconhecido como nome de cmdlet
```

**Causa provável:** o terminal não reconhece a instalação do Anaconda ou Miniconda.

**Solução:**

1. Abra o Anaconda Prompt.
2. Execute `conda --version`.
3. Caso funcione, utilize esse terminal para criar e ativar o ambiente.
4. No VS Code, selecione o interpretador Python correspondente ao ambiente `canastra`.

### 14.2. Ambiente virtual não ativa

**Erro:**

```text
EnvironmentNameNotFound
```

**Causa provável:** o ambiente `canastra` ainda não foi criado ou o nome está incorreto.

**Solução:**

```powershell
conda env list
conda create -n canastra python=3.11.9
conda activate canastra
```

### 14.3. Django não encontrado

**Erro:**

```text
ModuleNotFoundError: No module named 'django'
```

**Causa provável:** o ambiente correto não está ativado ou as dependências não foram instaladas.

**Solução:**

```powershell
conda activate canastra
pip install -r requirements.txt
python -m django --version
```

### 14.4. Arquivo manage.py não encontrado

**Erro:**

```text
python: can't open file 'manage.py'
```

**Causa provável:** o terminal não está posicionado na raiz do projeto.

**Solução:** acesse a pasta correta e confira os arquivos:

```powershell
cd C:\Users\SeuUsuario\Documents\Canastra-HUB
dir
```

O arquivo `manage.py` deve aparecer na listagem.

### 14.5. Erro de conexão com PostgreSQL

**Erro:**

```text
OperationalError: connection refused
```

**Causas possíveis:**

- PostgreSQL não está iniciado;
- Host ou porta incorretos;
- Banco não foi criado;
- Serviço do PostgreSQL está indisponível.

**Solução:**

1. Verifique se o serviço PostgreSQL está iniciado.
2. Abra o pgAdmin e tente conectar ao servidor.
3. Confira as variáveis do `.env`.
4. Verifique se o banco `db_canastra` existe.
5. Tente executar novamente:

```powershell
python manage.py migrate
```

### 14.6. Erro de autenticação no PostgreSQL

**Erro:**

```text
password authentication failed for user
```

**Causa provável:** a senha informada no `.env` não corresponde à senha configurada no PostgreSQL.

Confira:

```env
DB_USER=postgres
DB_PASSWORD=<SENHA_CORRETA>
```

A senha deve ser a mesma utilizada para conectar ao banco.

### 14.7. Erro de coluna ou tabela inexistente

**Exemplo:**

```text
ProgrammingError: column ... does not exist
```

**Causa provável:** o código está esperando uma estrutura de banco diferente da que existe atualmente. Isso pode ocorrer quando as migrations não foram aplicadas, a branch possui migrations diferentes, o banco está desatualizado ou o código e o banco pertencem a versões diferentes do projeto.

**Solução inicial:**

```powershell
git branch --show-current
python manage.py showmigrations
python manage.py migrate
```

Se o erro continuar, compare os modelos e as migrations da branch atual.

> Não remova tabelas ou altere colunas manualmente sem entender a origem da divergência.

### 14.8. Erro de variáveis de ambiente

**Causa provável:** o Django não encontrou o arquivo `.env` ou alguma variável obrigatória não foi configurada.

**Solução:**

1. Confirme se o `.env` está na raiz do projeto.
2. Confira se foi criado a partir do `.env.example`.
3. Verifique se os nomes das variáveis estão escritos corretamente.
4. Confira se os valores não possuem caracteres extras ou formatação incorreta.

Em caso de dúvida, consulte a equipe antes de alterar as configurações.

### 14.9. Erro ao enviar e-mails

**Causa provável:** o serviço externo não está configurado corretamente ou não está disponível.

Confira:

```env
GAS_EMAIL_URL=<URL_DO_WEB_APP>
GAS_API_SECRET=<SEGREDO_CORRETO>
```

Verifique também se o Web App está publicado e se o segredo corresponde ao configurado no Google Apps Script.

### 14.10. Porta 8000 já está em uso

**Erro:**

```text
Error: That port is already in use.
```

Execute o servidor em outra porta:

```powershell
python manage.py runserver 8001
```

Acesse http://127.0.0.1:8001/.

### 14.11. Avisos de segurança no check --deploy

O comando:

```powershell
python manage.py check --deploy
```

pode apresentar avisos relacionados a HTTPS, HSTS e cookies. A documentação de origem termina neste ponto, sem apresentar a descrição completa das causas e soluções para esses avisos.

## 15. Arquitetura e estrutura de diretórios

O Canastra-HUB está organizado em aplicações Django independentes por domínio funcional. Cada aplicação concentra parte das regras de negócio, modelos, rotas, telas e testes relacionados à sua responsabilidade. As aplicações compartilham entidades e serviços disponibilizados principalmente pelo módulo `core`.

### 15.1. Visão geral da estrutura

A estrutura abaixo apresenta as principais pastas e arquivos da raiz do repositório:

```text
Canastra-HUB/
├── administrador/
├── agendamento/
├── config/
├── core/
├── docs/
├── empresa/
├── eventos/
├── marketplace/
├── matching/
├── media/
├── perfil/
├── resources/
│   └── static/
│       ├── css/
│       ├── img/
│       ├── js/
│       └── json/
├── sistema/
├── treinamento/
├── vagas/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── manage.py
├── mailer.js
└── requirements.txt
```

### 15.2. Aplicações e módulos do sistema

| Pasta / módulo | Responsabilidade |
|---|---|
| `administrador/` | Funcionalidades administrativas do portal. Inclui gerenciamento de informações institucionais do site, empresas, Hubs, notícias, salas, usuários e mensagens de contato, além de telas e rotas administrativas. |
| `agendamento/` | Gerenciamento de reservas de espaços e salas. Contém regras de reserva, configurações, aprovação, check-in por QR Code e integração com a agenda do Google por meio do serviço `GoogleAgendaService`. |
| `core/` | Núcleo compartilhado do sistema. Concentra entidades centrais, como usuários, endereços, cidades, estados, Hubs e interesses de compra, além de autenticação, cadastro, recuperação de senha, verificação em duas etapas, envio de e-mails, auditoria, sinais e validadores. |
| `empresa/` | Cadastro e gerenciamento de empresas e seu relacionamento com Hubs. Também contém o modelo de produtos ofertados por empresas e funcionalidades relacionadas à gestão de vagas e candidatos pela empresa. |
| `eventos/` | Cadastro, consulta e gerenciamento de eventos, inscrições de usuários, controle de presença e exportação de inscritos. |
| `matching/` | Mecanismo de compatibilidade entre usuários e vagas, usuários e Hubs, e interesses de compra e produtos ofertados. Inclui cálculo e armazenamento de pontuações, recomendações e envio programado de e-mails de vagas compatíveis. |
| `marketplace/` | Aplicação mantida no projeto por histórico de migrations. Os modelos antigos de oferta e demanda foram removidos porque suas responsabilidades passaram a ser atendidas por `empresa.Produto` e `core.InteresseCompra`, utilizados pelo módulo `matching`. Atualmente, o arquivo `views.py` não contém regras de negócio implementadas. |
| `perfil/` | Exibição e atualização dos dados do perfil do usuário e da empresa. A lógica de perfil foi separada de `core/views.py`; este módulo utiliza modelos definidos em outras aplicações e não possui modelos próprios. |
| `sistema/` | Aplicação de apoio a operações administrativas e de manutenção do sistema. Contém comandos de gerenciamento, incluindo inicialização e limpeza do banco de dados. |
| `treinamento/` | Cadastro e consulta de treinamentos, gerenciamento de sessões, inscrições, lista de espera e controle de presença. |
| `vagas/` | Cadastro e divulgação de vagas, busca e visualização de oportunidades, candidaturas, acompanhamento do status das candidaturas e consulta de candidatos pelas empresas. |

### 15.3. Configuração, arquivos estáticos e infraestrutura

| Pasta / arquivo | Responsabilidade |
|---|---|
| `config/` | Configuração principal do projeto Django. Contém configurações gerais, definição das rotas principais, middleware e pontos de entrada ASGI e WSGI. |
| `resources/static/` | Arquivos estáticos utilizados pelas interfaces do sistema. A pasta está organizada em CSS, imagens, JavaScript e arquivos JSON. |
| `media/` | Diretório destinado aos arquivos enviados e armazenados pela aplicação, conforme a configuração de mídia do Django. |
| `docs/` | Documentação complementar do projeto, organizada em subpastas como `emails/` e `superpowers/`. |
| `.env.example` | Exemplo das variáveis de ambiente necessárias para configurar a aplicação, sem substituir as credenciais privadas do ambiente. |
| `.gitignore` | Define arquivos e diretórios que não devem ser acompanhados pelo Git. |
| `manage.py` | Interface de linha de comando do Django para executar tarefas administrativas, migrations, testes e servidor local. |
| `requirements.txt` | Lista as dependências Python utilizadas pelo projeto. |
| `Dockerfile` | Define a construção da imagem Docker da aplicação. |
| `docker-compose.yml` | Define os serviços utilizados na execução com Docker, incluindo aplicação web, banco de dados e agendador. |
| `mailer.js` | Arquivo JavaScript localizado na raiz do repositório, relacionado ao fluxo de envio de e-mails. |

### 15.4. Organização interna das aplicações Django

As aplicações seguem, em geral, a organização convencional do Django. Nem todos os arquivos estão presentes em todos os módulos.

| Arquivo / pasta | Função |
|---|---|
| `models.py` | Define os modelos de dados e os relacionamentos com o banco de dados. |
| `views.py` | Implementa a lógica que processa as requisições e prepara as respostas e páginas. |
| `urls.py` | Define as rotas disponibilizadas pela aplicação. |
| `admin.py` | Configura a disponibilização e o gerenciamento de modelos no painel administrativo do Django. |
| `apps.py` | Contém a configuração da aplicação Django. |
| `tests.py` e demais arquivos `tests_*.py` | Reúnem testes automatizados da aplicação. |
| `migrations/` | Armazena o histórico versionado de alterações na estrutura do banco de dados. |
| `templates/` | Armazena os templates HTML utilizados para renderizar as páginas. |
| `management/commands/` | Contém comandos personalizados que podem ser executados por meio de `python manage.py`. |

### 15.5. Fluxo de comunicação entre os módulos

De forma simplificada, a organização funcional pode ser entendida assim:

1. **`config`** centraliza as configurações e encaminha as URLs para as aplicações.
2. **`core`** disponibiliza funcionalidades e entidades compartilhadas, como usuários, autenticação, Hubs e serviços comuns.
3. As aplicações de domínio — como `empresa`, `vagas`, `eventos`, `treinamento` e `agendamento` — implementam suas funcionalidades específicas.
4. **`matching`** utiliza dados de diferentes módulos para calcular compatibilidades e gerar recomendações.
5. **`perfil`** reúne a apresentação e a atualização dos dados de perfil, utilizando modelos de outras aplicações.
6. **`administrador`** disponibiliza funcionalidades de gestão administrativa do portal.

Esse fluxo é uma visão conceitual das responsabilidades identificadas no código. As dependências específicas entre aplicações devem ser verificadas nos imports, modelos e serviços de cada funcionalidade.

## 16. Boas práticas de desenvolvimento

- **Respeitar a separação por domínio:** implementar novas funcionalidades na aplicação responsável pelo assunto, evitando concentrar regras de negócio sem necessidade em `core`.
- **Reutilizar entidades compartilhadas:** antes de criar um novo modelo, verificar se já existe uma entidade equivalente em `core` ou em outra aplicação.
- **Versionar migrations:** quando modelos forem alterados, gerar, revisar e versionar as migrations correspondentes junto com o código.
- **Manter código e banco compatíveis:** utilizar a mesma branch e o conjunto de migrations correspondente ao ambiente em execução.
- **Proteger credenciais:** nunca versionar o arquivo `.env`, senhas, tokens ou chaves privadas.
- **Testar alterações:** executar os testes da aplicação afetada e as verificações gerais do Django antes de integrar mudanças.
- **Centralizar integrações:** utilizar os serviços responsáveis pelas comunicações externas, evitando duplicar chamadas e regras de integração em diferentes módulos.
- **Documentar novas funcionalidades:** atualizar este README ou a documentação complementar quando houver mudanças relevantes na arquitetura, nos comandos ou na configuração do projeto.

---

## Referências e observações

- Repositório: https://github.com/vitorrmoraisss/Canastra-HUB
- As instruções de instalação foram organizadas a partir do guia de configuração do Canastra-HUB.
- Consulte sempre o `.env.example` e os arquivos de configuração do repositório para confirmar as variáveis e os serviços atualmente utilizados.
- Nunca versione credenciais, tokens, senhas ou o arquivo `.env`.
