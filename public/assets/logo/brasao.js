// Coloca o logo da Onigiri da Ilha em todo elemento [data-brasao] (cardápio, pedido, painel).
(function () {
  var base = (document.currentScript && document.currentScript.src.replace(/brasao\.js.*$/, '')) || '/assets/logo/';
  function por() {
    document.querySelectorAll('[data-brasao]').forEach(function (el) {
      if (el.querySelector('img')) return;
      var img = new Image();
      img.src = base + 'logo-256.png';
      img.alt = 'Onigiri da Ilha';
      img.width = 256; img.height = 256;
      img.style.cssText = 'width:100%;height:100%;object-fit:contain;display:block;border-radius:50%';
      el.appendChild(img);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', por); else por();
  new MutationObserver(por).observe(document.documentElement, { childList: true, subtree: true });
})();
