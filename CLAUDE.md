# Onigiri da Ilha — site, cardápio com pedido e painel (cliente: Patrick)

Delivery de onigiris artesanais no Guarujá/SP. Instagram: @onigiridailhagja. WhatsApp de pedidos: (13) 99682-6772 (a confirmar se é o do delivery).
Slogan: "O sabor do Japão, a alma do Havaí." Delivery todos os dias, das 11h à meia-noite.

Código replicado do projeto do Restaurante Mineirão (`C:\Clientes\mineirao`), com a marca trocada. A mesma API, o mesmo painel e o mesmo cardápio; a pele (`public/assets/ds.css`) e o conteúdo são da Onigiri da Ilha.

## Comunicação com o cliente
- Grupo de WhatsApp **Gestão Oniguiri Da Ilha** (usuário + Patrick). Lido e operado pelo WhatsApp Web no Chrome.
- No grupo, quem fala é o **Mike, agente arquiteto**: executa e gerencia as tarefas, aciona os outros agentes e é o contato com o Patrick.

## Públicos
- **B2C (prioridade):** cliente final, pedido direto pelo cardápio, sem taxa de app.
- **B2B (próxima onda):** eventos (kits 25/50), empresas (coffee break, kit 100, recorrência) e revenda (academias, cafés, quiosques). Seção `#empresas` do site com formulário que abre o WhatsApp preenchido; categoria "Encomendas: eventos e empresas" no cardápio.

## Páginas (`public/`)
| Rota | O que é |
|---|---|
| `/` | site (HTML/CSS/JS puro: `assets/site.css`, `assets/site.js`) |
| `/cardapio/` | cardápio online lendo `/api/cardapio`; pedido gravado + confirmação no WhatsApp; origem `?origem=ig|gmn|qr|site|tiktok` |
| `/pedido/` | acompanhamento (`?c=OI-0001&k=<token>`) — noindex |
| `/admin/` | painel do Patrick e equipe — noindex |
| `/apresentacao/` | proposta para o Patrick (sem valores comerciais) — noindex |
| `/design-system/` | design system "Maré" — noindex |
| `/conteudo/` | estúdio de conteúdo: carrosséis, Reels, anúncios e calendário — noindex. Peças em `conteudo/pecas.html` → `python testes/render_pecas.py`; Reels: `testes/montar_reels.py` e `testes/reel_tipografia.py` |
| `/projeto/` | plano e progresso do projeto com o Patrick (fases, tarefas T01…, pedidos dele, histórico) — noindex. Dados em `projeto/tarefas.json` |
| `/conteudo/perfil/` | prévia do perfil no Instagram (grade, destaques, stories, anúncios) com download e cópia de legenda — noindex. Dados e legendas em `conteudo/posts.json`; os .zip de `conteudo/baixar/` saem de `python testes/empacotar_conteudo.py` (rodar de novo após mudar peças ou legendas) |

## Sistema (`api/`) — igual ao do Mineirão
- API Hono (`api/app.js`), roda no Cloudflare Pages (`functions/api/[[rota]].js`, D1 `onigiri`) e em Node (`api/server.js`, Postgres ou SQLite local em `api/local.db`).
- Regras do pedido em `api/pedidos.js` (código `OI-0001`), configuração em `api/config.js`, mensagens em `api/notificar.js`, esquema em `api/schema.js`, seed em `api/seed.js`.
- Setup: `POST /api/setup` com header `x-key: ADMIN_KEY` e corpo `{email, senha, nome}`.
- Dev: `npm start` (porta 8788). Testes: `npm test` e `npm run test:pg` (os dois verdes antes de subir); telas: `npm run e2e -- URL email senha pasta` (defina `PYTHONIOENCODING=utf-8` no Windows).
- Publicar: `npm run deploy:cf` (projeto Pages `onigiri-da-ilha`). Domínio oficial **https://onigiridailha.com.br** (zona na Cloudflare, CNAME @ e www → onigiri-da-ilha.pages.dev); `functions/_middleware.js` redireciona www e onigiri-da-ilha.pages.dev para ele.
- Cardápio em **modo simples** (`SO_WHATS = true` em `cardapio/index.html`, 10/12): não grava pedido; monta o resumo e abre o WhatsApp da loja. Clube oculto. Para voltar ao fluxo completo, `false`.
- Segredos só em `.env`, `.dev.vars` e `.admin-login` (fora do git) e nos secrets do Pages.

## Marca (fonte única: `public/assets/ds.css`)
- Cores: abismo `#0E3B43`, mar `#1597A8`, prato `#7FD3D0`, sol `#F5B21B`, hibisco `#E8434A`, folha `#2E8B57`, arroz `#FBF7EE`, bambu `#B9894E`, nori `#0A1F24`. Os nomes antigos (`--mata`, `--brasa`, `--pano`…) são aliases: não remover.
- Fontes: Kaushan Script (pincel), Barlow Condensed (marca/preço), Nunito Sans (texto), Zen Maru Gothic (kana).
- Logo: `midia/brutos/whatsapp/patrick-04.jpg` (enviado pelo Patrick) → `public/assets/logo/` (logo-*.png, avatar, favicon, og.jpg). O `assets/logo/brasao.js` coloca o logo em todo `[data-brasao]`.
- Fotos: `midia/brutos/whatsapp/patrick-0*.jpg` (reais) e `midia/brutos/instagram/` → `public/assets/fotos/*.webp`.

## Regras
- Todo pedido novo do Patrick vira tarefa em `public/projeto/tarefas.json` (lista `pedidos`, código T seguinte, `origem: "Pedido do Patrick em dd/mm"`). Ao concluir ou mudar status de qualquer tarefa, atualizar o JSON, o `atualizado` e o `historico`, e publicar.
- Só foto real do produto e de clientes reais. Nada de banco de imagem ou IA de comida (o post de 06/12 do Instagram está marcado como "Conteúdo de IA": não usar).
- Exceção autorizada pelo usuário (09/12): edição no Higgsfield que troca só prato e fundo das fotos reais, mantendo o onigiri (`midia/higgsfield/`, `public/assets/fotos/salmao-*`, `nori-areia`, `embalagem-sol|mar`). Nunca gerar onigiri do zero nem inventar sabor; todas as fotos atuais são do de salmão.
- Cardápio é **demonstrativo** (`loja.demonstrativo: true`) até o Patrick validar. Sabores e R$ 16,50 / R$ 13,90 vêm da arte do Instagram; combos, caixas, kits, bairros, taxas e o cupom ALOHA são proposta.
- Nada de depoimento ou nota de avaliação inventados.
- Edite arquivos com acento pelo Edit/Python, nunca com PowerShell `Set-Content`. UTF-8 com LF. Commits em português.
