/* Onigiri da Ilha · interações do site (sem dependências). */
(function () {
  var topo = document.getElementById('topo');
  var flutua = document.querySelector('.flutua');
  function rolar() {
    var y = window.scrollY;
    if (topo) topo.classList.toggle('rolou', y > 10);
    if (flutua) flutua.classList.toggle('on', y > 600);
  }
  window.addEventListener('scroll', rolar, { passive: true });
  rolar();

  // revelar seções ao rolar
  var alvos = document.querySelectorAll('.tit, .lista-sabores li, .grade-momentos article, .grade-b2b article, .passos li, .foto-emb, .orcamento, .insta .in');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('vis'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    alvos.forEach(function (el, i) { el.classList.add('rv'); el.style.transitionDelay = (i % 5) * 70 + 'ms'; io.observe(el); });
  }

  // orçamento B2B: monta a mensagem e abre o WhatsApp
  var f = document.getElementById('orcamento');
  if (f) f.addEventListener('submit', function (e) {
    e.preventDefault();
    var v = function (n) { return (f.elements[n].value || '').trim(); };
    var msg = document.getElementById('orc-msg');
    if (!v('nome')) { msg.textContent = 'Coloca seu nome pra gente saber com quem fala.'; f.elements.nome.focus(); return; }
    var data = v('data') ? v('data').split('-').reverse().join('/') : 'a combinar';
    var texto = 'Aloha! Quero um orçamento de onigiris 🍙\n\n' +
      '*Nome:* ' + v('nome') + '\n' +
      (v('empresa') ? '*Empresa/evento:* ' + v('empresa') + '\n' : '') +
      '*Tipo:* ' + v('tipo') + '\n' +
      '*Quantidade:* ' + (v('qtd') || 'a definir') + '\n' +
      '*Data:* ' + data + '\n' +
      (v('local') ? '*Local:* ' + v('local') + '\n' : '') +
      (v('obs') ? '*Obs.:* ' + v('obs') + '\n' : '');
    msg.textContent = '';
    if (window.OI) OI.ev('orcamento_b2b', { tipo: v('tipo'), qtd: v('qtd') });
    var url = window.OI ? OI.zap(texto) : 'https://wa.me/5513996826772?text=' + encodeURIComponent(texto);
    window.open(url, '_blank', 'noopener');
  });
})();
