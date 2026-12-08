"""Funções usadas por migrations de dados (recebem o `apps` histórico).

Mantidas fora das migrations para poder reutilizar entre apps. Não importam
models diretamente: tudo vem de `apps.get_model`.
"""
from django.db.models import Count, Min


def _grupos_duplicados(modelo, campos):
    return (
        modelo.objects.values(*campos)
        .annotate(qtd=Count('pk'), manter=Min('pk'))
        .filter(qtd__gt=1)
    )


def apagar_duplicatas(modelo, campos):
    """Mantém o registro de menor pk de cada grupo e apaga o resto."""
    total = 0
    for grupo in _grupos_duplicados(modelo, campos):
        filtro = {campo: grupo[campo] for campo in campos}
        apagados, _ = modelo.objects.filter(**filtro).exclude(pk=grupo['manter']).delete()
        total += apagados
    return total


def mesclar_duplicatas(apps, modelo, campos):
    """Mescla registros repetidos no de menor pk.

    Todas as FKs e M2Ms que apontam para os repetidos passam a apontar para o
    registro mantido; linhas de M2M que ficariam repetidas são apagadas.
    """
    relacoes = [
        rel for rel in modelo._meta.get_fields()
        if (rel.one_to_many or rel.one_to_one) and rel.auto_created and not rel.concrete
    ]
    m2ms = [
        rel for rel in modelo._meta.get_fields()
        if rel.many_to_many and rel.auto_created and not rel.concrete
    ]
    total = 0
    for grupo in _grupos_duplicados(modelo, campos):
        filtro = {campo: grupo[campo] for campo in campos}
        manter = grupo['manter']
        repetidos = list(
            modelo.objects.filter(**filtro).exclude(pk=manter).values_list('pk', flat=True)
        )
        for rel in relacoes:
            rel.related_model._base_manager.filter(
                **{f'{rel.field.attname}__in': repetidos}
            ).update(**{rel.field.attname: manter})
        for rel in m2ms:
            through = rel.through
            coluna_alvo = next(
                f for f in through._meta.fields
                if f.is_relation and f.related_model == modelo
            ).attname
            coluna_dono = next(
                f for f in through._meta.fields
                if f.is_relation and f.related_model != modelo
            ).attname
            ja_ligados = set(
                through.objects.filter(**{coluna_alvo: manter}).values_list(coluna_dono, flat=True)
            )
            for linha in through.objects.filter(**{f'{coluna_alvo}__in': repetidos}):
                dono = getattr(linha, coluna_dono)
                if dono in ja_ligados:
                    linha.delete()
                else:
                    setattr(linha, coluna_alvo, manter)
                    linha.save()
                    ja_ligados.add(dono)
        apagados, _ = modelo.objects.filter(pk__in=repetidos).delete()
        total += apagados
    return total
