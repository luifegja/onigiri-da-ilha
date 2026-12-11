# Onigiri da Ilha: pacote de conhecimento para o projeto na VPS

> Documento de passagem (11/12/2026). Leia inteiro antes de planejar. Ele resume tudo o que foi feito no projeto
> atual (Cloudflare Pages) e define o que o projeto novo na VPS vai construir.
> Repositório de origem: **github.com/luifegja/onigiri-da-ilha** (público). Base técnica: repositório do **Restaurante Mineirão**.

---

## 1. Divisão de responsabilidades

| Fica no projeto atual (Cloudflare Pages) | Vai para o projeto novo (VPS) |
|---|---|
| Site `/` em **https://onigiridailha.com.br** | Pedidos reais gravados no banco (Postgres da VPS) |
| `/cardapio/` em **modo simples** (`SO_WHATS = true`): monta o resumo e abre o WhatsApp da loja, não grava pedido | Painel do Patrick e da equipe (pedidos ao vivo, cardápio, clientes, relatórios) |
| `/design-system/` (Maré), `/apresentacao/`, `/conteudo/` (estúdio de posts), `/conteudo/perfil/`, `/projeto/` (plano e tarefas) | WhatsApp automático pela **Evolution API** |
| Produção de conteúdo (scripts Python em `testes/`) | **Chatwoot** como caixa de entrada / CRM |
| | **Agente de IA** de atendimento no WhatsApp |
| | Automações (avisos de status, clientes sumidos, avaliação, impressão) |

**Virada do domínio (só no fim, quando a VPS estiver testada):**
- Hoje: DNS na Cloudflare, `CNAME @` e `www` → `onigiri-da-ilha.pages.dev`. O `functions/_middleware.js` redireciona `www` e `pages.dev` para `onigiridailha.com.br` (301, mesmo caminho, exceto `/api/`).
- Antes da virada: a API da VPS pode subir num subdomínio (ex.: `pedidos.onigiridailha.com.br` ou `api.`), com CORS liberado para `onigiridailha.com.br`. O cardápio daqui pode apontar para ela trocando `SO_WHATS` para `false` e a base do `fetch('../api/...')`.
- Na virada: apontar `@`/`www` para a VPS (registro A, proxy laranja da Cloudflare opcional), replicar o redirect www → raiz no Caddy/Nginx, e servir o `public/` daqui pelo mesmo container (o `Dockerfile` já copia `public/`).

---

## 2. O negócio

- **Onigiri da Ilha**, delivery de onigiris artesanais no **Guarujá/SP**. Dono: **Patrick**.
- Slogan: **"O sabor do Japão, a alma do Havaí."**
- Funcionamento: **delivery todos os dias, das 11h à meia-noite** (turno que vira a meia-noite é suportado na config).
- Instagram: **@onigiridailhagja**. WhatsApp de pedidos: **(13) 99682-6772** (`5513996826772`), **a confirmar se é o do delivery** (tarefa T13).
- Domínio: **onigiridailha.com.br**, registrado no Registro.br no nome do Patrick em 10/12/2026, vence 10/12/2027.
- Públicos:
  - **B2C (prioridade):** cliente final, pedido direto, sem taxa de app (argumento central contra iFood).
  - **B2B (próxima onda):** eventos (kits 25/50), empresas (coffee break, kit 100, recorrência) e revenda (academias, cafés, quiosques). O site tem a seção `#empresas` com formulário que abre o WhatsApp preenchido.
- Comunicação com o cliente: grupo de WhatsApp **"Gestão Oniguiri Da Ilha"** (o usuário + Patrick). Lá quem fala é o **Mike, agente arquiteto**: mensagens curtas, uma por assunto, linguagem simples, sem jargão técnico.

---

## 3. Marca: design system "Maré"

Fonte única: `public/assets/ds.css` (copiar como está para o projeto novo). Página de referência: `/design-system/`.

### Cores
| Token | Hex | Uso |
|---|---|---|
| `--abismo` | `#0E3B43` | azul-petróleo do letreiro: texto forte, fundo escuro |
| `--abismo-2` | `#082A30` | variação escura |
| `--mar` | `#1597A8` | turquesa da onda: links, selos, destaque frio |
| `--mar-claro` | `#7FD3D0` | prato turquesa das fotos |
| `--espuma` | `#E3F5F3` | fundo de etiqueta |
| `--sol` | `#F5B21B` | sol do logo: preço, promoção, marca-texto |
| `--sol-claro` | `#FFD66B` | |
| `--hibisco` | `#E8434A` | **ação principal (pedir)** |
| `--hibisco-2` | `#C72E36` | hover |
| `--folha` | `#2E8B57` | confirmação, "aberto agora" |
| `--arroz` | `#FBF7EE` | fundo claro |
| `--areia` | `#F2E8D5` | |
| `--bambu` | `#B9894E` | esteira de bambu, detalhes |
| `--nori` | `#0A1F24` | o "preto" da casa |
| `--zap` | `#25D366` | botão WhatsApp |

**Aliases obrigatórios** (o cardápio e o painel herdados do Mineirão usam esses nomes; não remover):
`--mata`=abismo, `--mata-2`=abismo-2, `--selo`=mar, `--ouro`=sol, `--ouro-claro`/`--milho`=sol-claro, `--brasa`=hibisco, `--brasa-2`=hibisco-2, `--pano`=arroz, `--pano-2`=areia, `--madeira`=bambu, `--cafe:#12343B`, `--ferro`=nori, `--xadrez`=onda.

### Tipografia (Google Fonts)
- `--f-display` **Kaushan Script**: pincel ("Cardápio", "da Ilha").
- `--f-marca` **Barlow Condensed** 600–800: nomes de sabor, eyebrow, preço.
- `--f-texto` **Nunito Sans**: leitura.
- `--f-mao` Kaushan Script: recados à mão ("aloha!").
- `--f-jp` **Zen Maru Gothic** 700: kana decorativo (おにぎり).

### Forma e componentes
- Raios `--r-s 10px`, `--r-m 18px`, `--r-l 28px`, `--r-pill 999px`; sombras `--sombra` e `--sombra-brasa`; textura `--grao`; faixa de ondas `--onda` (substitui o xadrez do Mineirão).
- Classes: `.btn` (hibisco), `.btn-sol`, `.btn-mar`, `.btn-zap`, `.btn-linha`; `.selo` (círculo girado, como o "30 g de proteína" da arte); `.card`, `.card-pano`; `.preco`; `.etiqueta` (+ `-brasa`, `-ouro`); seções `.s-claro`, `.s-escuro`, `.s-ferro`, `.s-brasa`, `.s-mar`; `.eyebrow`, `.hl` (marca-texto), `.mao`, `.jp`.

### Logo e imagens
- Logo original: `midia/brutos/whatsapp/patrick-04.jpg` (não versionado; pedir ao usuário). Derivados versionados em `public/assets/logo/`: `logo-128/256/512/1024.png`, `logo-512.webp`, `avatar.png`, `favicon.png`, `og.jpg`. O script `brasao.js` coloca o logo em todo elemento `[data-brasao]`.
- Fotos do cardápio/site em `public/assets/fotos/*.webp` (cada uma em original, `-1200` e `-600`): `salmao-quadrado`, `salmao-prato-sol`, `salmao-hibisco`, `salmao-areia`, `nori-areia`, `embalagem-sol`, `embalagem-mar`, `onigiri-embalagem`, `onigiri-nori`, `onigiri-salmao`, `retrato-*`, `arte-cardapio-instagram`.

### Regras de imagem (inegociáveis)
- **Só foto real** do produto e de clientes reais. Nada de banco de imagem, nada de comida gerada por IA.
- O post do Instagram de **06/12 está marcado como "Conteúdo de IA": não usar**.
- Exceção autorizada (09/12): edição no Higgsfield que troca **só prato e fundo** das fotos reais, mantendo o onigiri (`midia/higgsfield/`). Nunca gerar onigiri do zero nem inventar sabor.
- **Todas as fotos atuais são do onigiri de salmão.** Os outros sabores usam essas fotos até o Patrick mandar fotos reais (T31). Na IA de atendimento, não afirmar que a foto é do sabor X se não for.

### Voz
Leve, praiana, próxima: "Aloha", 🍙 🌺 🌴 🛵. Frases curtas. Sem exagero e **sem depoimento ou nota de avaliação inventados**.

---

## 4. Cardápio e dados iniciais

Origem: `api/seed.js` e `api/config.js`. **Tudo é demonstrativo** (`loja.demonstrativo: true`) até o Patrick validar (T12). Sabores e preços unitários vêm da arte "Cardápio" do Instagram; combos, caixas, kits, bairros, taxas e cupom são **proposta nossa**.

### Onigiris (confirmados pela arte do Instagram)
Preço **R$ 16,50**, promoção **R$ 13,90** (sem data de fim definida, T17; o sistema não tira a promo sozinho). Descrição da categoria: "Feitos no dia, alga crocante e 30 g de proteína em cada unidade" (a frase dos 30 g precisa de comprovação, T68).

| Sabor | Descrição | Opções |
|---|---|---|
| Salmão (destaque, "Mais pedido") | Salmão com cream cheese ou maionese | Acompanha: Cream cheese / Maionese (1) |
| Atum | Atum com cream cheese ou maionese | idem |
| Atum Spicy ("Picante") | Atum levemente apimentado | |
| Salmão Crispy ("Crocante") | Salmão com Doritos | |
| Skin | Fina camada de salmão grelhado junto à pele | |

### Proposta (validar com o Patrick)
| Item | Preço | Observação |
|---|---|---|
| Combo Duo | R$ 30 | até 2 sabores |
| Combo Treino | R$ 42 | 3 unidades, "90 g de proteína" |
| Caixa sortida | 6 un R$ 85 · 12 un R$ 160 | |
| Kit Festa 25 un | R$ 325 | encomenda 24 h antes |
| Kit Evento 50 un | R$ 600 | |
| Kit Corporativo 100 un | R$ 1.150 | "Melhor preço por unidade"; acima de 100, orçamento |

Atenção: **com a promoção de R$ 13,90, os combos saem mais caros que os avulsos.** Resolver com o Patrick antes de ativar.

- **Bairros e taxas (proposta):** Enseada 5, Pitangueiras 6, Astúrias 6, Tombo 7, Guaiúba 8, Jardim Virgínia 6, Vila Alice 7, Santa Rosa 7, Pae Cará 9, Vicente de Carvalho 10, Perequê 10 (R$). Lista real pendente (T14).
- **Cupom ALOHA:** brinde "shoyu e hashi de cortesia", só no primeiro pedido.
- **Clube da Ilha:** a cada 10 pedidos diretos, 1 onigiri por conta da casa, contado pelo telefone. Hoje oculto no modo simples.
- **Pagamentos:** Pix, Cartão, Dinheiro (chave Pix pendente, T15). Modos: entrega e retirada (retirada sem endereço, T16). Tempo: 40 min entrega, 20 min retirada. Pedido mínimo: 0.

### Mensagens de WhatsApp por status (`config.mensagens`)
- **recebido:** "Aloha, {nome}! 🌺 Recebemos seu pedido *{codigo}* no {loja}. Já já a gente confirma por aqui 🍙 Acompanhe: {link}"
- **confirmacao:** "{nome}, seu pedido *{codigo}* foi aceito e já está sendo montado! 🍙 {itens} *Total: {total}* {modo} Pagamento: {pagamento} Previsão: {tempo} min…"
- **saiu_entrega:** "{nome}, seu pedido {codigo} saiu para entrega! 🛵🌴 Chega em instantes."
- **pronto_retirada:** "{nome}, seu pedido {codigo} está pronto pra retirar! 🍙"
- **cancelado:** "{nome}, infelizmente precisamos cancelar o pedido {codigo}. Motivo: {motivo}…"
- Status do pedido: `novo` → `confirmado` (Aceito) → `preparando` → `saiu_entrega` / `pronto_retirada` → `entregue`; ou `cancelado`. (`servido` é herança de mesa: desligar.)

---

## 5. O sistema que já existe (herdado do Mineirão)

O código é uma cópia do Mineirão com a marca trocada. **Mesma API, mesmo painel, mesmo cardápio**; muda a pele (`ds.css`) e o conteúdo. Ao comparar com o repo do Mineirão, as diferenças relevantes são:

- Código de pedido **`OI-0001`** (contador próprio).
- Textos de restaurante trocados por delivery (revisão T08); "Prato do dia" ainda existe na config, deve virar "Sabor do dia" (T47).
- Número do WhatsApp vem da config do painel, não fixo no HTML.
- Cardápio com proteção contra versão antiga em cache (T09) e modo `SO_WHATS`.
- Origem do pedido pela URL: `?origem=ig|gmn|qr|site|tiktok` (guarda também a primeira origem do cliente, `oi_origem_1`).
- `public/assets/rastreio.js`: eventos de funil (ex.: `whatsapp_order`), base para GA4/Pixel.

### Stack
- **API Hono** (`api/app.js`), roda em Cloudflare Pages + D1 (`functions/api/[[rota]].js`) **e** em Node 22 (`api/server.js`) com **Postgres** (`DATABASE_URL`) ou SQLite local (`api/local.db`). Driver `postgres` (porsager); testes de Postgres com PGlite.
- Arquivos: `api/pedidos.js` (regras do pedido), `api/config.js` (config da loja, horários, situação aberto/fechado), `api/notificar.js` (mensagens), `api/schema.js` / `schema-pg.js`, `api/seed.js`, `api/auth.js` (sessões, papéis), `api/limites.js` (rate limit), `api/relatorios.js`, `api/importar.js` (migração D1 → Postgres), `api/util.js`.
- **Tabelas (19):** usuarios, sessoes, config, contador, limites, migracoes, bairros, categorias, produtos, variacoes, grupos_opcoes, opcoes, fotos, cupons, clientes, pedidos, pedido_itens, eventos, auditoria.

### Rotas
- Públicas (`/api`): `GET /saude`, `POST /setup` (header `x-key`), `GET /cardapio`, `POST /cupom/validar`, `GET /clube/:tel`, `POST /pedidos`, `GET /pedidos/:codigo` (com token), `GET /fotos/:id`, `POST /auth/login|logout`, `GET /auth/eu`.
- Painel (`/api/admin`, sessão): catálogo, pedidos (listar, criar, aceitar/mudar status, editar itens, cancelar, desfazer, reenviar mensagem, cupom impresso), esgotar produto/opção, pausa da loja, situação; só dono: usuários, integrações (+ teste), relatórios (+ CSV), fechamento, exportar, auditoria, mesas.
- **Integração (`/api/v1`, `Authorization: Bearer API_TOKEN`)**, pensada para o atendente de IA e o n8n: `GET /loja`, `GET /cardapio`, `GET /clientes/:tel`, `GET /pedidos`, `GET /pedidos/:codigo`, `POST /pedidos/:codigo/status`.

### Notificações (`api/notificar.js`)
- Com `EVOLUTION_URL` + `EVOLUTION_KEY` + `EVOLUTION_INSTANCE`: envia direto pela Evolution.
- Com `WEBHOOK_URL`: cada pedido novo e mudança de status vira POST JSON, assinado com `X-Onigiri-Assinatura: sha256=<HMAC(WEBHOOK_SECRET)>`.
- Sem nenhum dos dois: pedido fica "indisponível" para envio e o cliente recebe o botão `wa.me` com a mensagem pronta.
- No ato do pedido vai só o "recebido" (sem texto livre do cliente); a confirmação completa vai ao aceitar.

### Deploy na VPS (já pronto no repo)
- `Dockerfile` (node:22-alpine, copia `api/` e `public/`, healthcheck `/api/saude`, porta 8788).
- `docker-compose.yml`: usa o Postgres existente via `DATABASE_URL`; perfil `banco-proprio` sobe um Postgres 16 dedicado. Porta exposta só em `127.0.0.1`.
- `deploy/docker-compose.rede-externa.yml`: coloca o container na mesma rede Docker da Evolution/Postgres (`REDE_VPS=<rede> docker compose -f docker-compose.yml -f deploy/docker-compose.rede-externa.yml up -d --build`).
- `deploy/Caddyfile.exemplo`, `deploy/nginx.conf.exemplo`, `deploy/backup.sh`.
- Variáveis (`.env.example`, sem valores aqui): `PORT`, `CONFIAR_PROXY`, `DATABASE_URL`, `PG_POOL`, `PG_SENHA`, `ADMIN_KEY`, `SETUP_KEY`, `API_TOKEN`, `MESA_SECRET`, `EVOLUTION_URL`, `EVOLUTION_KEY`, `EVOLUTION_INSTANCE`, `WEBHOOK_URL`, `WEBHOOK_SECRET`, `DONO_EMAIL`, `DONO_SENHA`.
- Setup inicial: `POST /api/setup` com `x-key: ADMIN_KEY` e corpo `{email, senha, nome}` (cria tabelas, seed e o dono).
- Testes: `npm test` (SQLite) e `npm run test:pg` (PGlite) — os dois verdes antes de subir. Telas: `npm run e2e -- URL email senha pasta` (Python + Playwright; no Windows `PYTHONIOENCODING=utf-8`).

---

## 6. O que construir na VPS (escopo para o planejamento)

Ordem sugerida. Reaproveitar o que o Mineirão já tem; o Onigiri é delivery puro (sem mesa).

1. **Base no ar na VPS:** container + banco `onigiri` no Postgres existente + proxy com HTTPS num subdomínio. Rodar seed, criar o dono, testes verdes.
2. **Painel enxuto para delivery (T47):** tirar mesa e QR por mesa, "Prato do dia" → "Sabor do dia", fluxo novo → aceito → em preparo → saiu → entregue. Treinar o Patrick (T19).
3. **WhatsApp automático pela Evolution (T43):** avisos de status sem o Patrick digitar. Risco de bloqueio por ser integração não oficial: enviar só para quem fez pedido, volume baixo, ter número reserva.
4. **Chatwoot (CRM / caixa de entrada):** Evolution ligada ao Chatwoot como inbox; contato do Chatwoot casado com `clientes` (telefone). Etiquetas por origem e por tipo (B2C, evento, empresa, revenda). Histórico de pedidos do cliente visível para o atendente.
5. **Agente de IA de atendimento:** responde dúvidas (cardápio, preço, horário, bairros/taxa, alergênicos quando houver), monta o pedido e grava via `/api/v1`, consulta status, passa para humano no Chatwoot quando não souber, for reclamação ou B2B grande. Regras: nunca inventar sabor, preço, prazo ou avaliação; usar só dados da API; respeitar loja pausada/fechada; tom da marca.
6. **Pedidos reais (T18):** só depois das validações do Patrick (seção 7). Desligar `demonstrativo`, e no cardápio daqui `SO_WHATS = false` apontando para a API da VPS.
7. **Automação de relacionamento:** impressão automática do pedido (T44), clientes sumidos há 15 dias com cupom (T45), pedido de avaliação real no Google após a entrega (T46), relatório semanal no grupo (T26).
8. **B2B:** fluxo de encomenda de kits com data/horário, proposta em PDF para empresas (T50), lista de revendas (T51).
9. **Medição:** GTM, GA4, Pixel da Meta + API de Conversões (pedido concluído enviado pelo servidor), conversão do Google Ads (T22–T25).
10. **LGPD:** política de privacidade publicada (T71, T87; a Meta exige a URL), consentimento para mensagens do clube.

---

## 7. Pendências do Patrick (bloqueiam ou afetam o sistema)

| Tarefa | O que falta |
|---|---|
| T12 | Validar sabores, preços e combos (combos mais caros que avulsos na promo) |
| T13 | Confirmar se (13) 99682-6772 é o WhatsApp do delivery |
| T14 | Bairros atendidos, taxas e pedido mínimo |
| T15 | Chave Pix e formas de pagamento |
| T16 | Retirada: endereço ou desligar |
| T17 | Data de fim da promoção R$ 13,90 |
| T30 / T31 | Feedback do conteúdo v1; fotos reais de cada sabor + vídeo de 3 s |
| T37 | Verba mensal de anúncios |
| T49 | Preços, antecedência e pagamento dos kits B2B |
| T52 | Situação legal: CNPJ (MEI/ME), CNAE, alvará, licença sanitária, cozinha |
| T74 / T76 | Registro da marca no INPI (classes 43 e 30); cessão dos direitos do logo |
| T77 / T79 | Domínios de proteção e renovação automática |

Fase de legalização (T53–T72) e anúncios (T38–T42) estão em `public/projeto/tarefas.json`. Itens que viram requisito do sistema: **alergênicos e aviso de produto cru no cardápio (T69)**, regulamento do cupom e do clube visível (T72), privacidade (T71).

---

## 8. Regras do projeto (manter no projeto novo)

- Todo pedido novo do Patrick vira tarefa com código T seguinte (o plano vive em `public/projeto/tarefas.json`, que continua no projeto atual; avisar o projeto atual quando uma tarefa da VPS mudar de status).
- Nada de depoimento, nota de avaliação, foto de banco ou comida gerada por IA.
- Cardápio é demonstrativo até o Patrick validar.
- Segredos só em `.env` (fora do git) e nos secrets do servidor.
- Arquivos UTF-8 com LF; commits em português.
- Mensagens no grupo como **Mike**: curtas, uma por assunto.

---

## 9. Checklist de início no projeto novo

1. Clonar o repo do **Mineirão** (base de painel/CRM/IA já evoluída) e o **`luifegja/onigiri-da-ilha`** (marca, conteúdo, ajustes de delivery).
2. Decidir a base: partir do Mineirão (que já tem Chatwoot/IA) e trazer do Onigiri `public/assets/` (ds.css, logo, fotos, brasao.js, rastreio.js), `public/` (site e cardápio), `api/seed.js`, `api/config.js` (`PADRAO`) e as diferenças listadas na seção 5.
3. Criar banco e usuário `onigiri` no Postgres da VPS; `.env` a partir do `.env.example`.
4. Descobrir a rede Docker da Evolution/Chatwoot (`docker network ls`) e subir com o override de rede externa.
5. Proxy com HTTPS num subdomínio de teste; `POST /api/setup`; conferir `/api/saude`, `/cardapio/`, `/admin/`.
6. Criar instância da Evolution para o número da loja (após T13), ligar ao Chatwoot, configurar `EVOLUTION_*` e/ou `WEBHOOK_*`; testar em `/api/admin/integracoes/teste`.
7. `npm test` e `npm run test:pg` verdes; e2e nas telas.
8. Só então: pedidos reais (após seção 7), virada do DNS (seção 1) e desligar o Pages.
