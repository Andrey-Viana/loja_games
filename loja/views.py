# ----------------------------------------------------------
# ARQUIVO: loja/views.py
# Aqui ficam as funções (views) que respondem às URLs.
# Cada função recebe um "request" e devolve uma resposta.
# ----------------------------------------------------------

from decimal import Decimal

from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from .models import Produto, Categoria, Pedido, ItemPedido
from .cart import Carrinho


# ----------------------------------------------------------
# VIEW HOME
# Só redireciona para a página de lista de produtos.
# Quando o usuário acessa "/", ele é enviado para "/produtos/".
# ----------------------------------------------------------
def home(request):
    return redirect('lista_produtos')


# ----------------------------------------------------------
# UC01 - LISTAR PRODUTOS (CATÁLOGO)
# Mostra os produtos da loja e permite filtrar por categoria.
# ----------------------------------------------------------
def lista_produtos(request):
    # Pega da URL o parâmetro ?categoria=alguma_coisa (se existir)
    categoria_slug = request.GET.get('categoria')

    # Busca todas as categorias para montar o menu de filtros
    categorias = Categoria.objects.all()

    # Busca todos os produtos ativos
    produtos = Produto.objects.filter(ativo=True)

    # Se foi passada uma categoria na URL, filtramos os produtos
    if categoria_slug:
        produtos = produtos.filter(categoria__slug=categoria_slug)

    contexto = {
        'categorias': categorias,
        'produtos': produtos,
        'categoria_atual': categoria_slug,
    }

    # Renderiza o template "loja/lista_produtos.html"
    return render(request, 'loja/lista_produtos.html', contexto)


# ----------------------------------------------------------
# UC02 - DETALHE DO PRODUTO
# Mostra informações de um único jogo/console.
# ----------------------------------------------------------
def detalhe_produto(request, produto_id):
    # Busca o produto pelo ID, ou mostra erro 404 se não existir
    produto = get_object_or_404(Produto, id=produto_id, ativo=True)
    return render(request, 'loja/detalhe_produto.html', {'produto': produto})


# ----------------------------------------------------------
# UC03 - ADICIONAR PRODUTO AO CARRINHO
# Essa função só aceita método POST (envio de formulário).
# ----------------------------------------------------------
@require_POST
def adicionar_carrinho(request, produto_id):
    # Cria/recupera o carrinho da sessão
    carrinho = Carrinho(request)

    # Garante que o produto existe e está ativo
    produto = get_object_or_404(Produto, id=produto_id, ativo=True)

    # Adiciona 1 unidade do produto ao carrinho
    carrinho.adicionar(produto.id)

    # Depois de adicionar, leva o usuário para a página do carrinho
    return redirect('ver_carrinho')


# ----------------------------------------------------------
# UC04 / UC05 - VER E ATUALIZAR CARRINHO + CALCULAR FRETE
# ----------------------------------------------------------
def ver_carrinho(request):
    # Recupera o carrinho da sessão
    carrinho = Carrinho(request)

    # Pega o frete salvo na sessão (se já tiver sido calculado)
    frete = request.session.get('frete', {'valor': Decimal('0.00'), 'descricao': ''})

    # Se o usuário enviou o formulário (POST),
    # podemos atualizar quantidades e calcular frete
    if request.method == 'POST':
        # Atualiza quantidade de cada item
        for key, value in request.POST.items():
            # Os campos de quantidade virão como qtd_<id>
            if key.startswith('qtd_'):
                produto_id = key.split('_')[1]
                try:
                    qtd = int(value)
                except ValueError:
                    qtd = 1  # se o valor for inválido, usamos 1
                carrinho.atualizar_quantidade(produto_id, qtd)

        # Verifica se o usuário digitou um CEP para calcular frete
        cep = request.POST.get('cep')
        if cep:
            valor, descricao = calcular_frete_mock(cep)
            frete = {'valor': valor, 'descricao': descricao}
            # Guarda o frete na sessão para usar no checkout
            request.session['frete'] = {
                'valor': str(valor),
                'descricao': descricao,
                'cep': cep,
            }
            request.session.modified = True

    # Lista de itens do carrinho (cada item tem produto, quantidade e subtotal)
    itens = list(carrinho)

    # Soma o valor total dos itens (sem frete)
    total_itens = carrinho.total()

    # Soma com o frete (se houver)
    total_geral = total_itens + frete['valor']

    contexto = {
        'itens': itens,
        'total_itens': total_itens,
        'frete': frete,
        'total_geral': total_geral,
    }

    return render(request, 'loja/carrinho.html', contexto)


# ----------------------------------------------------------
# REMOVER UM ITEM DO CARRINHO
# ----------------------------------------------------------
def remover_item_carrinho(request, produto_id):
    carrinho = Carrinho(request)
    carrinho.remover(produto_id)
    return redirect('ver_carrinho')


# ----------------------------------------------------------
# UC06 - FINALIZAR PEDIDO (SIMULADO)
# Cria um Pedido com base no carrinho e limpa o carrinho.
# ----------------------------------------------------------
def checkout(request):
    carrinho = Carrinho(request)
    frete_session = request.session.get('frete')

    # Se o carrinho estiver vazio, não faz sentido ir para o checkout
    if carrinho.vazio():
        return redirect('lista_produtos')

    if request.method == 'POST':
        # Dados do cliente vindos do formulário
        nome = request.POST.get('nome')
        email = request.POST.get('email')
        cep = request.POST.get('cep')
        endereco = request.POST.get('endereco')

        # Validação simples: todos os campos obrigatórios
        if not all([nome, email, cep, endereco]):
            return render(request, 'loja/checkout.html', {
                'erro': 'Preencha todos os campos.',
                'carrinho_vazio': False,
            })

        # Se houver frete calculado, usa; senão, frete 0
        valor_frete = Decimal(frete_session['valor']) if frete_session else Decimal('0.00')
        total_itens = carrinho.total()
        total_geral = total_itens + valor_frete

        # Cria o pedido no banco
        pedido = Pedido.objects.create(
            nome_cliente=nome,
            email_cliente=email,
            cep=cep,
            endereco=endereco,
            valor_frete=valor_frete,
            total_itens=total_itens,
            total_geral=total_geral,
            status='finalizado',
        )

        # Para cada item do carrinho, criamos um ItemPedido
        for item in carrinho:
            ItemPedido.objects.create(
                pedido=pedido,
                produto=item['produto'],
                quantidade=item['quantidade'],
                preco_unitario=item['produto'].preco,
                subtotal=item['subtotal'],
            )

        # Limpa carrinho e frete da sessão
        carrinho.limpar()
        if 'frete' in request.session:
            del request.session['frete']

        # Mostra página de confirmação do pedido
        return render(request, 'loja/pedido_confirmado.html', {'pedido': pedido})

    # Se for uma requisição GET, só mostra a tela de checkout
    return render(request, 'loja/checkout.html', {'carrinho_vazio': carrinho.vazio()})


# ----------------------------------------------------------
# FUNÇÃO SIMPLES PARA SIMULAR CÁLCULO DE FRETE
# NÃO USA NENHUMA API EXTERNA, É APENAS UMA BRINCADEIRA.
# ----------------------------------------------------------
def calcular_frete_mock(cep: str):
    """
    Regra simples:
    - CEP começando com "78" (ex: MT) -> frete mais barato
    - Outros estados -> frete padrão mais caro
    """
    cep = cep.replace('-', '').strip()
    if cep.startswith('78'):
        return Decimal('15.00'), 'Frete MT (3 a 5 dias)'
    else:
        return Decimal('30.00'), 'Frete Nacional (5 a 10 dias)'
