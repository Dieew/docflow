/* FI Doc Flow: painel Em andamento e biblioteca de modelos em pastas */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const fold = s => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const fmtD = iso => iso.split('-').reverse().join('/');
  const ico = n => `<svg><use href="#i-${n}"/></svg>`;
  const ST = { vigente: 'Vigente', revisao: 'Em revisão', obsoleto: 'Obsoleto' };
  const PA = id => PASTAS.find(p => p.id === id);
  const plural = (n, a, b) => n + ' ' + (n === 1 ? a : b);

  /* ---------------- biblioteca ---------------- */
  const S = { p: '', t: '', q: '', m: '', open: {} };
  let ultima = null;
  const lerHash = () => { const u = new URLSearchParams(location.hash.slice(1)); S.p = PA(u.get('p') || '') ? u.get('p') : ''; S.t = TIPOS.includes(u.get('t')) ? u.get('t') : ''; S.q = u.get('q') || ''; S.m = u.get('m') || '' };
  const gravar = (substitui = true) => {
    const u = new URLSearchParams(); ['p', 't', 'q', 'm'].forEach(k => S[k] && u.set(k, S[k])); const h = u.toString();
    const url = location.pathname + location.search + (h ? '#' + h : '');
    if (url === location.pathname + location.search + location.hash) return;
    substitui ? history.replaceState(null, '', url) : history.pushState(null, '', url);
  };
  const nPasta = id => MODELOS.filter(m => m.pasta === id).length;
  const nome = m => esc(m.nome);

  const FOLDER = `<svg class="fico" viewBox="0 0 52 44" aria-hidden="true"><path class="bk" d="M3 9a4 4 0 0 1 4-4h11l5 6h22a4 4 0 0 1 4 4v22a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4z"/><path class="fr" d="M3 18a3 3 0 0 1 3-3h40a3 3 0 0 1 3 3l-2.2 19a3 3 0 0 1-3 2.6H8.2a3 3 0 0 1-3-2.6z"/></svg>`;

  function vRaiz() {
    return `<div class="fgrid">` + PASTAS.map((p, i) => {
      const n = nPasta(p.id), fx = MODELOS.filter(m => m.pasta === p.id && m.fluxo).length;
      return `<button type="button" class="fd spot rv" style="--d:${i % 5}" data-p="${p.id}" aria-label="Abrir a pasta ${esc(p.nome)}">${FOLDER}<h3>${esc(p.nome)}</h3><small>${plural(n, 'modelo', 'modelos')}${fx ? `<i>${fx === 1 ? '1 com preenchimento' : fx + ' com preenchimento'}</i>` : ''}</small></button>`;
    }).join('') + `</div>`;
  }
  const linhaM = (m, comPasta) => `<button type="button" class="mr" data-m="${m.id}"><span class="n">${ico('doc')}<b>${nome(m)}</b>${m.fluxo ? '<span class="sx fx">Preenchimento</span>' : ''}${comPasta ? `<small class="pa">${esc(PA(m.pasta).nome)}, ${esc(m.tipo)}</small>` : ''}</span><span class="v">${esc(m.versao)}</span><span class="sx ${m.status}">${ST[m.status]}</span><span class="u">${fmtD(m.atualizado)}</span></button>`;
  const cabec = p => `<div class="bcr"><button type="button" data-p="">Biblioteca</button>${ico('chev')}${p ? `<b>${esc(p.nome)}</b>` : ''}</div>`;

  function vPasta() {
    const p = PA(S.p);
    const gr = TIPOS.map(t => ({ t, ms: MODELOS.filter(m => m.pasta === p.id && m.tipo === t) })).filter(g => g.ms.length);
    const aberto = (g, i) => { const k = p.id + '/' + g.t; return k in S.open ? S.open[k] : (i === 0 || g.ms.some(m => m.fluxo)) };
    return cabec(p) + `<div class="fh" style="view-transition-name:fhead"><h3>${esc(p.nome)}</h3><p>${esc(p.descricao)}</p></div>` +
      gr.map((g, i) => `<div class="gr${aberto(g, i) ? ' open' : ''}" data-k="${p.id}/${esc(g.t)}"><button type="button" class="gh" aria-expanded="${aberto(g, i)}">${esc(g.t)}<span class="ct">${g.ms.length}</span>${ico('chevd').replace('<svg>', '<svg class="cv">')}</button><div class="gb"><div class="gi">${g.ms.map(m => linhaM(m, false)).join('')}</div></div></div>`).join('');
  }
  const ranque = q => (a, b) => {
    if (q) { const sa = fold(a.nome).startsWith(q) ? 0 : 1, sb = fold(b.nome).startsWith(q) ? 0 : 1; if (sa !== sb) return sa - sb }
    if (a.fluxo !== b.fluxo) return a.fluxo ? -1 : 1;
    return a.nome.localeCompare(b.nome, 'pt-BR');
  };
  function filtrar() {
    const q = fold(S.q.trim());
    return MODELOS.filter(m => (!S.p || m.pasta === S.p) && (!S.t || m.tipo === S.t) && (!q || fold(m.nome + ' ' + PA(m.pasta).nome + ' ' + m.tipo).includes(q))).sort(ranque(q));
  }
  function vRes() {
    const r = filtrar(), ch = [];
    if (S.p) ch.push(['p', PA(S.p).nome]); if (S.t) ch.push(['t', S.t]); if (S.q.trim()) ch.push(['q', '“' + S.q.trim() + '”']);
    return cabec(S.p ? PA(S.p) : null).replace(/<b>.*?<\/b>/, S.p ? `<button type="button" data-p="${S.p}">${esc(PA(S.p).nome)}</button>${ico('chev')}<b>Resultados</b>` : '<b>Resultados</b>') +
      `<div class="rh"><span class="nres">${plural(r.length, 'resultado', 'resultados')}</span>${ch.map(([k, v]) => `<span class="fch">${esc(v)}<button type="button" data-rm="${k}" aria-label="Remover filtro">${ico('x')}</button></span>`).join('')}</div>` +
      (r.length ? `<div class="rl">${r.map(m => linhaM(m, true)).join('')}</div>` : '<div class="vz">Nenhum modelo encontrado</div>');
  }
  const chave = () => S.q || S.t ? 'res' : S.p ? 'pasta' : 'raiz';
  function desenharVista(anim, origem) {
    const k = chave() + '|' + S.p + '|' + S.t + '|' + S.q;
    const fn = () => { $('#lv').innerHTML = chave() === 'res' ? vRes() : chave() === 'pasta' ? vPasta() : vRaiz(); UI.revelar($('#lv')); desenharPill() };
    if (anim && document.startViewTransition && !UI.reduz() && ultima !== null) {
      if (origem) origem.style.viewTransitionName = 'fhead';
      const t = document.startViewTransition(fn); t.finished.finally(() => { if (origem) origem.style.viewTransitionName = '' });
    } else fn();
    ultima = k;
  }

  /* campo de busca em pílula, com painéis (estilo Airbnb) */
  const ps = $('#ps'), pop = $('#pop');
  let popK = '';
  function desenharPill() {
    $('#v_p').textContent = S.p ? PA(S.p).nome : 'Todas'; $('#v_p').classList.toggle('set', !!S.p);
    $('#v_t').textContent = S.t || 'Todos'; $('#v_t').classList.toggle('set', !!S.t);
    if (document.activeElement !== $('#q')) $('#q').value = S.q;
  }
  const marca = (txt, q) => { if (!q) return esc(txt); const i = fold(txt).indexOf(q); return i < 0 ? esc(txt) : esc(txt.slice(0, i)) + '<b>' + esc(txt.slice(i, i + q.length)) + '</b>' + esc(txt.slice(i + q.length)) };
  function conteudoPop(k) {
    if (k === 'p') {
      const n = id => id ? nPasta(id) : MODELOS.length;
      return `<div class="pgd">` + [{ id: '', nome: 'Todas as pastas' }, ...PASTAS].map(p => `<button type="button" class="po${p.id === S.p ? ' cur' : ''}" data-sp="${p.id}">${ico('folder')}<span class="t">${esc(p.nome)}</span><small>${n(p.id)}</small></button>`).join('') + `</div>`;
    }
    if (k === 't') {
      const base = MODELOS.filter(m => !S.p || m.pasta === S.p);
      return [{ t: '', n: base.length }, ...TIPOS.map(t => ({ t, n: base.filter(m => m.tipo === t).length })).filter(x => x.n)].map(x => `<button type="button" class="po${x.t === S.t ? ' cur' : ''}" data-st="${esc(x.t)}">${ico('doc')}<span class="t">${esc(x.t || 'Todos os tipos')}</span><small>${x.n}</small></button>`).join('');
    }
    const q = fold(S.q.trim()); if (!q) return '';
    const fs = PASTAS.filter(p => fold(p.nome).includes(q)).slice(0, 3), ms = MODELOS.filter(m => fold(m.nome).includes(q)).sort(ranque(q)).slice(0, 6);
    if (!fs.length && !ms.length) return '';
    return (fs.length ? `<div class="pt">Pastas</div>` + fs.map(p => `<button type="button" class="po" data-sp="${p.id}" data-limpa="1">${ico('folder')}<span class="t">${marca(p.nome, q)}</span><small>${nPasta(p.id)}</small></button>`).join('') : '') +
      (ms.length ? `<div class="pt">Modelos</div>` + ms.map(m => `<button type="button" class="po" data-sm="${m.id}">${ico('doc')}<span class="t">${marca(m.nome, q)}</span><small>${esc(PA(m.pasta).nome)}</small></button>`).join('') : '');
  }
  function abrirPop(k) {
    const h = conteudoPop(k); if (!h) { fecharPop(); return }
    popK = k; pop.innerHTML = h;
    const seg = k === 'p' ? $('#sg_p') : k === 't' ? $('#sg_t') : $('#sg_q');
    const larg = Math.min(540, ps.clientWidth); const esq = Math.max(0, Math.min(seg.offsetLeft, ps.clientWidth - larg));
    pop.style.left = esq + 'px'; pop.style.width = larg + 'px'; pop.style.setProperty('--ox', Math.max(8, seg.offsetLeft - esq + 40) + 'px');
    pop.classList.add('on'); ps.classList.add('act');
    ['sg_q', 'sg_p', 'sg_t'].forEach(id => $('#' + id).classList.toggle('on', $('#' + id) === seg));
    $('#sg_p').setAttribute('aria-expanded', k === 'p'); $('#sg_t').setAttribute('aria-expanded', k === 't');
  }
  function fecharPop() { popK = ''; pop.classList.remove('on'); ps.classList.remove('act'); ['sg_q', 'sg_p', 'sg_t'].forEach(id => $('#' + id).classList.remove('on')); $('#sg_p').setAttribute('aria-expanded', 'false'); $('#sg_t').setAttribute('aria-expanded', 'false') }
  const ir = (mut, anim = true, origem = null) => { Object.assign(S, mut); gravar(false); desenharVista(anim, origem); fecharPop() };

  $('#sg_p').addEventListener('click', () => popK === 'p' ? fecharPop() : abrirPop('p'));
  $('#sg_t').addEventListener('click', () => popK === 't' ? fecharPop() : abrirPop('t'));
  $('#sg_q').addEventListener('click', () => $('#q').focus());
  $('#q').addEventListener('focus', () => { if (S.q.trim()) abrirPop('q'); else { ps.classList.add('act'); $('#sg_q').classList.add('on') } });
  $('#q').addEventListener('input', e => { S.q = e.target.value; gravar(true); desenharVista(false); if (S.q.trim()) abrirPop('q'); else fecharPop() });
  ps.addEventListener('submit', e => { e.preventDefault(); fecharPop(); $('#q').blur(); $('#lv').scrollIntoView({ behavior: UI.reduz() ? 'auto' : 'smooth', block: 'start' }) });
  document.addEventListener('pointerdown', e => { if (popK || ps.classList.contains('act')) { if (!e.target.closest('#ps')) fecharPop() } });
  pop.addEventListener('click', e => {
    const b = e.target.closest('.po'); if (!b) return;
    if (b.dataset.sm) { fecharPop(); abrirM(b.dataset.sm); return }
    if (b.dataset.sp !== undefined) { const p = b.dataset.sp; ir(b.dataset.limpa ? { p, q: '', t: '' } : { p, t: p === S.p ? S.t : '' }); if (b.dataset.limpa) $('#q').value = ''; return }
    if (b.dataset.st !== undefined) ir({ t: b.dataset.st });
  });

  /* cliques na vista */
  $('#lv').addEventListener('click', e => {
    const f = e.target.closest('.fd[data-p]'); if (f) { ir({ p: f.dataset.p, q: '', t: '' }, true, f); window.scrollTo({ top: $('#biblioteca').offsetTop - 70, behavior: 'auto' }); return }
    const bc = e.target.closest('.bcr button'); if (bc) { ir(bc.dataset.p ? { p: bc.dataset.p, q: '', t: '' } : { p: '', q: '', t: '' }); return }
    const rm = e.target.closest('[data-rm]'); if (rm) { const k = rm.dataset.rm; ir({ [k]: '' }); if (k === 'q') $('#q').value = ''; return }
    const gh = e.target.closest('.gh'); if (gh) { const g = gh.parentElement, on = !g.classList.contains('open'); g.classList.toggle('open', on); gh.setAttribute('aria-expanded', on); S.open[g.dataset.k] = on; return }
    const m = e.target.closest('.mr'); if (m) abrirM(m.dataset.m);
  });

  /* ficha do modelo */
  function abrirM(id) {
    const m = MODELOS.find(x => x.id === id); if (!m) return; S.m = id; gravar(true);
    const sub = m.substituto && MODELOS.find(x => x.id === m.substituto), p = PA(m.pasta);
    $('#dr').innerHTML = `<button class="x" id="cl" aria-label="Fechar">${ico('x')}</button>
      <div class="path"><button type="button" data-ir="${p.id}">${esc(p.nome)}</button>${ico('chev')}<button type="button" data-ir="${p.id}" data-t="${esc(m.tipo)}">${esc(m.tipo)}</button></div>
      <h2>${nome(m)}</h2>
      <div class="tags"><span class="sx ${m.status}">${ST[m.status]}</span>${m.fluxo ? '<span class="sx fx">Preenchimento disponível</span>' : ''}</div>
      ${m.status === 'obsoleto' && sub ? `<div class="note">Substituído por <b>${esc(sub.nome)}</b>, ${esc(sub.versao)}.</div>` : ''}
      ${m.status === 'revisao' ? '<div class="note">Em revisão. Prefira o modelo vigente equivalente.</div>' : ''}
      <dl class="pr"><dt>Versão</dt><dd>${esc(m.versao)}</dd><dt>Responsável</dt><dd>${esc(m.responsavel)}</dd><dt>Atualizado em</dt><dd>${fmtD(m.atualizado)}</dd><dt>Você preenche</dt><dd><div class="chs">${(m.campos || []).map(c => `<span>${esc(c)}</span>`).join('')}</div></dd><dt>O que mudou</dt><dd>${esc(m.mudanca)}</dd></dl>
      <h4>Histórico de versões</h4><ul class="hist">${m.historico.map(h => `<li><b>${esc(h.versao)}</b>, ${fmtD(h.data)}<small>${esc(h.mudanca)}</small></li>`).join('')}</ul>
      <div class="fl2" id="fl2"></div>`;
    const fl = $('#fl2');
    if (m.fluxo) fl.insertAdjacentHTML('beforeend', `<a class="btn" href="${esc(m.pagina)}">${ico('play')}Abrir preenchimento</a>`);
    if (m.arquivo) fl.insertAdjacentHTML('beforeend', `<a class="btn ghost" href="${esc(m.arquivo)}" download>${ico('dl')}Baixar em branco</a>`);
    if (sub) { const b = document.createElement('button'); b.className = 'btn ghost'; b.textContent = 'Abrir ' + sub.versao; b.onclick = () => abrirM(sub.id); fl.appendChild(b) }
    $('#ov').classList.add('show'); setTimeout(() => $('#cl').focus(), 60);
  }
  function fecharM() { if (!$('#ov').classList.contains('show')) return; $('#ov').classList.remove('show'); S.m = ''; gravar(true) }
  $('#ov').addEventListener('click', e => { if (e.target.id === 'ov' || e.target.closest('#cl')) fecharM(); const b = e.target.closest('[data-ir]'); if (b) { $('#ov').classList.remove('show'); S.m = ''; ir({ p: b.dataset.ir, t: b.dataset.t || '', q: '' }) } });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { fecharM(); fecharPop() } });

  /* histórico do navegador e links diretos */
  const sincronizar = () => {
    lerHash(); const k = chave() + '|' + S.p + '|' + S.t + '|' + S.q;
    if (k !== ultima) desenharVista(true); desenharPill();
    if (S.m) abrirM(S.m); else if ($('#ov').classList.contains('show')) { $('#ov').classList.remove('show') }
  };
  window.addEventListener('popstate', sincronizar); window.addEventListener('hashchange', sincronizar);

  lerHash(); desenharVista(false); desenharPill(); if (S.m) abrirM(S.m);
  if (location.hash === '#biblioteca') setTimeout(() => $('#biblioteca').scrollIntoView(), 50);
})();
