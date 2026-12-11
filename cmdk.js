/* Paleta de comandos (Ctrl K ou barra). Navega para ferramentas, pastas e modelos da biblioteca. */
(() => {
  const ico = n => `<svg><use href="#i-${n}"/></svg>`;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const fold = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const FERR = [
    ['Contestação', 'Lei do Bem', 'contestacao.html', 'doc'],
    ['Relatório anual MOVER', 'MOVER', 'mover.html', 'xls'],
    ['Cronograma técnico', 'Finep e BNDES', 'cronograma.html', 'gantt'],
    ['Prestação de contas', 'Finep e BNDES', 'prestacao.html', 'table'],
  ];
  const ACOES = [
    ['Nova prestação de contas', 'Finep ou BNDES', 'prestacao.html?novo=1', 'plus'],
    ['Novo relatório MOVER', 'MOVER', 'mover.html?novo=1', 'plus'],
    ['Abrir biblioteca de modelos', 'FI Doc Flow', 'docflow.html#biblioteca', 'folder'],
    ['Ir para o FI Doc Flow', '', 'docflow.html', 'books'],
    ['Ir para o início', '', 'index.html', 'back'],
  ];
  let el, inp, res, itens = [], sel = 0, aberto = false, dados = null;

  function carregar(cb) {
    if (dados) return cb(dados);
    const pronto = () => { dados = { P: typeof PASTAS !== 'undefined' ? PASTAS : [], M: typeof MODELOS !== 'undefined' ? MODELOS : [] }; cb(dados) };
    if (typeof MODELOS !== 'undefined') return pronto();
    const s = document.createElement('script'); s.src = 'modelos.js'; s.onload = pronto; s.onerror = () => { dados = { P: [], M: [] }; cb(dados) }; document.head.appendChild(s);
  }
  function pontos(q, txt) {
    const t = fold(txt); if (!q) return 1; const i = t.indexOf(q); if (i < 0) return 0;
    return i === 0 ? 3 : /[\s\-(]/.test(t[i - 1]) ? 2 : 1;
  }
  function marca(txt, q) {
    if (!q) return esc(txt);
    const t = fold(txt), i = t.indexOf(q); if (i < 0) return esc(txt);
    return esc(txt.slice(0, i)) + '<b>' + esc(txt.slice(i, i + q.length)) + '</b>' + esc(txt.slice(i + q.length));
  }
  function montar(q) {
    q = fold(q.trim()); const g = [];
    const f = (arr, rot, lim) => { const r = arr.map(a => ({ a, p: pontos(q, a.t + ' ' + (a.s || '')) })).filter(x => x.p).sort((x, y) => y.p - x.p).slice(0, lim).map(x => x.a); if (r.length) g.push([rot, r]) };
    f(FERR.map(([t, s, h, i]) => ({ t, s, h, i })), 'Ferramentas', 6);
    if (!q) f(ACOES.map(([t, s, h, i]) => ({ t, s, h, i })), 'Ações', 6); else f(ACOES.map(([t, s, h, i]) => ({ t, s, h, i })), 'Ações', 3);
    if (dados) {
      f(dados.P.map(p => ({ t: p.nome, s: dados.M.filter(m => m.pasta === p.id).length + ' modelos', h: 'docflow.html#p=' + p.id, i: 'folder' })), 'Pastas', q ? 5 : 10);
      if (q) f(dados.M.filter(m => !m.fluxo).map(m => ({ t: m.nome, s: (dados.P.find(p => p.id === m.pasta) || {}).nome + ', ' + m.tipo, h: 'docflow.html#m=' + m.id, i: 'doc' })), 'Modelos', 8);
    }
    return g;
  }
  function desenhar() {
    const g = montar(inp.value), q = fold(inp.value.trim()); itens = []; let h = '';
    g.forEach(([rot, arr]) => { h += `<div class="g">${rot}</div>`; arr.forEach(a => { itens.push(a); h += `<button class="it" data-i="${itens.length - 1}">${ico(a.i)}<span class="t">${marca(a.t, q)}</span>${a.s ? `<small>${esc(a.s)}</small>` : ''}</button>` }) });
    res.innerHTML = h || '<div class="vz">Nada encontrado.</div>'; sel = 0; marcar();
  }
  function marcar() { res.querySelectorAll('.it').forEach((b, i) => b.classList.toggle('on', i === sel)); const on = res.querySelector('.it.on'); if (on) on.scrollIntoView({ block: 'nearest' }) }
  function ir(i) { const a = itens[i]; if (!a) return; fechar(); if (location.pathname.endsWith('docflow.html') && a.h.startsWith('docflow.html#')) { location.hash = a.h.split('#')[1]; return } location.href = a.h }
  function abrir() {
    if (aberto) return; aberto = true; el.classList.add('on'); inp.value = ''; carregar(() => desenhar()); desenhar(); setTimeout(() => inp.focus(), 30);
  }
  function fechar() { aberto = false; el.classList.remove('on') }

  function init() {
    el = document.createElement('div'); el.className = 'cmdk'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Buscar e ir para');
    el.innerHTML = `<div class="box"><div class="q">${ico('search')}<input type="text" placeholder="Buscar ferramenta, pasta ou modelo" autocomplete="off" spellcheck="false" aria-label="Buscar"><kbd>Esc</kbd></div><div class="res" role="listbox"></div><div class="ft"><span><kbd>↑</kbd><kbd>↓</kbd> navegar</span><span><kbd>Enter</kbd> abrir</span></div></div>`;
    document.body.appendChild(el); inp = el.querySelector('input'); res = el.querySelector('.res');
    inp.addEventListener('input', desenhar);
    el.addEventListener('mousedown', e => { if (e.target === el) fechar() });
    res.addEventListener('mousemove', e => { const b = e.target.closest('.it'); if (b && +b.dataset.i !== sel) { sel = +b.dataset.i; marcar() } });
    res.addEventListener('click', e => { const b = e.target.closest('.it'); if (b) ir(+b.dataset.i) });
    inp.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); sel = Math.min(itens.length - 1, sel + 1); marcar() }
      else if (e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, sel - 1); marcar() }
      else if (e.key === 'Enter') { e.preventDefault(); ir(sel) }
    });
    document.addEventListener('keydown', e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); aberto ? fechar() : abrir() }
      else if (e.key === 'Escape' && aberto) fechar();
      else if (e.key === '/' && !aberto && !/^(input|textarea|select)$/i.test(document.activeElement.tagName) && !document.activeElement.isContentEditable) { e.preventDefault(); abrir() }
    });
    document.addEventListener('click', e => { if (e.target.closest('[data-cmdk]')) { e.preventDefault(); abrir() } });
    const fim = document.querySelector('.bar0 .end');
    if (fim && !fim.querySelector('[data-cmdk]')) { const b = document.createElement('button'); b.type = 'button'; b.className = 'kbar'; b.setAttribute('data-cmdk', ''); b.setAttribute('aria-label', 'Buscar e ir para'); b.innerHTML = `${ico('search')}<span>Buscar</span><kbd>Ctrl K</kbd>`; fim.appendChild(b) }
    if (/Mac|iPhone|iPad/.test(navigator.platform)) document.querySelectorAll('.kbar kbd').forEach(k => k.textContent = '⌘ K');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
