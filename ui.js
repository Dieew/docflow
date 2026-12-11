/* Camada de interface compartilhada: avisos, progresso do motor, indicadores deslizantes,
   revelação ao rolar, efeito de luz nos cartões e índice de rascunhos para o painel do hub. */
window.UI = (() => {
  const svg = n => `<svg><use href="#i-${n}"/></svg>`;
  const reduz = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  let box;

  function toast(msg, tipo = 'ok', ms = 4200) {
    if (!box) { box = document.createElement('div'); box.className = 'toasts'; box.setAttribute('role', 'status'); box.setAttribute('aria-live', 'polite'); document.body.appendChild(box) }
    const t = document.createElement('div'); t.className = 'toast ' + tipo;
    t.innerHTML = svg(tipo === 'ok' ? 'check' : 'info') + '<span></span>'; t.querySelector('span').textContent = msg;
    box.appendChild(t); requestAnimationFrame(() => requestAnimationFrame(() => t.classList.add('on')));
    setTimeout(() => { t.classList.remove('on'); setTimeout(() => t.remove(), 320) }, ms);
  }
  function prog(p) { const b = document.getElementById('boot'); if (b && typeof p === 'number') b.style.setProperty('--p', Math.max(0, Math.min(100, p)) + '%') }

  /* indicador vertical que desliza até o item ativo (menu lateral) */
  function slide(nav) {
    if (!nav) return;
    const on = nav.querySelector(':scope > .on'); let ind = nav.querySelector(':scope > .ind');
    if (!ind) {
      ind = document.createElement('i'); ind.className = 'ind'; nav.prepend(ind);
      if (nav._iy != null) { ind.style.transition = 'none'; ind.style.transform = `translateY(${nav._iy}px)`; ind.style.height = nav._ih + 'px'; ind.getBoundingClientRect(); ind.style.transition = '' }
    }
    if (!on) { ind.style.opacity = 0; return }
    const y = on.offsetTop, h = on.offsetHeight; ind.style.opacity = 1; ind.style.height = h + 'px'; ind.style.transform = `translateY(${y}px)`; nav._iy = y; nav._ih = h;
  }
  /* controle segmentado com peça branca deslizante */
  function seg(el) {
    if (!el) return;
    let ind = el.querySelector(':scope > .ind'); const first = !ind;
    if (!ind) { ind = document.createElement('i'); ind.className = 'ind'; el.prepend(ind) }
    const on = el.querySelector(':scope > button.on'); if (!on) { ind.style.opacity = 0; return }
    ind.style.opacity = 1;
    if (first) ind.style.transition = 'none';
    ind.style.width = on.offsetWidth + 'px'; ind.style.transform = `translateX(${on.offsetLeft}px)`;
    if (first) { ind.getBoundingClientRect(); ind.style.transition = '' }
  }
  /* luz que acompanha o cursor */
  function luz() {
    document.addEventListener('pointermove', e => {
      const t = e.target.closest && e.target.closest('.spot'); if (!t) return;
      const r = t.getBoundingClientRect(); t.style.setProperty('--mx', (e.clientX - r.left) + 'px'); t.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }
  /* botões que acompanham de leve o cursor */
  function ima() {
    if (reduz()) return;
    document.addEventListener('pointermove', e => {
      document.querySelectorAll('.mag').forEach(b => {
        const r = b.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2, dx = e.clientX - cx, dy = e.clientY - cy, d = Math.hypot(dx, dy), raio = Math.max(r.width, r.height) * .9;
        if (d < raio) { b.style.transition = 'transform .15s linear'; b.style.transform = `translate(${dx * .14}px,${dy * .2}px)` }
        else if (b.style.transform) { b.style.transition = 'transform .7s var(--spring)'; b.style.transform = '' }
      });
    }, { passive: true });
  }
  function revelar(root = document) {
    const els = [...root.querySelectorAll('.rv:not(.in)')];
    if (!('IntersectionObserver' in window) || reduz()) { els.forEach(e => e.classList.add('in')); return }
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target) } }), { rootMargin: '0px 0px -8% 0px', threshold: .1 });
    els.forEach(e => io.observe(e));
  }
  function contar(el, para, dur = 900) {
    if (reduz()) { el.textContent = Math.round(para).toLocaleString('pt-BR'); return }
    const t0 = performance.now(); const f = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 4); el.textContent = Math.round(para * e).toLocaleString('pt-BR'); if (k < 1) requestAnimationFrame(f) }; requestAnimationFrame(f);
  }

  /* índice de rascunhos (alimenta o painel Em andamento do hub) */

  const pronto = () => { luz(); ima(); revelar() };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pronto); else pronto();
  return { toast, prog, slide, seg, revelar, contar, svg, reduz };
})();
