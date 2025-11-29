"""Módulo reservado para testes automatizados da app 'loja'.

Aqui você pode criar classes de teste usando o framework interno de testes
do Django (baseado em unittest). Esses testes servem para garantir que
as regras de negócio e as views continuem funcionando mesmo depois de
alterações no código.
"""

from django.test import TestCase


class ExemploDeTeste(TestCase):
    """Exemplo de estrutura de teste.

    Esta classe é apenas um modelo para futuros testes.
    Você pode apagá-la quando criar testes reais.
    """

    def test_exemplo(self):
        """Teste simples apenas para ilustrar o uso do TestCase."""
        self.assertEqual(1 + 1, 2)
