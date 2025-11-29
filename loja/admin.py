from django.contrib import admin
from .models import Categoria, Produto, Pedido, ItemPedido

# ----------------------------------------------------------
# REGISTRO DA CATEGORIA NO ADMIN
# Permite cadastrar categorias como "Jogos", "Consoles"
# ----------------------------------------------------------
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    # Preenche automaticamente o campo 'slug' baseado no nome
    prepopulated_fields = {"slug": ("nome",)}
    list_display = ("nome",)


# ----------------------------------------------------------
# REGISTRO DO PRODUTO NO ADMIN
# Permite cadastrar produtos como GTA V, PS5 etc.
# ----------------------------------------------------------
@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    # Colunas que aparecerão na listagem de produtos
    list_display = ("nome", "tipo", "preco", "estoque", "ativo")
    # Filtros laterais
    list_filter = ("tipo", "categoria", "ativo")
    # Campo de busca por nome
    search_fields = ("nome",)


# ----------------------------------------------------------
# Inline = permite visualizar os itens do pedido
# diretamente na tela do pedido, dentro do admin
# ----------------------------------------------------------
class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0  # não cria linhas extras em branco


# ----------------------------------------------------------
# REGISTRO DO PEDIDO NO ADMIN
# Aqui veremos os pedidos feitos pela loja
# ----------------------------------------------------------
@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    # Campos que aparecerão na listagem
    list_display = ("id", "nome_cliente", "status", "criado_em", "total_geral")
    list_filter = ("status", "criado_em")
    # Mostra os itens do pedido logo abaixo
    inlines = [ItemPedidoInline]
