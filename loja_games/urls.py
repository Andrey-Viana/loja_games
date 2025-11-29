from django.urls import path, include
from django.contrib import admin
from django.urls import path, include  # include é usado para puxar URLs de outras apps

# ----------------------------------------------------------
# URLs principais do projeto
# Aqui conectamos a app "loja" na raiz do site
# ----------------------------------------------------------
urlpatterns = [
    # URL do painel administrativo do Django
    path('admin/', admin.site.urls),

    # Inclui TODAS as URLs da app "loja"
    # Assim, qualquer URL definida em loja/urls.py passa a funcionar
    path('', include('loja.urls')),
]
