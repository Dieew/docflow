/* Camada de interface compartilhada: avisos de sucesso e progresso do motor. */
window.UI = (() => {
  let box;
  const svg = n => `<svg><use href="#i-${n}"/></svg>`;
  function toast(msg, tipo = 'ok', ms = 4200) {
    if (!box) { box = document.createElement('div'); box.className = 'toasts'; box.setAttribute('role', 'status'); box.setAttribute('aria-live', 'polite'); document.body.appendChild(box) }
    const t = document.createElement('div'); t.className = 'toast ' + tipo;
    t.innerHTML = svg(tipo === 'ok' ? 'check' : 'info') + '<span></span>'; t.querySelector('span').textContent = msg;
    box.appendChild(t); requestAnimationFrame(() => t.classList.add('on'));
    setTimeout(() => { t.classList.remove('on'); setTimeout(() => t.remove(), 260) }, ms);
  }
  function prog(p) { const b = document.getElementById('boot'); if (b && typeof p === 'number') b.style.setProperty('--p', Math.max(0, Math.min(100, p)) + '%') }
  return { toast, prog };
})();
