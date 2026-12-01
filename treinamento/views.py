import csv

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db import models as db_models
from django.utils.http import url_has_allowed_host_and_scheme
from core.models import Hub, UsuarioBase
from .models import Treinamento, SessaoTreinamento, InscricaoTreinamento, ListaEspera
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.http import require_http_methods


def _is_gestor(request):
    """Retorna True se o usuário logado é empresa ou admin."""
    return request.session.get('perfil') in ('empresa', 'admin')


def _redirect_next(request, default_view_name, **kwargs):
    """Redireciona para request.POST['next'] se for uma URL local segura, senão usa o destino padrão."""
    next_url = request.POST.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(default_view_name, **kwargs)


# ──────────────────────────────────────────
# LISTAGEM E BUSCA — todos os usuários
# ──────────────────────────────────────────

def listar_treinamentos(request):
    termo = request.GET.get('q', '').strip()
    treinamentos = Treinamento.objects.prefetch_related('sessoes').order_by('-id')

    if termo:
        treinamentos = treinamentos.filter(
            db_models.Q(nome__icontains=termo) |
            db_models.Q(descricao__icontains=termo) |
            db_models.Q(local__icontains=termo)
        ).distinct()

    inscritos = set()
    em_espera = set()

    if request.user.is_authenticated:
        inscritos = set(
            InscricaoTreinamento.objects.filter(
                usuario=request.user
            ).values_list('treinamento_id', flat=True)
        )
        em_espera = set(
            ListaEspera.objects.filter(
                usuario=request.user
            ).values_list('treinamento_id', flat=True)
        )

    return render(request, 'treinamento/listar.html', {
        'treinamentos': treinamentos,
        'termo': termo,
        'inscritos': inscritos,
        'em_espera': em_espera,
    })


# ──────────────────────────────────────────
# DETALHE — view pública com botão de inscrição
# ──────────────────────────────────────────

def detalhe_treinamento(request, treinamento_id):
    treinamento = get_object_or_404(Treinamento, id=treinamento_id)
    sessoes = treinamento.sessoes.order_by('data', 'horario')
    treinamento.encerrado = bool(
        treinamento.data_fim
        and treinamento.data_fim < timezone.localdate()
    )

    ja_inscrito = False
    em_espera = False
    perfil = request.session.get('perfil')
    # Apenas usuário comum tem botão de inscrição
    pode_inscrever = perfil == 'usuario'

    if request.user.is_authenticated:
        ja_inscrito = InscricaoTreinamento.objects.filter(
            treinamento=treinamento, usuario=request.user
        ).exists()
        em_espera = ListaEspera.objects.filter(
            treinamento=treinamento, usuario=request.user
        ).exists()

    return render(request, 'treinamento/detalhe.html', {
        'treinamento': treinamento,
        'sessoes': sessoes,
        'ja_inscrito': ja_inscrito,
        'em_espera': em_espera,
        'pode_inscrever': pode_inscrever,
    })


# ──────────────────────────────────────────
# CADASTRO — empresa e admin
# ──────────────────────────────────────────

@login_required
@require_http_methods(["GET", "POST"])
def criar_treinamento(request):
    if not _is_gestor(request):
        messages.error(request, 'Acesso negado.')
        return redirect('treinamento:listar_treinamentos')

    perfil = request.session.get('perfil')
    empresa = None

    if perfil == 'empresa':
        usuario_email = request.session.get('email_atual')
        usuario_base = UsuarioBase.objects.filter(
            email=usuario_email
        ).first()

        empresa = getattr(usuario_base, 'empresa', None) if usuario_base else None

        if not empresa:
            messages.error(
                request,
                'Empresa não encontrada ou não vinculada ao usuário.'
            )
            return redirect('treinamento:listar_treinamentos')

    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')

    if request.method == 'POST':
        nome          = request.POST.get('nome', '').strip()
        data_inicio   = request.POST.get('data_inicio') or None
        data_fim      = request.POST.get('data_fim') or None
        local         = request.POST.get('local', '').strip()
        publico_alvo  = request.POST.get('publico_alvo', '').strip()
        descricao     = request.POST.get('descricao', '').strip()
        vagas         = request.POST.get('vagas_disponiveis') or 0
        tipo_setc     = request.POST.get('tipo_setc', '').strip()
        hub_id        = request.POST.get('hub') or None

        datas_sessao    = request.POST.getlist('sessao_data')
        horarios_sessao = request.POST.getlist('sessao_horario')

        if not nome:
            messages.error(request, 'O nome do treinamento é obrigatório.')
            return render(request, 'treinamento/form.html', {'hubs': hubs})

        treinamento = Treinamento.objects.create(
            nome=nome,
            data_inicio=data_inicio,
            data_fim=data_fim,
            local=local,
            publico_alvo=publico_alvo,
            descricao=descricao,
            vagas_disponiveis=int(vagas),
            tipo_setc=tipo_setc,
            hub_id=hub_id,
            empresa=empresa  # Vincula a empresa se o usuário for do tipo 'empresa'
        )

        for data, horario in zip(datas_sessao, horarios_sessao):
            if data and horario:
                SessaoTreinamento.objects.create(
                    treinamento=treinamento,
                    data=data,
                    horario=horario,
                )

        messages.success(request, 'Treinamento cadastrado com sucesso!')
        return redirect('treinamento:listar_treinamentos')

    return render(request, 'treinamento/form.html', {'hubs': hubs})


# ──────────────────────────────────────────
# EDIÇÃO — empresa e admin
# ──────────────────────────────────────────

@login_required
@require_http_methods(["GET", "POST"])
def editar_treinamento(request, treinamento_id):
    if not _is_gestor(request):
        messages.error(request, 'Acesso negado.')
        return redirect('treinamento:listar_treinamentos')

    treinamento = get_object_or_404(Treinamento, id=treinamento_id)
    if request.session.get('perfil') == 'empresa':
        usuario_email = request.session.get('email_atual')
        usuario_base = UsuarioBase.objects.filter(
            email=usuario_email
        ).first()

        empresa = getattr(usuario_base, 'empresa', None) if usuario_base else None

        if not empresa or treinamento.empresa_id != empresa.pk:
            messages.error(
                request,
                'Você não tem permissão para editar este treinamento.'
            )
            return redirect('treinamento:listar_treinamentos')
    
    hubs = Hub.objects.filter(isActive=True).order_by('nome_hub')
    sessoes = treinamento.sessoes.all()

    if request.method == 'POST':
        treinamento.nome              = request.POST.get('nome', '').strip()
        treinamento.data_inicio       = request.POST.get('data_inicio') or None
        treinamento.data_fim          = request.POST.get('data_fim') or None
        treinamento.local             = request.POST.get('local', '').strip()
        treinamento.publico_alvo      = request.POST.get('publico_alvo', '').strip()
        treinamento.descricao         = request.POST.get('descricao', '').strip()
        treinamento.vagas_disponiveis = int(request.POST.get('vagas_disponiveis') or 0)
        treinamento.tipo_setc         = request.POST.get('tipo_setc', '').strip()
        treinamento.hub_id            = request.POST.get('hub') or None

        if not treinamento.nome:
            messages.error(request, 'O nome do treinamento é obrigatório.')
            return render(request, 'treinamento/form.html', {
                'hubs': hubs, 'treinamento': treinamento, 'sessoes': sessoes
            })

        treinamento.save()

        treinamento.sessoes.all().delete()
        datas_sessao    = request.POST.getlist('sessao_data')
        horarios_sessao = request.POST.getlist('sessao_horario')
        for data, horario in zip(datas_sessao, horarios_sessao):
            if data and horario:
                SessaoTreinamento.objects.create(
                    treinamento=treinamento, data=data, horario=horario
                )

        messages.success(request, 'Treinamento atualizado com sucesso!')
        return redirect('treinamento:detalhe_treinamento', treinamento_id=treinamento.id)

    return render(request, 'treinamento/form.html', {
        'hubs': hubs,
        'treinamento': treinamento,
        'sessoes': sessoes,
    })


# ──────────────────────────────────────────
# REMOÇÃO — empresa e admin
# ──────────────────────────────────────────

@login_required
@require_http_methods(["GET", "POST"])
def remover_treinamento(request, treinamento_id):
    if not _is_gestor(request):
        messages.error(request, 'Acesso negado.')
        return redirect('treinamento:listar_treinamentos')

    treinamento = get_object_or_404(Treinamento, id=treinamento_id)
    
    if request.session.get('perfil') == 'empresa':
        usuario_email = request.session.get('email_atual')
        usuario_base = UsuarioBase.objects.filter(
            email=usuario_email
        ).first()

        empresa = getattr(usuario_base, 'empresa', None) if usuario_base else None

        if not empresa or treinamento.empresa_id != empresa.pk:
            messages.error(
                request,
                'Você não tem permissão para remover este treinamento.'
            )
            return redirect('treinamento:listar_treinamentos')

    if request.method == 'POST':
        # Soft delete: preserva inscrições e presenças para histórico.
        treinamento.isActive = False
        treinamento.save(update_fields=['isActive'])
        messages.success(request, 'Treinamento removido com sucesso.')
        return redirect('treinamento:listar_treinamentos')

    return render(request, 'treinamento/confirmar_remocao.html', {
        'treinamento': treinamento
    })


# ──────────────────────────────────────────
# INSCRIÇÃO — apenas usuário comum
# ──────────────────────────────────────────

@login_required
@require_POST
def inscrever(request, treinamento_id, flag):
    # Bloquear empresa e admin — apenas perfil 'usuario' pode se inscrever
    perfil = request.session.get('perfil')
    if perfil != 'usuario':
        messages.error(request, 'Apenas usuários comuns podem se inscrever em treinamentos.')
        return redirect('treinamento:listar_treinamentos')

    treinamento = get_object_or_404(Treinamento, id=treinamento_id)
    if treinamento.data_fim and treinamento.data_fim < timezone.localdate():
        messages.error(
            request,
            'Este treinamento já foi encerrado. Não são permitidas novas inscrições.'
        )
        return redirect(
            'treinamento:detalhe_treinamento',
            treinamento_id=treinamento.id
        )

    if InscricaoTreinamento.objects.filter(
        treinamento=treinamento,
        usuario=request.user
    ).exists():
        messages.warning(request, 'Você já está inscrito neste treinamento.')
        return redirect('treinamento:detalhe_treinamento', treinamento_id=treinamento.id)

    if treinamento.vagas_disponiveis > 0:
        InscricaoTreinamento.objects.create(
            treinamento=treinamento,
            usuario=request.user,
        )
        treinamento.vagas_disponiveis -= 1
        treinamento.save()
        messages.success(request, f'Inscrição em "{treinamento.nome}" realizada com sucesso!')
    else:
        _, criado = ListaEspera.objects.get_or_create(
            treinamento=treinamento, usuario=request.user)
        if criado:
            posicao = ListaEspera.objects.filter(treinamento=treinamento).count()
            messages.info(
                request,
                f'Vagas esgotadas. Você foi adicionado à lista de espera (posição {posicao}).'
            )
        else:
            messages.warning(request, 'Você já está na lista de espera para este treinamento.')

    if flag == 0:
        return _redirect_next(request, 'treinamento:listar_treinamentos')
    else:
        return redirect('treinamento:detalhe_treinamento', treinamento_id=treinamento_id)


# ──────────────────────────────────────────
# CANCELAMENTO — apenas usuário comum
# ──────────────────────────────────────────

@login_required
@require_POST
def cancelar_inscricao(request, treinamento_id, flag):
    # Bloquear empresa e admin
    perfil = request.session.get('perfil')
    if perfil != 'usuario':
        messages.error(request, 'Apenas usuários comuns podem cancelar inscrições.')
        return redirect('treinamento:listar_treinamentos')

    treinamento = get_object_or_404(Treinamento, id=treinamento_id)

    # Tenta cancelar inscrição confirmada
    try:
        inscricao = InscricaoTreinamento.objects.get(
            treinamento=treinamento,
            usuario=request.user,
        )
        inscricao.delete()
        treinamento.vagas_disponiveis += 1
        treinamento.save()
        messages.success(request, 'Inscrição cancelada com sucesso.')

        # Promove o próximo da lista de espera automaticamente
        proximo = ListaEspera.objects.filter(
            treinamento=treinamento
        ).order_by('data_entrada').first()

        if proximo:
            InscricaoTreinamento.objects.create(
                treinamento=treinamento,
                usuario=proximo.usuario,
            )
            treinamento.vagas_disponiveis -= 1
            treinamento.save()
            proximo.delete()
            messages.info(
                request,
                f'Vaga liberada! {proximo.usuario.email} foi inscrito a partir da lista de espera.'
            )

        if flag == 0:
            return _redirect_next(request, 'treinamento:listar_treinamentos')
        else:
            return redirect('treinamento:detalhe_treinamento', treinamento_id=treinamento_id)

    except InscricaoTreinamento.DoesNotExist:
        pass

    # Tenta remover da lista de espera
    try:
        espera = ListaEspera.objects.get(
            treinamento=treinamento,
            usuario=request.user,
        )
        espera.delete()
        messages.success(request, 'Removido da lista de espera com sucesso.')
    except ListaEspera.DoesNotExist:
        messages.error(request, 'Você não está inscrito nem na lista de espera deste treinamento.')

    if flag == 0:
        return _redirect_next(request, 'treinamento:listar_treinamentos')
    else:
        return redirect('treinamento:detalhe_treinamento', treinamento_id=treinamento_id)


# ──────────────────────────────────────────
# GESTÃO DE INSCRIÇÕES — empresa e admin
# ──────────────────────────────────────────

@login_required
def gerenciar_inscricoes(request, treinamento_id):
    if not _is_gestor(request):
        messages.error(request, 'Acesso negado.')
        return redirect('treinamento:listar_treinamentos')

    treinamento = get_object_or_404(Treinamento, id=treinamento_id)
    
    if request.session.get('perfil') == 'empresa':
        usuario_email = request.session.get('email_atual')
        usuario_base = UsuarioBase.objects.filter(
            email=usuario_email
        ).first()

        empresa = getattr(usuario_base, 'empresa', None) if usuario_base else None

        if not empresa or treinamento.empresa_id != empresa.pk:
            messages.error(
                request,
                'Você não tem permissão para visualizar os inscritos deste treinamento.'
            )
            return redirect('treinamento:listar_treinamentos')
    
    inscricoes  = treinamento.inscricoes.select_related('usuario').order_by('data_inscricao')
    espera      = treinamento.lista_espera.select_related('usuario').order_by('data_entrada')
    total_presentes = inscricoes.filter(presenca='presente').count()

    return render(request, 'treinamento/inscritos.html', {
        'treinamento':     treinamento,
        'inscricoes':      inscricoes,
        'espera':          espera,
        'total_presentes': total_presentes,
    })


@login_required
@require_POST
def atualizar_presenca(request, inscricao_id):
    if not _is_gestor(request):
        messages.error(request, 'Acesso negado.')
        return redirect('treinamento:listar_treinamentos')

    inscricao = get_object_or_404(InscricaoTreinamento, id=inscricao_id)
    
    treinamento = inscricao.treinamento

    if request.session.get('perfil') == 'empresa':
        usuario_email = request.session.get('email_atual')
        usuario_base = UsuarioBase.objects.filter(
            email=usuario_email
        ).first()

        empresa = getattr(usuario_base, 'empresa', None) if usuario_base else None

        if not empresa or treinamento.empresa_id != empresa.pk:
            messages.error(
                request,
                'Você não tem permissão para alterar a presença neste treinamento.'
            )
            return redirect('treinamento:listar_treinamentos')

    nova_presenca = request.POST.get('presenca', 'pendente')
    status_validos = dict(InscricaoTreinamento.STATUS_PRESENCA)

    if nova_presenca not in status_validos:
        messages.error(request, 'Status de presença inválido.')
        return redirect(
            'treinamento:gerenciar_inscricoes',
            treinamento_id=inscricao.treinamento_id
        )

    inscricao.presenca = nova_presenca
    inscricao.save(update_fields=['presenca'])

    messages.success(request, f'Presença de {inscricao.usuario.email} atualizada.')

    return redirect(
        'treinamento:gerenciar_inscricoes',
        treinamento_id=inscricao.treinamento_id
    )

@login_required
@require_POST
def remover_inscricao(request, inscricao_id):
    if not _is_gestor(request):
        messages.error(request, 'Acesso negado.')
        return redirect('treinamento:listar_treinamentos')

    inscricao   = get_object_or_404(InscricaoTreinamento, id=inscricao_id)
    
    if request.session.get('perfil') == 'empresa':
        usuario_email = request.session.get('email_atual')
        usuario_base = UsuarioBase.objects.filter(
            email=usuario_email
        ).first()

        empresa = getattr(usuario_base, 'empresa', None) if usuario_base else None

        if not empresa or treinamento.empresa_id != empresa.pk:
            messages.error(
                request,
                'Você não tem permissão para remover inscrições deste treinamento.'
            )
            return redirect('treinamento:listar_treinamentos')
    treinamento = inscricao.treinamento
    inscricao.delete()
    treinamento.vagas_disponiveis += 1
    treinamento.save()

    proximo = ListaEspera.objects.filter(treinamento=treinamento).order_by('data_entrada').first()
    if proximo:
        InscricaoTreinamento.objects.create(
            treinamento=treinamento,
            usuario=proximo.usuario,
        )
        treinamento.vagas_disponiveis -= 1
        treinamento.save()
        proximo.delete()
        messages.info(
            request,
            f'Vaga liberada! {proximo.usuario.email} foi inscrito a partir da lista de espera.'
        )

    messages.success(request, f'Inscrição de {inscricao.usuario.email} removida.')
    return redirect('treinamento:gerenciar_inscricoes', treinamento_id=treinamento.id)


# ──────────────────────────────────────────
# EXPORTAR CSV
# ──────────────────────────────────────────

@login_required
def exportar_csv(request, treinamento_id):
    if not _is_gestor(request):
        messages.error(request, 'Acesso negado.')
        return redirect('treinamento:listar_treinamentos')

    treinamento = get_object_or_404(Treinamento, id=treinamento_id)
    
    if request.session.get('perfil') == 'empresa':
        usuario_email = request.session.get('email_atual')
        usuario_base = UsuarioBase.objects.filter(
            email=usuario_email
        ).first()

        empresa = getattr(usuario_base, 'empresa', None) if usuario_base else None

        if not empresa or treinamento.empresa_id != empresa.pk:
            messages.error(
                request,
                'Você não tem permissão para exportar as inscrições deste treinamento.'
            )
            return redirect('treinamento:listar_treinamentos')
    inscricoes  = treinamento.inscricoes.select_related('usuario').order_by('-data_inscricao')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = (
        f'attachment; filename="inscricoes_{treinamento.nome}.csv"'
    )

    writer = csv.writer(response)
    writer.writerow(['Nome', 'Email', 'Data Inscrição', 'Presença'])

    for inscricao in inscricoes:
        writer.writerow([
            inscricao.usuario.nome,
            inscricao.usuario.email,
            inscricao.data_inscricao.strftime('%d/%m/%Y %H:%M'),
            inscricao.get_presenca_display(),
        ])

    return response