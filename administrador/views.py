from django.db import transaction
import re
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.template.defaultfilters import linebreaksbr
from django.utils.html import escape
from django.views.decorators.http import require_POST, require_http_methods

from core.emails import enviar_email

from core.models import *
from empresa.models import *
from vagas.models import *
from treinamento.models import *
from eventos.models import *
from agendamento.models import *

from administrador.models import ConfiguracaoSite
# Create your views here.


@login_required
def areaAdm(request):
    if request.user.is_admin != True:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    # --- BLOCO 1: Pendências e Alertas ---
    # Reservas aguardando aprovação (hub ou professor pendente, ou status pendente)
    reservas_pendentes = Reserva.objects.filter(
        Q(status__iexact='pendente') |
        Q(aprovado_hub__iexact='pendente') |
        Q(aprovado_professor__iexact='pendente')
    ).count()

    # Mensagens de contato ainda sem data de resposta
    mensagens_nao_respondidas = MensagemContato.objects.filter(
        respondido_em__isnull=True
    ).count()

    # Usuários na fila de espera de treinamentos
    total_lista_espera = ListaEspera.objects.count()

    # --- BLOCO 2: Ecossistema e Engajamento ---
    total_usuarios_comuns = UsuarioBase.objects.filter(tipo='usuario').count()
    usuarios_ifmg = Usuario.objects.filter(ifmg=True).count()

    total_empresas = Empresa.objects.count()
    empresas_ativas = Empresa.objects.filter(isActive=True).count()
    empresas_cadastradas_admin = Empresa.objects.filter(
        criado_por__is_admin=True).count()

    total_vagas = Vagas.objects.count()
    total_candidaturas = UsuarioVaga.objects.count()

    # Marketplace: produtos ativos das empresas + interesses de compra ativos
    total_marketplace = (
        Produto.objects.filter(isActive=True).count() +
        InteresseCompra.objects.filter(isActive=True).count()
    )

    # --- BLOCO 3: Treinamentos e Eventos ---
    total_treinamentos = Treinamento.objects.count()
    total_inscricoes_treinamento = InscricaoTreinamento.objects.count()

    total_eventos = Evento.objects.count()
    total_inscricoes_evento = InscricaoEvento.objects.count()

    context = {
        'reservas_pendentes': reservas_pendentes,
        'mensagens_nao_respondidas': mensagens_nao_respondidas,
        'total_lista_espera': total_lista_espera,
        'total_usuarios_comuns': total_usuarios_comuns,
        'usuarios_ifmg': usuarios_ifmg,
        'total_empresas': total_empresas,
        'empresas_ativas': empresas_ativas,
        'empresas_cadastradas_admin': empresas_cadastradas_admin,
        'total_vagas': total_vagas,
        'total_candidaturas': total_candidaturas,
        'total_marketplace': total_marketplace,
        'total_treinamentos': total_treinamentos,
        'total_inscricoes_treinamento': total_inscricoes_treinamento,
        'total_eventos': total_eventos,
        'total_inscricoes_evento': total_inscricoes_evento,
    }

    return render(request, "areaAdm.html", context)


@login_required
def gerenciarHubs(request):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    hubs_lista = Hub.objects.order_by('-isActive')
    return render(request, "gerenciarHubs.html", {'hubs_lista': hubs_lista})


@login_required
@require_http_methods(["GET", "POST"])
def cadastrarHub(request):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    if request.method == 'POST':
        nome_hub = request.POST.get('txtNomeHub')
        foto_hub = request.FILES.get("fleFotoHub")
        descricao_hub = request.POST.get("txtDescricaoHub")

        if Hub.objects.filter(nome_hub=nome_hub):
            messages.error(request, "Hub já Cadastrado no sistema")
            return redirect('administrador:gerenciarHubs')

        hubs = Hub.objects.create(
            nome_hub=nome_hub,
            foto_hub=foto_hub,
            descricao_hub=descricao_hub
        )

        hubs.save()
        messages.success(request, ("Hub cadastrado com sucesso"))
        return redirect('administrador:cadastrarHub')

    return render(request, "cadastrar_hubs.html")


@login_required
@require_POST
def alterarHub(request):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    if request.method == 'POST':
        id = request.POST.get('idhub')
        nome_hub = request.POST.get('txtNomeHub')
        foto_hub = request.FILES.get("fleFotoHub")
        descricao_hub = request.POST.get("txtDescricaoHub")

        if not str(id or '').isdigit():
            messages.error(request, "Hub inválido")
            return redirect('administrador:gerenciarHubs')
        hub = get_object_or_404(Hub, id=id)
        if Hub.objects.filter(nome_hub=nome_hub).exclude(id=hub.id).exists():
            messages.error(request, "Essa Hub já existe")
            return redirect('administrador:gerenciarHubs')

        if nome_hub:
            hub.nome_hub = nome_hub

        if foto_hub is not None:
            hub.foto_hub = foto_hub

        if descricao_hub:
            hub.descricao_hub = descricao_hub

        hub.save()
        messages.success(request, "Hub Alterado com sucesso")
        return redirect('administrador:gerenciarHubs')

    messages.error(request, "Não foi possivel acessar")
    return redirect('administrador:gerenciarHubs')


@login_required
@require_POST
def deletaHub(request, noticia_id):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    hub = get_object_or_404(Hub, id=noticia_id)

    if hub.isActive:
        hub.isActive = False
        messages.success(request, "Hub desativado com sucesso!")
    else:
        hub.isActive = True
        messages.success(request, "Hub ativado com sucesso!")

    hub.save()
    return redirect('administrador:gerenciarHubs')


@login_required
def gerenciarSalas(request):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    salas_lista = Sala.objects.prefetch_related(
        'imagens', 'hubs').order_by('-isActive', 'nome_sala')
    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')
    return render(request, "gerenciarSalas.html", {'salas_lista': salas_lista, 'hubs': hubs})


@login_required
@require_http_methods(["GET", "POST"])
def cadastrarSala(request):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    if request.method == 'POST':
        nome_sala = request.POST.get('txtNomeSala')
        descricao_recursos = request.POST.get('txtDescricaoRecursos')
        hub_ids = request.POST.getlist('selHub')
        imagens = request.FILES.getlist('fleImagensSala')

        sala = Sala.objects.create(
            nome_sala=nome_sala,
            descricao_recursos=descricao_recursos,
        )
        sala.hubs.set(hub_ids)

        for ordem, imagem in enumerate(imagens):
            SalaImagem.objects.create(sala=sala, imagem=imagem, ordem=ordem)

        messages.success(request, "Sala cadastrada com sucesso")
        return redirect('administrador:cadastrarSala')

    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')
    return render(request, "cadastrar_salas.html", {'hubs': hubs})


@login_required
@require_POST
def alterarSala(request):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    if request.method == 'POST':
        id = request.POST.get('idsala')
        nome_sala = request.POST.get('txtNomeSala')
        descricao_recursos = request.POST.get('txtDescricaoRecursos')
        hub_ids = request.POST.getlist('selHub')
        imagens = request.FILES.getlist('fleImagensSala')

        if not str(id or '').isdigit():
            messages.error(request, "Sala inválida")
            return redirect('administrador:gerenciarSalas')
        sala = get_object_or_404(Sala, id=id)
        hub_ids = [h for h in hub_ids if str(h).isdigit()]

        if nome_sala:
            sala.nome_sala = nome_sala

        if descricao_recursos:
            sala.descricao_recursos = descricao_recursos

        sala.save()
        sala.hubs.set(hub_ids)

        proxima_ordem = sala.imagens.count()
        for i, imagem in enumerate(imagens):
            SalaImagem.objects.create(
                sala=sala, imagem=imagem, ordem=proxima_ordem + i)

        messages.success(request, "Sala alterada com sucesso")
        return redirect('administrador:gerenciarSalas')

    messages.error(request, "Não foi possivel acessar")
    return redirect('administrador:gerenciarSalas')


@login_required
@require_POST
def deletaSala(request, sala_id):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    sala = get_object_or_404(Sala, id=sala_id)
    if sala.isActive:
        sala.isActive = False
        sala.save()
        messages.success(request, "Sala desativada com sucesso!")
    else:
        sala.isActive = True
        sala.save()
        messages.success(request, "Sala ativada com sucesso!")
    return redirect('administrador:gerenciarSalas')


@login_required
@require_POST
def deletaSalaImagem(request, imagem_id):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    imagem = get_object_or_404(SalaImagem, id=imagem_id)
    imagem.imagem.delete(save=False)
    imagem.delete()
    messages.success(request, "Imagem removida com sucesso!")
    return redirect('administrador:gerenciarSalas')


@login_required
def cadastrarNoticias(request):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    if request.method == 'POST':
        titulo_noticia = request.POST.get('txtTituloNoticia')
        descricao_noticia = request.POST.get('txtDescricaoNoticia')
        fonte = request.POST.get('txtFonte')
        url = request.POST.get('txtUrl')
        imagem_noticia = request.FILES.get('fleImagemNoticia')
        is_home = request.POST.get('chkIsHome') == 'on'

        # CAPTURA O HUB SELECIONADO
        hub_id = request.POST.get('selHub')

        if Noticia.objects.filter(titulo_noticia=titulo_noticia).exists():
            messages.error(request, "Notícia com este título já cadastrada")
            return redirect('administrador:cadastrarNoticias')

        # 1. Cria a Notícia primeiro
        noticia = Noticia.objects.create(
            titulo_noticia=titulo_noticia,
            descricao_noticia=descricao_noticia,
            fonte=fonte,
            url=url if url else None,
            imagem_noticia=imagem_noticia if imagem_noticia else None,
            isHome=is_home,
            isActive=True
        )

        # 2. Se um Hub foi selecionado, cria o vínculo na NoticiaHub
        hub_obj = Hub.objects.filter(id=hub_id).first() if str(hub_id or '').isdigit() else None
        if hub_obj:
            NoticiaHub.objects.create(noticia=noticia, hub=hub_obj)

        messages.success(request, "Notícia cadastrada com sucesso!")
        return redirect('administrador:gerenciarNoticias')

    # Passa os hubs para o select no HTML
    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')
    return render(request, "cadastrar_noticias.html", {'hubs': hubs})


@login_required
def alterarNoticias(request):
    # Verificação de segurança: Apenas administradores
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    if request.method == 'POST':
        id_noticia = request.POST.get('idnoticia')
        titulo_noticia = request.POST.get('txtTituloNoticia')
        descricao_noticia = request.POST.get('txtDescricaoNoticia')
        fonte = request.POST.get('txtFonte')
        url = request.POST.get('txtUrl')
        imagem_noticia = request.FILES.get('fleImagemNoticia')
        hub_id = request.POST.get('selHub')  # ID vindo do select

        if not str(id_noticia or '').isdigit() or (hub_id and not str(hub_id).isdigit()):
            messages.error(request, "Notícia ou Hub inválido")
            return redirect('administrador:gerenciarNoticias')

        try:
            noticia = Noticia.objects.get(id=id_noticia)

            # 1. Verificar se o novo título já existe em OUTRA notícia
            if Noticia.objects.filter(titulo_noticia=titulo_noticia).exclude(id=noticia.id).exists():
                messages.error(
                    request, "Já existe outra notícia com este título")
                return redirect('administrador:gerenciarNoticias')

            # 2. Atualizar campos básicos
            noticia.titulo_noticia = titulo_noticia
            noticia.descricao_noticia = descricao_noticia
            noticia.fonte = fonte
            noticia.url = url if url else None

            if imagem_noticia is not None:
                if noticia.imagem_noticia:
                    noticia.imagem_noticia.delete(save=False)
                noticia.imagem_noticia = imagem_noticia

            noticia.save()

            # 3. Gerenciar vínculo na tabela NoticiaHub
            if hub_id:
                # Se selecionou um Hub, cria ou atualiza o vínculo
                hub_obj = get_object_or_404(Hub, id=hub_id)
                NoticiaHub.objects.update_or_create(
                    noticia=noticia,
                    defaults={'hub': hub_obj}
                )
            else:
                # Se selecionou "Nenhum", remove qualquer vínculo existente
                NoticiaHub.objects.filter(noticia=noticia).delete()

            messages.success(
                request, "Notícia e vínculo atualizados com sucesso!")
            return redirect('administrador:gerenciarNoticias')

        except Noticia.DoesNotExist:
            messages.error(request, "Notícia não encontrada")
            return redirect('administrador:gerenciarNoticias')

    return redirect('administrador:gerenciarNoticias')

@login_required
@require_POST
def deletaNoticias(request, noticia_id):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    try:
        noticia = Noticia.objects.get(id=noticia_id)

        if noticia.isActive:
            noticia.isActive = False
            messages.success(request, "Notícia desativada com sucesso!")
        else:
            noticia.isActive = True
            messages.success(request, "Notícia ativada com sucesso!")

        noticia.save()

    except Noticia.DoesNotExist:
        messages.error(request, "Notícia não encontrada")

    return redirect('administrador:gerenciarNoticias')



@login_required
def gerenciarNoticias(request):
    if (request.user.is_admin != True):
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    noticias_lista = Noticia.objects.all().order_by('-id')
    for noticia in noticias_lista:
        # Busca o vínculo na tabela intermediária
        vinculo = NoticiaHub.objects.filter(
            noticia=noticia).select_related('hub').first()
        if vinculo:
            noticia.nome_hub = vinculo.hub.nome_hub
            # Útil para marcar o select como 'selected' no modal de edição
            noticia.hub_id_atual = vinculo.hub.id
        else:
            noticia.nome_hub = "Geral (Sem Hub)"
            noticia.hub_id_atual = None

    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')

    context = {
        'noticias_lista': noticias_lista,
        'hubs': hubs,
    }

    return render(request, "gerenciarNoticias.html", context)


@login_required
def listar_usuarios(request):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    tipo = request.GET.get('tipo', '')       # candidato | empresa | '' (todos)
    busca = request.GET.get('busca', '').strip()

    usuarios = UsuarioBase.objects.all().order_by('-is_active', 'nome')

    if tipo in ('candidato', 'empresa'):
        usuarios = usuarios.filter(tipo=tipo)

    if busca:
        usuarios = usuarios.filter(
            Q(nome__icontains=busca) | Q(email__icontains=busca)
        )

    context = {
        'usuarios': usuarios,
        'tipo_selecionado': tipo,
        'busca': busca,
    }
    return render(request, "listar_usuarios.html", context)


@login_required
def detalhe_usuario(request, usuario_id):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    usuario_base = get_object_or_404(UsuarioBase, id=usuario_id)

    # Tenta buscar perfil estendido (candidato)
    try:
        perfil = usuario_base.usuario
    except Exception:
        perfil = None

    context = {
        'usuario_base': usuario_base,
        'perfil': perfil,
    }
    return render(request, "detalhe_usuario.html", context)


@login_required
@require_POST
def desativar_usuario(request, usuario_id):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    usuario = get_object_or_404(UsuarioBase, id=usuario_id)

    if usuario.is_admin:
        messages.error(request, "Não é possível desativar um administrador.")
        return redirect('administrador:listar_usuarios')

    if usuario.is_active:
        usuario.is_active = False
        usuario.save()
        messages.success(
            request, f"Usuário '{usuario.nome}' desativado com sucesso!")
    else:
        usuario.is_active = True
        usuario.save()
        messages.success(
            request, f"Usuário '{usuario.nome}' reativado com sucesso!")

    return redirect('administrador:listar_usuarios')


@login_required
def listar_mensagens_contato(request):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    # respondida | pendente | '' (todas)
    status = request.GET.get('status', '')

    mensagens = MensagemContato.objects.all().order_by('-criado_em')

    if status == 'respondida':
        mensagens = mensagens.filter(respondido_em__isnull=False)
    elif status == 'pendente':
        mensagens = mensagens.filter(respondido_em__isnull=True)

    context = {
        'mensagens': mensagens,
        'status_selecionado': status,
    }
    return render(request, "listar_mensagens_contato.html", context)


@login_required
def responder_mensagem_contato(request, mensagem_id):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    mensagem = get_object_or_404(MensagemContato, id=mensagem_id)

    if request.method == 'POST':
        resposta = request.POST.get('txtResposta', '').strip()

        if not resposta:
            messages.error(request, 'A resposta é obrigatória.')
            return redirect('administrador:responder_mensagem_contato', mensagem_id=mensagem.id)

        if len(resposta) > MensagemContato.LIMITE_TEXTO:
            messages.error(request, f'A resposta pode ter no máximo {MensagemContato.LIMITE_TEXTO} caracteres.')
            return redirect('administrador:responder_mensagem_contato', mensagem_id=mensagem.id)

        # Marca como respondida de forma atômica: se outra requisição (ex.: duplo
        # clique) já respondeu, nenhuma linha é atualizada e o e-mail não é reenviado.
        atualizadas = MensagemContato.objects.filter(
            id=mensagem.id, respondido_em__isnull=True
        ).update(
            resposta=resposta,
            respondido_em=timezone.now(),
            respondido_por=request.user,
        )
        if not atualizadas:
            messages.info(request, 'Esta mensagem já foi respondida.')
            return redirect('administrador:listar_mensagens_contato')

        enviado = enviar_email(mensagem.email, 'contato_resposta', {
            'nome': mensagem.nome,
            'mensagem_original': mensagem.mensagem,
            'resposta': resposta,
        })

        if enviado:
            messages.success(
                request, 'Resposta enviada ao usuário por e-mail.')
        else:
            messages.warning(
                request, 'Resposta registrada, mas não foi possível enviar o e-mail.')

        return redirect('administrador:listar_mensagens_contato')

    context = {
        'mensagem': mensagem,
    }
    return render(request, "responder_mensagem_contato.html", context)


@login_required
def gerenciar_empresas(request):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    empresas_lista = Empresa.objects.select_related(
        'user', 'cidade', 'estado').prefetch_related('hubs').order_by('-isActive', 'nomefantasia')
    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')

    context = {
        'empresas_lista': empresas_lista,
        'hubs': hubs,
    }
    return render(request, "gerenciar_empresa.html", context)


@login_required
def cadastrar_empresa_admin(request):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    if request.method == 'POST':
        nomefantasia = request.POST.get('txtNome', '').strip()
        email = request.POST.get('txtEmail', '').strip()
        senha = request.POST.get('txtSenha', '').strip()
        cnpj = request.POST.get('txtCnpj', '').strip()
        razao_social = request.POST.get('txtRazaoSocial', '').strip()
        segmento = request.POST.get('txtSegmento', '').strip()
        tipo_empresa = request.POST.get('txtTipo', '').strip()
        telefone = request.POST.get('txtTelefone', '').strip()
        cep = request.POST.get('txtCep', '').strip()
        rua = request.POST.get('txtRua', '').strip()
        numero_raw = request.POST.get('txtNumero', '').strip()
        complemento = request.POST.get('txtComplemento', '').strip()
        cidade_id = request.POST.get('cidade', '').strip()
        estado_id = request.POST.get('estado', '').strip()
        hubs_selecionados = request.POST.getlist('hubs[]')
        foto_empresa = request.FILES.get('fileFoto')

        # Validações básicas
        if UsuarioBase.objects.filter(email=email).exists():
            messages.error(
                request, 'Já existe uma conta cadastrada com este e-mail.')
            return redirect('administrador:cadastrar_empresa_admin')

        if Empresa.objects.filter(cnpj=cnpj).exists():
            messages.error(
                request, 'Já existe uma empresa cadastrada com este CNPJ.')
            return redirect('administrador:cadastrar_empresa_admin')

        try:
            estado = Estado.objects.get(id=estado_id)
            cidade = Cidade.objects.get(id=cidade_id, estado_cidade=estado)
        except (Estado.DoesNotExist, Cidade.DoesNotExist, ValueError):
            messages.error(request, 'Estado ou Cidade inválidos.')
            return redirect('administrador:cadastrar_empresa_admin')

        # Conta e empresa na mesma transação: nunca sobra login sem perfil.
        with transaction.atomic():
            # 1. Cria o UsuarioBase do tipo 'empresa'
            user = UsuarioBase.objects.create_user(
                email=email,
                password=senha if senha else 'Mudar123!',
                nome=nomefantasia,
                tipo='empresa'
            )
            if foto_empresa:
                user.foto = foto_empresa
                user.save()

            # 2. Cria o registro na tabela Empresa vinculando ao usuário e gravando o ID do admin
            empresa = Empresa.objects.create(
                user=user,
                nomefantasia=nomefantasia,
                tipo_empresa=tipo_empresa,
                razao_social=razao_social,
                cnpj=cnpj,
                telefone=telefone,
                rua=rua,
                cep=cep,
                numero=int(numero_raw) if numero_raw.isdigit() else None,
                complemento=complemento,
                cidade=cidade,
                estado=estado,
                segmento=segmento,
                isActive=True,
                # criado_por é preenchido com o admin logado (core.auditoria)
            )

            # 3. Vincula os hubs selecionados (se houver)
            if hubs_selecionados:
                ids_numericos = [h for h in hubs_selecionados if str(h).isdigit()]
                empresa.hubs.set(ids_numericos)

        messages.success(
            request, "Empresa e usuário criados com sucesso pelo painel administrativo!")
        return redirect('administrador:gerenciar_empresas')

    estados = Estado.objects.all().order_by('nome_estado')
    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')
    return render(request, "cadastrar_empresa_admin.html", {'estados': estados, 'hubs': hubs})


@login_required
def alterar_empresa_admin(request, cnpj):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    # Limpa o CNPJ da URL para garantir que busca independentemente de máscara/pontuação
    cnpj_limpo = re.sub(r'\D', '', cnpj)
    empresa = get_object_or_404(Empresa, cnpj__icontains=cnpj_limpo)

    if request.method == 'POST':
        # Se preferir usar o hidden do formulário, limpo também:
        cnpj_atual = request.POST.get('cnpj_original')
        if cnpj_atual:
            cnpj_atual_limpo = re.sub(r'\D', '', cnpj_atual)
            empresa = get_object_or_404(
                Empresa, cnpj__icontains=cnpj_atual_limpo)

        empresa.nomefantasia = request.POST.get(
            'txtNome', empresa.nomefantasia)
        empresa.razao_social = request.POST.get(
            'txtRazaoSocial', empresa.razao_social)
        empresa.segmento = request.POST.get('txtSegmento', empresa.segmento)
        empresa.tipo_empresa = request.POST.get(
            'txtTipo', empresa.tipo_empresa)
        empresa.telefone = request.POST.get('txtTelefone', empresa.telefone)
        empresa.rua = request.POST.get('txtRua', empresa.rua)
        empresa.cep = request.POST.get('txtCep', empresa.cep)

        numero_raw = request.POST.get('txtNumero', '')
        if numero_raw.isdigit():
            empresa.numero = int(numero_raw)

        empresa.complemento = request.POST.get(
            'txtComplemento', empresa.complemento)

        hubs_selecionados = request.POST.getlist('hubs[]')
        if hubs_selecionados:
            empresa.hubs.set(hubs_selecionados)

        foto_empresa = request.FILES.get('fileFoto')
        if foto_empresa:
            empresa.user.foto = foto_empresa
            empresa.user.save()

        empresa.save()
        messages.success(request, "Empresa alterada com sucesso!")
        return redirect('administrador:gerenciar_empresas')

    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')
    return render(request, "alterar_empresa_admin.html", {'empresa': empresa, 'hubs': hubs})


@login_required
def deleta_empresa(request, cnpj):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    empresa = get_object_or_404(Empresa, cnpj=cnpj)

    # Alterna o isActive seguindo o exato mesmo padrão das Salas, Hubs e Notícias
    if empresa.isActive:
        empresa.isActive = False
        empresa.save()
        empresa.user.is_active = False
        empresa.user.save()
        messages.success(request, "Empresa desativada com sucesso!")
    else:
        empresa.isActive = True
        empresa.save()
        empresa.user.is_active = True
        empresa.user.save()
        messages.success(request, "Empresa ativada com sucesso!")

    return redirect('administrador:gerenciar_empresas')

@login_required
def informacoes_site(request):
    if not request.user.is_admin:
        messages.error(request, "Acesso negado")
        return redirect('core:home')

    configuracao, created = ConfiguracaoSite.objects.get_or_create(pk=1)

    if request.method == 'POST':
        configuracao.nome_site = request.POST.get('nome_site', '').strip()
        configuracao.descricao = request.POST.get('descricao', '').strip()
        configuracao.email_contato = request.POST.get('email_contato', '').strip()
        configuracao.telefone = request.POST.get('telefone', '').strip()
        configuracao.endereco = request.POST.get('endereco', '').strip()
        configuracao.cidade = request.POST.get('cidade', '').strip()
        configuracao.estado = request.POST.get('estado', '').strip()
        configuracao.link_mapa = request.POST.get('link_mapa', '').strip()

        configuracao.save()

        messages.success(request, "Informações institucionais atualizadas com sucesso!")
        return redirect('administrador:informacoes_site')

    return render(
        request,
        'informacoes_site.html',
        {'configuracao': configuracao}
    )
