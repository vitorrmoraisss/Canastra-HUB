# Auditoria de `on_delete` — Canastra-HUB

Documento de apoio à tarefa de auditoria dos relacionamentos (orientação da CGTI). Gerado a partir do relatório automático `auditoria_on_delete.py`, que lê os models do projeto sem alterar nada.

> **Status: PROPOSTA.** Nenhuma alteração foi feita nos models. As mudanças só serão implementadas depois da aprovação do GP/CGTI.

## 1. Resultado em números

- Relacionamentos (ForeignKey + OneToOne): **55**
- Hoje: **46 CASCADE**, 5 SET_NULL, 4 PROTECT
- Proposta: **manter 42**, **alterar 9**, **decidir com o cliente/GP 4**

## 2. Principais achados

1. **Cascata invertida em `core.Usuario` (4 relacionamentos).** `Usuario` aponta para `Endereco`, `AcademyGraduation`, `ProfessionalTarget` e `SocialMedia` com `CASCADE`. Isso significa que excluir um desses registros de apoio apaga **o usuário inteiro**, com inscrições, candidaturas e matches. O correto é `SET_NULL`. Os campos já são `null=True`, então **não muda o banco**.
2. **Excluir um Hub apaga as vagas e as candidaturas dele** (`vagas.Vagas.hub` é CASCADE). Eventos e treinamentos do mesmo hub já usam `SET_NULL`. Proposta: `SET_NULL` (campo já é nulo).
3. **Excluir uma Empresa apaga todas as vagas e candidaturas** (`vagas.Vagas.empresa` CASCADE). Proposta: `PROTECT`. Hoje o sistema desativa usuários em vez de excluir, então o `PROTECT` apenas impede o erro acidental (por exemplo, pelo Django admin).
4. **Excluir um Evento, Treinamento ou Vaga apaga inscrições, presença e candidaturas** (`InscricaoEvento.evento`, `InscricaoTreinamento.treinamento`, `UsuarioVaga.vaga`). Proposta: `PROTECT`.
5. **Registros órfãos no sentido oposto.** Como `Usuario` aponta para `Endereco`, `AcademyGraduation`, `ProfessionalTarget` e `SocialMedia`, excluir o usuário **não** exclui esses registros de apoio. Ver seção 6.

## 3. Política proposta

- **Dado do titular** (perfil, currículo, interesses, tokens): `CASCADE` a partir do usuário. Quem sai leva seus dados (LGPD).
- **Dado derivado** (matching): `CASCADE`. É recalculável.
- **Tabela de ligação**: `CASCADE`.
- **Histórico de negócio** (inscrições, presença, candidaturas, vagas): a entidade principal (evento, treinamento, vaga, empresa) fica `PROTECT`. Para "tirar do ar" usa-se desativação ou status, não exclusão.
- **Referência opcional** (hub/empresa de um evento ou treinamento): `SET_NULL`.

## 4. Classificação dos 55 relacionamentos

Legenda: **MANTER** (sem mudança), **ALTERAR** (proposta de mudança), **DECIDIR** (depende de regra de negócio).

| Relacionamento | Hoje | Proposta | Ação | Justificativa |
|---|---|---|---|---|
| `core.Usuario.endereco` → `core.Endereco` | CASCADE | SET_NULL | ALTERAR | Cascata invertida: excluir este registro de apoio apagaria o Usuario inteiro e tudo que depende dele. O campo já é null=True, então a mudança não altera o banco. |
| `core.Usuario.formacao_academica` → `core.AcademyGraduation` | CASCADE | SET_NULL | ALTERAR | Cascata invertida: excluir este registro de apoio apagaria o Usuario inteiro e tudo que depende dele. O campo já é null=True, então a mudança não altera o banco. |
| `core.Usuario.objetivo_profissional` → `core.ProfessionalTarget` | CASCADE | SET_NULL | ALTERAR | Cascata invertida: excluir este registro de apoio apagaria o Usuario inteiro e tudo que depende dele. O campo já é null=True, então a mudança não altera o banco. |
| `core.Usuario.social_media` → `core.SocialMedia` | CASCADE | SET_NULL | ALTERAR | Cascata invertida: excluir este registro de apoio apagaria o Usuario inteiro e tudo que depende dele. O campo já é null=True, então a mudança não altera o banco. |
| `eventos.InscricaoEvento.evento` → `eventos.Evento` | CASCADE | PROTECT | ALTERAR | Excluir o evento apagaria todas as inscrições (histórico de participação). Com PROTECT, evento com inscritos não pode ser excluído. |
| `treinamento.InscricaoTreinamento.treinamento` → `treinamento.Treinamento` | CASCADE | PROTECT | ALTERAR | Excluir o treinamento apagaria inscrições e registros de presença (histórico). Com PROTECT, treinamento com inscritos não pode ser excluído. |
| `vagas.UsuarioVaga.vaga` → `vagas.Vagas` | CASCADE | PROTECT | ALTERAR | Excluir a vaga apagaria todas as candidaturas (histórico dos candidatos e da empresa). Para tirar a vaga do ar, usar o status. |
| `vagas.Vagas.empresa` → `empresa.Empresa` | CASCADE | PROTECT | ALTERAR | Excluir a empresa apagaria todas as vagas e candidaturas. Com PROTECT, empresa com vagas não é excluída; desativa-se o usuário. |
| `vagas.Vagas.hub` → `core.Hub` | CASCADE | SET_NULL | ALTERAR | Excluir um hub apagaria suas vagas e candidaturas. Eventos e treinamentos já usam SET_NULL. O campo já é null=True, sem mudança no banco. |
| `agendamento.Reserva.usuario` → `core.UsuarioBase` | CASCADE | Manter CASCADE (alt.: PROTECT) | DECIDIR | Histórico de uso das salas. Se a organização precisa preservar reservas de quem saiu, usar PROTECT e desativar o usuário em vez de excluir. |
| `eventos.InscricaoEvento.usuario` → `core.UsuarioBase` | CASCADE | Manter CASCADE (alt.: SET_NULL) | DECIDIR | Inscrição é dado do titular. Se a organização precisa de estatísticas de participação de quem excluiu a conta, usar SET_NULL (exige tornar o campo nulo e tratar usuario=None nas telas e no CSV). |
| `treinamento.InscricaoTreinamento.usuario` → `core.UsuarioBase` | CASCADE | Manter CASCADE (alt.: SET_NULL) | DECIDIR | Mesma decisão de eventos.InscricaoEvento.usuario, incluindo o registro de presença. |
| `vagas.UsuarioVaga.usuario` → `core.Usuario` | CASCADE | Manter CASCADE (alt.: SET_NULL) | DECIDIR | Candidatura é dado do titular. Se a empresa precisa manter o histórico de candidatos que excluíram a conta, usar SET_NULL. |
| `core.Acessibilidade.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `core.Attachment.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `core.Cidade.estado_cidade` → `core.Estado` | CASCADE | CASCADE | MANTER | Tabela de referência; já protegida porque Endereco e Empresa usam PROTECT para cidade/estado. |
| `core.CodigoVerificacao.usuario` → `core.UsuarioBase` | CASCADE | CASCADE | MANTER | Token/registro de segurança do usuário; some junto com ele. |
| `core.CursoExtraCurricular.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `core.DispositivoConfiavel.usuario` → `core.UsuarioBase` | CASCADE | CASCADE | MANTER | Token/registro de segurança do usuário; some junto com ele. |
| `core.Endereco.cidade` → `core.Cidade` | PROTECT | PROTECT | MANTER | Já é PROTECT; correto para tabela de referência. |
| `core.Endereco.estado` → `core.Estado` | PROTECT | PROTECT | MANTER | Já é PROTECT; correto para tabela de referência. |
| `core.ExperienciaProfissional.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `core.Idioma.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `core.InteresseCompra.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `core.MensagemContato.respondido_por` → `core.UsuarioBase` | SET_NULL | SET_NULL | MANTER | Já é SET_NULL; a mensagem é preservada se o atendente sair. |
| `core.NoticiaHub.hub` → `core.Hub` | CASCADE | CASCADE | MANTER | Tabela de ligação; não tem sentido sem um dos lados. |
| `core.NoticiaHub.noticia` → `core.Noticia` | CASCADE | CASCADE | MANTER | Tabela de ligação; não tem sentido sem um dos lados. |
| `core.SalaImagem.sala` → `core.Sala` | CASCADE | CASCADE | MANTER | Imagem pertence à sala; sem a sala não tem uso. |
| `core.Usuario.user` → `core.UsuarioBase` | CASCADE | CASCADE | MANTER | O perfil é uma extensão do usuário de login; não existe sem ele. |
| `core.UsuarioHub.hub` → `core.Hub` | CASCADE | CASCADE | MANTER | Tabela de ligação; não tem sentido sem um dos lados. |
| `core.UsuarioHub.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `empresa.Empresa.cidade` → `core.Cidade` | PROTECT | PROTECT | MANTER | Já é PROTECT; correto para tabela de referência. |
| `empresa.Empresa.estado` → `core.Estado` | PROTECT | PROTECT | MANTER | Já é PROTECT; correto para tabela de referência. |
| `empresa.Empresa.user` → `core.UsuarioBase` | CASCADE | CASCADE | MANTER | A empresa é uma extensão do usuário de login. A exclusão do usuário será barrada se a empresa tiver vagas (ver vagas.Vagas.empresa). |
| `empresa.EmpresaHub.empresa` → `empresa.Empresa` | CASCADE | CASCADE | MANTER | Tabela de ligação; não tem sentido sem um dos lados. |
| `empresa.EmpresaHub.hub` → `core.Hub` | CASCADE | CASCADE | MANTER | Tabela de ligação; não tem sentido sem um dos lados. Observação: o campo é null=True numa tabela de ligação, o que não faz sentido; revisar à parte. |
| `empresa.Produto.empresa` → `empresa.Empresa` | CASCADE | CASCADE | MANTER | Catálogo da própria empresa; a empresa em si fica protegida quando tem vagas. |
| `eventos.Evento.empresa` → `empresa.Empresa` | SET_NULL | SET_NULL | MANTER | Já é SET_NULL; o evento permanece se a empresa sair. |
| `eventos.Evento.hub` → `core.Hub` | SET_NULL | SET_NULL | MANTER | Já é SET_NULL; o evento permanece se o hub sair. |
| `marketplace.DemandaProduto.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `marketplace.OfertaProduto.empresa` → `empresa.Empresa` | CASCADE | CASCADE | MANTER | Oferta pertence à empresa; a empresa fica protegida quando tem vagas. |
| `matching.EnvioVagasEmail.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `matching.HubMatchScore.hub` → `core.Hub` | CASCADE | CASCADE | MANTER | Dado derivado do matching; é recalculável, não é histórico de negócio. |
| `matching.HubMatchScore.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado derivado do matching; é recalculável, não é histórico de negócio. |
| `matching.MatchScore.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado derivado do matching; é recalculável, não é histórico de negócio. |
| `matching.MatchScore.vaga` → `vagas.Vagas` | CASCADE | CASCADE | MANTER | Dado derivado do matching; é recalculável, não é histórico de negócio. |
| `matching.PreferenciaEmailVagas.usuario` → `core.Usuario` | CASCADE | CASCADE | MANTER | Dado pessoal do titular; deve sumir junto com o usuário (LGPD). |
| `matching.ProdutoMatch.interesse` → `core.InteresseCompra` | CASCADE | CASCADE | MANTER | Dado derivado do matching; é recalculável, não é histórico de negócio. |
| `matching.ProdutoMatch.produto` → `empresa.Produto` | CASCADE | CASCADE | MANTER | Dado derivado do matching; é recalculável, não é histórico de negócio. |
| `treinamento.ListaEspera.treinamento` → `treinamento.Treinamento` | CASCADE | CASCADE | MANTER | Fila transitória; sem histórico de negócio. |
| `treinamento.ListaEspera.usuario` → `core.UsuarioBase` | CASCADE | CASCADE | MANTER | Fila transitória; sem histórico de negócio. |
| `treinamento.SessaoTreinamento.treinamento` → `treinamento.Treinamento` | CASCADE | CASCADE | MANTER | A sessão faz parte do treinamento. |
| `treinamento.Treinamento.empresa` → `empresa.Empresa` | SET_NULL | SET_NULL | MANTER | Já é SET_NULL; o treinamento permanece se a empresa sair. |
| `treinamento.Treinamento.hub` → `core.Hub` | SET_NULL | SET_NULL | MANTER | Já é SET_NULL; o treinamento permanece se o hub sair. |
| `vagas.CursoVaga.vaga` → `vagas.Vagas` | CASCADE | CASCADE | MANTER | Requisito que faz parte da vaga. |

## 5. Decisões necessárias (GP / cliente)

1. Quando uma pessoa exclui a conta, o histórico dela (inscrições, presença, candidaturas, reservas) **some junto** (CASCADE) ou **fica anonimizado** (SET_NULL)? Afeta `InscricaoEvento.usuario`, `InscricaoTreinamento.usuario`, `UsuarioVaga.usuario` e `Reserva.usuario`. A recomendação é manter CASCADE enquanto o sistema só desativa usuários.
2. Hoje existe botão de **remover** treinamento e evento. Com PROTECT, a remoção de um item com inscritos passa a ser recusada com mensagem. Essa é a regra desejada?
3. Remoção de vagas com candidatos: o status (encerrada) basta, ou a empresa precisa excluir de fato?

## 6. Registros órfãos e inconsistências

Para checar no banco (somente leitura), no `python manage.py shell`:

```python
from core.models import Endereco, AcademyGraduation, ProfessionalTarget, SocialMedia
for M in (Endereco, AcademyGraduation, ProfessionalTarget, SocialMedia):
    print(M.__name__, M.objects.filter(usuario__isnull=True).count())
```

Cada linha com número maior que zero é um registro de apoio sem usuário (órfão). Não bloqueia a mudança de regra, mas deve ser limpo à parte.

Pontos a verificar também:
- `empresa.EmpresaHub.hub` é `null=True` numa tabela de ligação, o que permite linhas sem hub.
- `core.Cidade` → `core.Estado` é CASCADE, mas protegido na prática pelos PROTECT de `Endereco` e `Empresa`.
- Existem duas versões do app de agendamento (`agendamento` e a branch `agendamentov2`). Qualquer mudança em `Reserva` deve ser alinhada com quem mantém esse app.

## 7. Impacto técnico das mudanças

- **Banco:** o Django não grava a regra `on_delete` no banco, ela vive no Python. Mudar só o `on_delete` gera uma migration `AlterField` **sem nenhum SQL**. Só haveria `ALTER COLUMN` se um campo passasse de obrigatório para nulo (caso de `SET_NULL` nas alternativas da seção 5).
- **Código:** com `PROTECT`, `delete()` passa a lançar `ProtectedError`. As views de remoção (`remover_treinamento`, `remover_evento` e a remoção de vagas) precisam capturar o erro e mostrar mensagem, senão a tela quebra com erro 500.
- **Produção:** como não há SQL, o risco de dados é baixo, mas o backup antes da migration continua obrigatório.

## 8. Plano após aprovação

1. Backup recuperável do banco (`pg_dump`) e teste de restauração.
2. Alterar os models aprovados e gerar as migrations; revisar que não têm SQL inesperado (`python manage.py sqlmigrate app 000X`).
3. Tratar `ProtectedError` nas views de remoção.
4. Testes: exclusão de evento/treinamento/vaga com inscritos é recusada e preserva os registros; exclusão de Hub mantém vagas, eventos e treinamentos; exclusão de `Endereco`, `SocialMedia`, etc. não apaga o usuário; exclusão de usuário continua apagando seus dados pessoais.
5. Rodar a suíte de regressão dos apps afetados.
6. Aplicar em produção com a janela e o backup combinados com a CGTI.