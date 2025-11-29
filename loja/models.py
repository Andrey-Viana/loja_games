from django.db import models

# -----------------------------------------------
# MODELO DE CATEGORIA
# Ex: Jogos, Consoles, Acessórios
# -----------------------------------------------
class Categoria(models.Model):
    # Nome da categoria (texto simples)
    nome = models.CharField(max_length=100)

    # Campo usado para criar URLs amigáveis, ex: "jogos", "consoles"
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"

    def __str__(self):
        return self.nome


# -----------------------------------------------
# MODELO DE PRODUTO
# Representa um item que será vendido
# -----------------------------------------------
class Produto(models.Model):
    # Tipos possíveis de produto na loja
    TIPO_CHOICES = (
        ('jogo', 'Jogo'),
        ('console', 'Console'),
    )

    # Relaciona cada produto a uma categoria
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name='produtos'
    )

    # Nome do produto (ex: PS5, GTA V)
    nome = models.CharField(max_length=200)

    # Tipo do produto (jogo ou console)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)

    # Descrição simples
    descricao = models.TextField(blank=True)

    # Preço do produto
    preco = models.DecimalField(max_digits=10, decimal_places=2)

    # Quantidade disponível em estoque
    estoque = models.PositiveIntegerField(default=0)

    # URL de uma imagem (simples, sem upload)
    imagem_url = models.URLField(blank=True)

    # Se o produto está ativo ou não no catálogo
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"

    def __str__(self):
        return self.nome


# -----------------------------------------------
# MODELO DE PEDIDO
# Registro de um pedido finalizado pela compra
# -----------------------------------------------
class Pedido(models.Model):
    STATUS_CHOICES = (
        ('aberto', 'Aberto'),
        ('finalizado', 'Finalizado'),
        ('cancelado', 'Cancelado'),
    )

    # Dados do cliente (simples)
    nome_cliente = models.CharField(max_length=200)
    email_cliente = models.EmailField()
    cep = models.CharField(max_length=9)
    endereco = models.CharField(max_length=255)

    # Data automática de criação
    criado_em = models.DateTimeField(auto_now_add=True)

    # Situação do pedido
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='aberto'
    )

    # Valores calculados
    valor_frete = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_itens = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_geral = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"

    def __str__(self):
        return f"Pedido #{self.id} - {self.nome_cliente}"


# -----------------------------------------------
# MODELO DE ITEM DO PEDIDO
# Representa cada produto dentro de um pedido
# -----------------------------------------------
class ItemPedido(models.Model):
    # Ligação com o pedido principal
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='itens'
    )

    # Produto comprado
    produto = models.ForeignKey(
        Produto,
        on_delete=models.PROTECT
    )

    # Quantidade comprada
    quantidade = models.PositiveIntegerField()

    # Preço na hora da compra
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    # Valor total = quantidade × preço_unitário
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Item do Pedido"
        verbose_name_plural = "Itens do Pedido"

    def __str__(self):
        return f"{self.quantidade} x {self.produto.nome}"
