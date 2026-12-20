# KeyVault

App desktop para gerenciar um catálogo de keys de jogos, feito em **Python + Tkinter** (sem dependências externas em tempo de execução).

Visual claro e leve ("glass"), com painéis arredondados, botões circulares desenhados em Canvas e capa para cada jogo.

## Rodar

```powershell
python app.py
```

Só precisa do Python 3 (com Tkinter, que vem junto no instalador oficial do Windows).

## O que já tem

- Catálogo com busca por título/gênero e filtro por gênero
- Capa de cada jogo na lista (miniatura) e no painel de detalhes
- Painel de detalhes: capa, descrição, preço e estoque
- Cadastro, edição e exclusão de jogos, com escolha de imagem de capa
- Dados salvos localmente em `catalog.json` (fora do Git)
- Botão "Comprar key" já existe, mas o pagamento fica para uma próxima etapa

## Estrutura

```
app.py                  # o app inteiro (UI + dados)
covers/                 # capas e miniaturas dos jogos
tools/make_covers.py    # gera as capas de demonstração (Pillow)
tools/prepare_image.ps1 # prepara capa + miniatura de uma imagem nova (Windows)
catalog.example.json    # exemplo de catálogo
catalog.json            # seus dados locais (criado automaticamente, ignorado pelo Git)
```

## Próximos passos (ideias)

- Integrar pagamento (Pix / cartão via Mercado Pago ou Stripe)
- Entrega automática da key após a compra
- Histórico de vendas e relatório
- Importar keys em lote (CSV)
