// menú común de todas las páginas: una fila arriba, en el idioma que tenga cada página
(() => {
  const P = [['index.html', 'KPIs', 'KPIs', '看板'], ['vivo.html', 'En vivo', 'Live', '实时'], ['pedidos.html', 'Pedidos', 'Orders', '订单'], ['edad.html', 'Inventario', 'Inventory', '库存'], ['movimiento.html', 'Movimiento', 'Movement', '热力图'], ['surtido.html', 'Surtido', 'Picking', '拣货'], ['carrera.html', 'Carrera', 'Race', '竞速']];
  const yo = location.pathname.split('/').pop() || 'index.html', s = document.createElement('style'), n = document.createElement('nav');
  s.textContent = '#menu{background:#071232;overflow-x:auto;scrollbar-width:none;padding-top:env(safe-area-inset-top);position:relative;z-index:6}#menu::-webkit-scrollbar{display:none}#menu div{display:flex;max-width:1240px;margin:0 auto;padding:0 6px}#menu a{flex:none;color:#c9d5f0;text-decoration:none;font:500 15px/44px "PingFang SC","Microsoft YaHei",system-ui,sans-serif;padding:0 12px;border-bottom:3px solid transparent}#menu a:hover{color:#fff}#menu a[aria-current]{color:#fff;font-weight:700;border-color:#d3142f}#menu a:focus-visible{outline:2px solid #5b93ea;outline-offset:-3px}body.tv #menu{display:none}@media print{#menu{display:none}}';
  n.id = 'menu'; const d = document.createElement('div'); n.append(d); document.head.append(s); document.body.prepend(n);
  const pinta = () => { const b = document.body.className.match(/\bl-(es|en|zh)\b/), l = b ? b[1] : (document.documentElement.lang || 'zh').slice(0, 2), i = l === 'es' ? 1 : l === 'en' ? 2 : 3;
    n.setAttribute('aria-label', ['', 'Páginas', 'Pages', '页面'][i]); d.replaceChildren(...P.map(p => { const a = document.createElement('a'); a.href = p[0] === 'index.html' ? './' : p[0]; a.textContent = p[i]; if (p[0] === yo) a.setAttribute('aria-current', 'page'); return a; }));
    const c = d.querySelector('[aria-current]'); if (c) n.scrollLeft = c.offsetLeft - (n.clientWidth - c.offsetWidth) / 2; };
  pinta(); const o = new MutationObserver(pinta); o.observe(document.documentElement, {attributes:true, attributeFilter:['lang']}); o.observe(document.body, {attributes:true, attributeFilter:['class']});
})();
