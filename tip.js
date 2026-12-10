/* Dicas ao passar o mouse (ou focar com o teclado) em qualquer elemento com data-tip */
(() => {
  const box = document.createElement('div'); box.className = 'tipbox'; box.setAttribute('role', 'tooltip'); document.body.appendChild(box);
  let cur = null;
  const show = el => { const t = el.getAttribute('data-tip'); if (!t) return; cur = el; box.textContent = t; box.classList.add('on');
    const r = el.getBoundingClientRect(), b = box.getBoundingClientRect(); let x = r.left + r.width / 2 - b.width / 2, y = r.bottom + 8;
    if (y + b.height > innerHeight - 8) y = r.top - b.height - 8; x = Math.max(8, Math.min(x, innerWidth - b.width - 8)); box.style.left = x + 'px'; box.style.top = y + 'px'; el.setAttribute('aria-describedby', 'tipbox'); box.id = 'tipbox' };
  const hide = () => { box.classList.remove('on'); if (cur) cur.removeAttribute('aria-describedby'); cur = null };
  let wait = 0;
  document.addEventListener('mouseover', e => { const el = e.target.closest && e.target.closest('[data-tip]'); if (el && el !== cur) { clearTimeout(wait); wait = setTimeout(() => show(el), el.classList.contains('tp') ? 0 : 280) } });
  document.addEventListener('mouseout', e => { const el = e.target.closest && e.target.closest('[data-tip]'); if (el && !el.contains(e.relatedTarget)) { clearTimeout(wait); if (cur === el) hide() } });
  document.addEventListener('focusin', e => { const el = e.target.closest && e.target.closest('[data-tip]'); if (el) show(el) });
  document.addEventListener('focusout', hide);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') hide() });
  document.addEventListener('click', e => { const el = e.target.closest && e.target.closest('[data-tip]'); if (el && el.classList.contains('tp')) { e.preventDefault(); cur === el && box.classList.contains('on') ? hide() : show(el) } else if (!el) hide() });
  window.addEventListener('scroll', hide, { passive: true });
})();
