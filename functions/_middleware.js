// Domínio oficial: onigiridailha.com.br. O www e o endereço do Pages (onigiri-da-ilha.pages.dev)
// redirecionam para ele com o mesmo caminho, para não haver conteúdo duplicado no Google e os
// links antigos enviados ao Patrick continuarem funcionando. As prévias de deploy (<hash>.onigiri-da-ilha.pages.dev)
// e as chamadas à /api/ não são redirecionadas.
const DOMINIO = 'onigiridailha.com.br';
const ALIASES = new Set(['www.onigiridailha.com.br', 'onigiri-da-ilha.pages.dev']);

export async function onRequest({ request, next }) {
  const url = new URL(request.url);
  if (ALIASES.has(url.hostname) && !url.pathname.startsWith('/api/') && (request.method === 'GET' || request.method === 'HEAD')) {
    url.hostname = DOMINIO; url.protocol = 'https:'; url.port = '';
    return Response.redirect(url.toString(), 301);
  }
  return next();
}
