"""Configuração da aplicação Django 'loja'.

Este módulo registra a app dentro do projeto principal.
O Django usa essa classe para saber:
- qual é o nome interno da aplicação;
- quais configurações padrão usar (como o tipo de chave primária).
"""

from django.apps import AppConfig


class LojaConfig(AppConfig):
    """Config de inicialização da app 'loja'.

    Atributos:
        default_auto_field: define o tipo padrão de chave primária
            para os modelos (BigAutoField = inteiro grande auto‑incremental).
        name: nome interno da aplicação, usado pelo Django para
            localizar modelos, templates, migrations etc.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'loja'
