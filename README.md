# Onigiri da Ilha

Site, cardápio online com pedido, acompanhamento e painel de gestão da Onigiri da Ilha (delivery de onigiris no Guarujá/SP).

## Rodar local
```
npm install
cp .env.example .env    # preencha ADMIN_KEY e API_TOKEN
npm start               # http://localhost:8788
curl -X POST localhost:8788/api/setup -H "x-key: <ADMIN_KEY>" -H "content-type: application/json" \
  -d '{"email":"dono@exemplo.com","senha":"<senha>","nome":"Patrick"}'
```

## Testar
```
npm test          # SQLite
npm run test:pg   # Postgres embutido (PGlite)
npm run e2e -- http://localhost:8788 <email> <senha> <pasta-prints>
```

## Publicar (Cloudflare Pages)
`npm run deploy:cf`. Banco D1 `onigiri` e KV configurados em `wrangler.toml`; segredos com `npx wrangler pages secret put NOME --project-name onigiri-da-ilha`.

Detalhes de arquitetura, marca e regras: `CLAUDE.md`.
