# ----------------------------------------------------------
# ARQUIVO: loja/cart.py
# Este arquivo implementa a lógica do carrinho de compras.
#
# O carrinho será salvo na SESSÃO do usuário (request.session)
# Não usa banco de dados. É simples e suficiente para o projeto.
#
# O programa vai guardar dentro da sessão:
# {
#     "id_do_produto": { "quantidade": 2 },
#     "id_do_produto2": { "quantidade": 1 }
# }
#
# ----------------------------------------------------------

from decimal import Decimal
from .models import Produto

# Nome da chave dentro da sessão
CART_SESSION_ID = 'carrinho'


class Carrinho:
    """Classe responsável por controlar o carrinho de compras.
    
    - Armazena tudo na sessão (request.session).
    - Guarda apenas ID do produto e quantidade.
    - Busca detalhes do produto no banco quando necessário.
    """

    def __init__(self, request):
        """Construtor: recebe o request para acessar a sessão."""
        self.session = request.session

        # Tenta pegar o carrinho salvo na sessão
        carrinho = self.session.get(CART_SESSION_ID)

        # Se não existir nada na sessão, cria um carrinho vazio
        if not carrinho:
            carrinho = self.session[CART_SESSION_ID] = {}

        # Guarda para uso interno
        self.carrinho = carrinho

    def adicionar(self, produto_id, quantidade=1):
        """Adiciona um produto ao carrinho.
        
        Se o produto ainda não estiver no carrinho,
        cria a entrada com quantidade 0 e soma 1.
        """

        produto_id = str(produto_id)  # sessão só aceita string como chave

        if produto_id not in self.carrinho:
            # cria a entrada inicial
            self.carrinho[produto_id] = {'quantidade': 0}

        # soma a quantidade
        self.carrinho[produto_id]['quantidade'] += quantidade

        # salva alterações na sessão
        self._salvar()

    def atualizar_quantidade(self, produto_id, quantidade):
        """Atualiza a quantidade de um item no carrinho."""

        produto_id = str(produto_id)

        if produto_id in self.carrinho:
            if quantidade > 0:
                self.carrinho[produto_id]['quantidade'] = quantidade
            else:
                # quantidade 0 remove item
                del self.carrinho[produto_id]

            self._salvar()

    def remover(self, produto_id):
        """Remove completamente um item do carrinho."""

        produto_id = str(produto_id)

        if produto_id in self.carrinho:
            del self.carrinho[produto_id]
            self._salvar()

    def limpar(self):
        """Esvazia o carrinho (após finalizar o pedido)."""
        self.session[CART_SESSION_ID] = {}
        self.session.modified = True

    def _salvar(self):
        """Grava as alterações na sessão."""
        self.session[CART_SESSION_ID] = self.carrinho
        self.session.modified = True

    def __iter__(self):
        """Itera pelos itens do carrinho.

        Para cada item:
        - busca o objeto Produto no banco
        - calcula subtotal
        - devolve um dicionário contendo produto, quantidade, subtotal
        """

        produto_ids = self.carrinho.keys()

        # Busca todos os produtos do carrinho no banco
        produtos = Produto.objects.filter(id__in=produto_ids)

        for produto in produtos:
            # copia dados da sessão
            item = self.carrinho[str(produto.id)].copy()
            item['produto'] = produto
            item['subtotal'] = produto.preco * item['quantidade']
            yield item

    def total(self):
        """Soma total dos itens no carrinho (sem frete)."""
        return sum(
            item['produto'].preco * item['quantidade']
            for item in self.__iter__()
        )

    def vazio(self):
        """Retorna True se o carrinho estiver vazio."""
        return len(self.carrinho) == 0
