"""Garante que toda conta (UsuarioBase) tenha o perfil do seu tipo."""
from core.models import Usuario


def garantir_perfil(usuario_base):
    """Retorna True se a conta tem (ou passou a ter) perfil.

    - usuario: cria o perfil Usuario vazio se faltar; o login marca o
      cadastro como incompleto e o candidato completa pela tela de perfil.
    - empresa: Empresa exige cidade/estado/CNPJ, então não dá para criar
      vazia; sem ela a conta não entra (retorna False).
    - admin: a própria conta é o perfil.
    """
    if usuario_base.tipo == 'usuario':
        Usuario.objects.get_or_create(user=usuario_base)
        return True
    if usuario_base.tipo == 'empresa':
        from empresa.models import Empresa
        return Empresa.objects.filter(user=usuario_base).exists()
    return True
