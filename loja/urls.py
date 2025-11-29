from django.urls import path
from . import views  # importa as funções (views) que criamos

# ----------------------------------------------------------
# Arquivo de rotas (URLs) da app "loja"
# Cada path chama uma função (view) diferente
# ----------------------------------------------------------
urlpatterns = [
    # URL da página inicial -> chama a função home em views.py
    path('', views.home, name='home'),

    # Lista de produtos (catálogo)
    path('produtos/', views.lista_produtos, name='lista_produtos'),

    # Detalhe de um produto específico
    # Ex: /produto/1/ mostra o produto de ID 1
    path('produto/<int:produto_id>/', views.detalhe_produto, name='detalhe_produto'),

    # Página do carrinho
    path('carrinho/', views.ver_carrinho, name='ver_carrinho'),

    # Adicionar um produto ao carrinho
    path('carrinho/adicionar/<int:produto_id>/', views.adicionar_carrinho, name='adicionar_carrinho'),

    # Remover um produto do carrinho
    path('carrinho/remover/<int:produto_id>/', views.remover_item_carrinho, name='remover_item_carrinho'),

    # Tela de checkout (finalizar pedido)
    path('checkout/', views.checkout, name='checkout'),
]
