const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const ico = n => `<svg><use href="#i-${n}"/></svg>`;
const tip = t => `<button type="button" class="tp" aria-label="Mais informações" data-tip="${esc(t)}">${ico('info')}</button>`;
const MIME = { xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' };
const KEY = 'fi_prc_v1';
const TIPOS_DOC = { situacao: 'Situação cadastral (CNPJ)', nfe: 'Nota fiscal eletrônica (NF-e)', nfse: 'Nota fiscal de serviço (NFS-e)', extrato: 'Extrato bancário', comprovante: 'Comprovante de pagamento', contrato: 'Contrato ou termo', despesas: 'Planilha de despesas', orcamento: 'Planilha de orçamento', cronograma: 'Cronograma técnico' };

/* ---------- motor (worker) ---------- */
let ready = false, worker = null;
function semMotor(motivo) { ready = false; const b = $('#boot'); if (!b) return; b.classList.remove('wait'); b.classList.add('off');
  b.innerHTML = '<span>Motor indisponível</span>'; b.setAttribute('data-tip', location.protocol === 'file:' ? 'Abra o site pelo endereço publicado no GitHub Pages. Abrindo o arquivo direto do computador, o motor não inicia.' : (motivo || 'Não foi possível iniciar o motor. Verifique a internet e recarregue a página.')); b.tabIndex = 0 }
try { worker = new Worker('worker.js'); worker.onerror = () => semMotor() } catch (e) { semMotor() }
let seq = 0; const pend = {};
const call = (msg, xfer = []) => new Promise(res => { const id = ++seq; if (!worker) return res({ ok: false, erro: 'Motor indisponível' }); pend[id] = res; worker.postMessage({ ...msg, id }, xfer) });
if (worker) worker.onmessage = ev => {
  const m = ev.data;
  if (m.t === 'status') {
    if (m.m === 'Pronto.') { ready = true; $('#boot').classList.remove('wait'); $('#boot').innerHTML = ico('check') + 'Motor pronto'; render(true) }
    else if (!ready) { $('#boot span').textContent = m.m; window.UI && UI.prog(m.p) }
  } else if (m.t === 'fatal') { semMotor('Falha ao iniciar o motor: ' + m.m + '. Verifique a internet e recarregue.') }
  else if (m.t === 'done') { pend[m.id](m.out); delete pend[m.id] }
};
const save = (buf, nome, type) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([buf], { type })); a.download = nome; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); window.UI && UI.toast(nome + ' baixado.') };

/* ---------- números, datas e documentos ---------- */
const parseNum = v => {
  if (v == null) return null; if (typeof v === 'number') return v;
  let s = String(v).trim().replace(/R\$/g, '').replace(/\s/g, ''); if (!s) return null;
  if (/^-?\d{1,3}(\.\d{3})+(,\d+)?$/.test(s)) s = s.replace(/\./g, '').replace(',', '.');
  else if (s.includes(',')) s = s.replace(/\./g, '').replace(',', '.');
  else if (/^-?\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
  const n = Number(s); return isNaN(n) ? NaN : n;
};
const num = v => { const n = parseNum(v); return n == null || isNaN(n) ? 0 : n };
const brl = n => (n || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const fmt2 = n => n.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const pctf = n => n == null ? '' : (n * 100).toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + '%';
const cnpjDig = v => String(v || '').replace(/\D/g, '');
const cnpjFmt = d => d.length === 14 ? `${d.slice(0, 2)}.${d.slice(2, 5)}.${d.slice(5, 8)}/${d.slice(8, 12)}-${d.slice(12)}` : d;
const cnpjOk = d => { if (d.length !== 14 || /^(\d)\1+$/.test(d)) return false; const dv = b => { const w = b.length === 12 ? [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] : [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]; const r = [...b].reduce((a, c, i) => a + +c * w[i], 0) % 11; return r < 2 ? '0' : String(11 - r) }; return d[12] === dv(d.slice(0, 12)) && d[13] === dv(d.slice(0, 13)) };
const fold = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const dBR = iso => /^\d{4}-\d{2}-\d{2}$/.test(iso || '') ? iso.split('-').reverse().join('/') : (iso || '');

/* ---------- estado e rascunhos ---------- */
const MOD = id => PRC.mods[id];
const novo = (mod, ant) => {
  const m = MOD(mod);
  return {
    id: 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), mod, meta: { nome: m.nome, financiador: m.financiador, reemb: m.reemb },
    ident: { contrato: '', titulo: '', empresa: '', cnpj: '', tipo: '', numero: '', inicio: '', fim: '', valor_total: '', valor_fin: '', valor_cp: '', liberado: '', comprovado_ant: '' },
    limites: { ...m.limites }, rubricas: m.rubricas.map(([nome, grupo]) => ({ nome, grupo, fin: '', cp: '' })), despesas: [], pagamentos: [], docs: [],
    saldo: { rend: '', rend_usado: '', devolvido: '', devolucao_data: '', saldo_conta: '' }, exec: { resumo: '', resultados: '', dificuldades: '', proximos: '' }, atividades: [],
    anexos: m.anexos.map(nome => ({ nome, ok: false })), padrao: { rubrica: '', fonte: '' }, ...(ant || {}),
  };
};
let db = { atual: null, itens: [] };
try { const j = localStorage.getItem(KEY); if (j) db = JSON.parse(j) } catch (e) { }
const QS = new URLSearchParams(location.search), qm = QS.get('m'), modUrl = qm && PRC.mods[qm] ? qm : null, idUrl = QS.get('id'), querNovo = QS.get('novo') === '1';
db.itens = (db.itens || []).filter(r => r && PRC.mods[r.mod]);
if (modUrl) { const ex = db.itens.filter(r => r.mod === modUrl).pop(); if (ex) db.atual = ex.id; else { const n = novo(modUrl); db.itens.push(n); db.atual = n.id } }
if (idUrl && db.itens.find(r => r.id === idUrl)) db.atual = idUrl;
if (!db.itens.find(r => r.id === db.atual)) db.atual = db.itens.length ? db.itens[0].id : null;
const modDe = (fin, reemb) => Object.keys(PRC.mods).find(k => PRC.mods[k].financiador === fin && !!PRC.mods[k].reemb === !!reemb);
const cur = () => db.itens.find(r => r.id === db.atual);
const FIN = () => cur().meta.financiador;
const nomeDe = r => { const m = MOD(r.mod); return m.curto + (r.ident.empresa ? ', ' + r.ident.empresa : '') + (r.ident.contrato ? ' (' + r.ident.contrato + ')' : '') };
let tSave; const persist = () => { const c = cur(); if (c) c.upd = Date.now(); clearTimeout(tSave); tSave = setTimeout(() => { try { localStorage.setItem(KEY, JSON.stringify(db)); $('#saved').textContent = 'Rascunho salvo' } catch (e) { $('#saved').textContent = 'Não foi possível salvar o rascunho' } }, 350) };
const get = (r, p) => p.split('.').reduce((o, k) => (o == null ? o : o[k]), r);
const set = (r, p, v) => { const a = p.split('.'); let o = r; a.slice(0, -1).forEach(k => { o = o[k] = o[k] || {} }); o[a[a.length - 1]] = v };

/* ---------- cálculo no navegador (a conferência oficial roda no motor) ---------- */
function calc(r) {
  const fin = r.meta.financiador, cp = 'Contrapartida';
  const rubs = r.rubricas.filter(x => x.nome.trim()); const ex = {}; rubs.forEach(x => { ex[x.nome.trim()] = { f: 0, c: 0 } });
  r.despesas.forEach(x => { const v = num(x.valor), k = (x.rubrica || '').trim(); if (!v || !(k in ex)) return; if (x.fonte === fin) ex[k].f += v; else if (x.fonte === cp) ex[k].c += v });
  const linhas = rubs.map(x => { const k = x.nome.trim(), a = num(x.fin), c = num(x.cp); return { nome: k, grupo: x.grupo, aprov_fin: a, aprov_cp: c, exec_fin: ex[k].f, exec_cp: ex[k].c, saldo_fin: a - ex[k].f, pct: a ? ex[k].f / a : null } });
  const S = k => linhas.reduce((a, l) => a + l[k], 0), I = r.ident, sd = r.saldo;
  const liberado = num(I.liberado), ant = num(I.comprovado_ant), per = S('exec_fin'), ac = ant + per;
  return { linhas, tot: { aprov_fin: S('aprov_fin'), aprov_cp: S('aprov_cp'), exec_fin: per, exec_cp: S('exec_cp'), saldo_fin: S('saldo_fin') }, liberado, comprovado_per: per, comprovado_ac: ac, saldo_comprovar: liberado - ac, pct_comprov: liberado ? ac / liberado : null,
    a_devolver: Math.max(0, liberado - ac + num(sd.rend) - num(sd.rend_usado) - num(sd.devolvido)), lancado: r.despesas.reduce((a, x) => a + num(x.valor), 0) };
}
const despOk = (r, x) => { const v = num(x.valor); return v > 0 && /^\d{4}-\d{2}-\d{2}$/.test(x.data || '') && r.rubricas.some(k => k.nome.trim() === (x.rubrica || '').trim()) && [r.meta.financiador, 'Contrapartida'].includes(x.fonte) };

/* ---------- campos ---------- */
const FLD = {
  'ident.contrato': { t: 'text' }, 'ident.titulo': { t: 'text' }, 'ident.empresa': { t: 'text' }, 'ident.cnpj': { t: 'cnpj' }, 'ident.numero': { t: 'int' }, 'ident.inicio': { t: 'date' }, 'ident.fim': { t: 'date' },
  'ident.valor_total': { t: 'money' }, 'ident.valor_fin': { t: 'money' }, 'ident.valor_cp': { t: 'money' }, 'ident.liberado': { t: 'money' }, 'ident.comprovado_ant': { t: 'money' },
  'saldo.rend': { t: 'money' }, 'saldo.rend_usado': { t: 'money' }, 'saldo.devolvido': { t: 'money' }, 'saldo.devolucao_data': { t: 'date' }, 'saldo.saldo_conta': { t: 'money' },
  'limites.capital_pct': { t: 'pct' }, 'limites.opadm_pct': { t: 'pct' }, 'limites.comprov_min_pct': { t: 'pct' }, 'limites.contra_min_pct': { t: 'pct' },
};
const ROT = () => ({
  'ident.contrato': 'Número do contrato', 'ident.titulo': 'Título do projeto', 'ident.empresa': 'Empresa', 'ident.cnpj': 'CNPJ', 'ident.numero': 'Nº da prestação', 'ident.inicio': 'Início do período', 'ident.fim': 'Fim do período',
  'ident.valor_total': 'Valor total do projeto', 'ident.valor_fin': 'Valor ' + FIN(), 'ident.valor_cp': 'Contrapartida', 'ident.liberado': 'Liberado até o período', 'ident.comprovado_ant': 'Comprovado em prestações anteriores',
  'saldo.rend': 'Rendimentos de aplicação', 'saldo.rend_usado': 'Rendimentos utilizados', 'saldo.devolvido': 'Valor devolvido', 'saldo.devolucao_data': 'Data da devolução', 'saldo.saldo_conta': 'Saldo em conta',
  'limites.capital_pct': 'Capital, máximo sobre o valor ' + FIN(), 'limites.opadm_pct': 'Operacional e administrativa, máximo', 'limites.comprov_min_pct': 'Comprovação mínima do liberado', 'limites.contra_min_pct': 'Contrapartida mínima do projeto',
});
function chk(p, v) {
  const t = FLD[p].t; if (v == null || String(v).trim() === '') return '';
  if (t === 'cnpj') { const d = cnpjDig(v); return d.length !== 14 ? 'O CNPJ precisa ter 14 dígitos.' : !cnpjOk(d) ? 'Os dígitos verificadores não conferem. Confira o número.' : '' }
  if (t === 'money' || t === 'pct' || t === 'int') { const n = parseNum(v); if (isNaN(n)) return 'Informe um número.'; if (n < 0) return 'Não pode ser negativo.'; if (t === 'pct' && n > 100) return 'Informe de 0 a 100.' }
  if (p === 'ident.fim') { const i = cur().ident.inicio; if (i && v < i) return 'O fim é anterior ao início.' }
  return '';
}
function fld(p, o = {}) {
  const r = cur(), f = FLD[p], v = get(r, p) ?? '', err = chk(p, v), key = p.split('.')[1], aj = PRC.ajuda[key] || o.tip || '', id = 'c_' + p.replace('.', '_'), rot = o.rotulo || ROT()[p];
  const b = `data-p="${p}" id="${id}"`; let ctl;
  if (f.t === 'money') ctl = `<span class="pre">R$</span><input ${b} inputmode="decimal" autocomplete="off" value="${esc(v)}" placeholder="0,00">`;
  else if (f.t === 'pct') ctl = `<input ${b} inputmode="decimal" autocomplete="off" value="${esc(v)}" placeholder="sem limite"><span class="suf">%</span>`;
  else if (f.t === 'int') ctl = `<input ${b} inputmode="numeric" autocomplete="off" value="${esc(v)}" placeholder="1">`;
  else if (f.t === 'date') ctl = `<input ${b} type="date" value="${esc(v)}">`;
  else if (f.t === 'cnpj') ctl = `<input ${b} class="l" inputmode="numeric" autocomplete="off" value="${esc(v)}" placeholder="00.000.000/0000-00" maxlength="18">`;
  else ctl = `<input ${b} autocomplete="off" value="${esc(v)}">`;
  return `<div class="f${err ? ' bad' : ''}${o.w2 ? ' w2' : ''}" data-f="${p}"><label for="${id}"><span>${esc(rot)}</span>${aj ? tip(aj) : ''}</label><div class="ip"${aj ? ` data-tip="${esc(aj)}"` : ''}>${ctl}</div>${err ? `<div class="err">${esc(err)}</div>` : ''}</div>`;
}
const calcF = (rot, val) => `<div class="f calc"><label><span>${esc(rot)}</span></label><div class="ip"><input readonly tabindex="-1" value="${esc(val)}" data-calc="${esc(rot)}"></div></div>`;
const blk = (t, inner, cls = '') => `<div class="blk"><h3>${esc(t)}</h3>${cls ? `<div class="fg ${cls}">${inner}</div>` : inner}</div>`;
const area = (p, rot, tp) => { const v = get(cur(), p) || ''; return `<div class="f w2"><label for="a_${p.replace('.', '_')}"><span>${esc(rot)}</span>${tp ? tip(tp) : ''}</label><div class="ip"><textarea data-p="${p}" id="a_${p.replace('.', '_')}" rows="4">${esc(v)}</textarea></div></div>` };

/* ---------- seções ---------- */
const SECS = [
  { id: 'dc', nome: 'Documentos de apoio', tip: 'Anexe notas fiscais, extratos, comprovantes, contrato e planilhas. O motor lê os arquivos e preenche o formulário; confira tudo antes de gerar.' },
  { id: 'id', nome: 'Identificação', tip: 'Dados do contrato, da empresa e do período desta prestação.' },
  { id: 'ex', nome: 'Execução técnica', tip: 'Atividades do período e o texto do relatório técnico.' },
  { id: 'or', nome: 'Orçamento', tip: 'Rubricas aprovadas e limites. Os valores iniciais são um ponto de partida: ajuste ao contrato.' },
  { id: 'de', nome: 'Despesas', tip: 'Uma linha por documento fiscal. Cole do Excel, importe um arquivo ou leia as notas na seção Documentos de apoio.' },
  { id: 'sd', nome: 'Saldo e rendimentos', tip: 'Rendimentos da aplicação, devolução e saldo da conta do projeto.' },
  { id: 'an', nome: 'Checklist de entrega', tip: 'Documentos a anexar na entrega. A lista inicial depende da modalidade; edite conforme o contrato.' },
  { id: 'rv', nome: 'Revisão e geração', tip: 'Conferência feita pelo motor. Pendências avisam, mas só dados obrigatórios ausentes bloqueiam a geração. A planilha e o Word seguem layout próprio para conferência: para o envio, transponha para o modelo oficial do financiador.' },
];
let secAtual = 'dc', revisao = null, msgs = {};

function stat(s) {
  const r = cur(), I = r.ident;
  if (s.id === 'dc') return { ok: r.docs.length > 0, parte: false, txt: r.docs.length ? r.docs.length + ' documento(s)' : 'nenhum anexado' };
  if (s.id === 'id') { const ks = ['contrato', 'titulo', 'empresa', 'cnpj', 'tipo', 'inicio', 'fim', 'valor_fin', 'liberado'], c = ks.filter(k => String(I[k] || '').trim()).length; return { ok: c === ks.length, parte: c > 0, txt: `${c} de ${ks.length} campos` } }
  if (s.id === 'ex') { const n = r.atividades.filter(a => (a.atividade || '').trim()).length, t = (r.exec.resumo || '').trim() ? 1 : 0; return { ok: n > 0 && t, parte: n > 0 || t, txt: `${n} atividade(s)` } }
  if (s.id === 'or') { const n = r.rubricas.filter(x => num(x.fin) > 0).length; return { ok: n > 0 && n === r.rubricas.filter(x => x.nome.trim()).length, parte: n > 0, txt: `${n} de ${r.rubricas.length} com valor` } }
  if (s.id === 'de') { const n = r.despesas.length, ok = r.despesas.filter(x => despOk(r, x)).length; return { ok: n > 0 && ok === n, parte: n > 0, txt: n ? `${ok} de ${n} completas` : 'nenhuma lançada' } }
  if (s.id === 'sd') { const c = ['rend', 'saldo_conta'].filter(k => String(r.saldo[k] || '').trim()).length; return { ok: c > 0, parte: false, txt: c ? 'preenchido' : 'opcional' } }
  if (s.id === 'an') { const n = r.anexos.filter(a => a.ok).length; return { ok: r.anexos.length > 0 && n === r.anexos.length, parte: n > 0, txt: `${n} de ${r.anexos.length} marcados` } }
  const R = revisao; return { ok: !!R && !R.erros.length && !R.avisos.length, parte: !!R && !R.erros.length, txt: R ? (R.erros.length ? R.erros.length + ' erro(s)' : R.avisos.length + ' aviso(s)') : 'conferir' };
}

/* ----- documentos de apoio ----- */
const bufs = {}; let lendo = 0;
function opts(lista, sel, vazio) { return `<option value="">${esc(vazio)}</option>` + lista.map(x => `<option ${x === sel ? 'selected' : ''}>${esc(x)}</option>`).join('') }
function viewDc() {
  const r = cur(), fin = FIN(), n = r.pagamentos.length, sem = r.despesas.filter(x => x.valor && !x.pgto_data).length;
  const pills = Object.values(TIPOS_DOC).map(t => `<span class="pill">${esc(t)}</span>`).join('');
  const cards = r.docs.slice().reverse().map(d => cardDoc(d)).join('') + Object.entries(erros).map(([id, e]) => cardErro(id, e)).join('');
  return `<h2>Documentos de apoio${tip(SECS[0].tip)}</h2>
  <label class="drop" id="drop" tabindex="0"><svg class="up"><use href="#i-up"/></svg><b>Arraste os documentos ou clique para escolher</b><small>PDF, XLSX ou CSV, vários de uma vez</small><input type="file" id="f_docs" multiple accept=".pdf,.xlsx,.xlsm,.csv" hidden></label>
  <div class="pills" style="margin:12px 0 18px">${pills}</div>
  <div class="fg c2" style="margin-bottom:18px">
    <div class="f"><label for="pd_rub"><span>Rubrica das despesas importadas</span>${tip('Aplicada às notas fiscais lidas. Deixe em branco para escolher linha a linha na seção Despesas.')}</label><div class="ip"><select id="pd_rub" data-pad="rubrica">${opts(r.rubricas.map(x => x.nome).filter(Boolean), r.padrao.rubrica, 'Escolher depois')}</select></div></div>
    <div class="f"><label for="pd_fon"><span>Fonte dos recursos</span>${tip('Fonte padrão das despesas importadas: recursos do financiador ou contrapartida.')}</label><div class="ip"><select id="pd_fon" data-pad="fonte">${opts([fin, 'Contrapartida'], r.padrao.fonte || fin, '')}</select></div></div>
  </div>
  ${lendo ? `<div class="al">Lendo ${lendo} documento(s)…</div>` : ''}
  ${!ready ? `<div class="al">${worker ? 'Motor iniciando. A leitura começa quando ele estiver pronto.' : 'O motor não iniciou. Veja a dica no topo da página.'}</div>` : ''}
  <div id="docs">${cards || '<div class="vazio">Nenhum documento lido ainda.</div>'}</div>
  ${(n || sem) ? `<div class="blk" style="margin-top:22px"><h3>Conciliação de pagamentos${tip('Procura, no extrato e nos comprovantes lidos, um débito com o mesmo valor de cada despesa e preenche a data do pagamento. Despesas que já têm data não são alteradas.')}</h3>
    <div class="kv" style="grid-template-columns:repeat(3,1fr)"><div><small>Débitos reconhecidos</small><span>${n}</span></div><div><small>Despesas sem data de pagamento</small><span>${sem}</span></div><div><small>Despesas lançadas</small><span>${r.despesas.length}</span></div></div>
    <button class="btn ghost sm" id="b_conc" ${!ready || !n || !sem ? 'disabled' : ''}>${ico('sync')}Conciliar pagamentos</button><span class="saved" id="m_conc" style="margin-left:12px">${esc(msgs.conc || '')}</span></div>` : ''}`;
}
const erros = {};
function cardDoc(d) {
  const ic = /\.pdf$/i.test(d.nome) ? 'pdf' : 'xls';
  const sug = (d.sugestoes || []).map((s, i) => `<li><span class="l">${esc(s.rotulo)}</span><span class="v">${esc(/^\d{4}-\d{2}-\d{2}$/.test(s.valor) ? dBR(s.valor) : s.valor)}</span>${s.nota ? tip(s.nota) : ''}<button class="btn ghost sm" data-sug="${d.id}:${i}" ${s.aplicado ? 'disabled' : ''}>${s.aplicado ? 'Aplicado' : 'Aplicar'}</button></li>`).join('');
  const ac = (d.acoes || []).map((a, i) => `<button class="btn ghost sm" data-ac="${d.id}:${i}" ${a.feito ? 'disabled' : ''}>${a.feito ? 'Aplicado' : esc(a.rotulo)}</button>`).join('');
  return `<div class="dcard"><div class="dh"><div class="ico ${ic}">${ico(ic === 'pdf' ? 'pdf' : 'xls')}</div><div class="dt1"><b>${esc(d.nome)}</b><span>${esc(d.rotulo)}</span></div><button class="x" data-rmdoc="${d.id}" aria-label="Remover da lista" data-tip="Remove o arquivo da lista, com as despesas e pagamentos lidos dele. Campos já aplicados em outras seções permanecem.">${ico('x')}</button></div>
    <div class="sitd">${(d.resumo || []).filter(x => x[1]).map(([a, b]) => `<div><small>${esc(a)}</small><span>${esc(b)}</span></div>`).join('')}</div>
    ${d.add ? `<div class="al ok">${esc(d.add)}</div>` : ''}${(d.avisos || []).map(a => `<div class="al">${esc(a)}</div>`).join('')}
    ${sug ? `<ul class="sug">${sug}</ul>` : ''}${ac ? `<div class="acs">${ac}</div>` : ''}</div>`;
}
function cardErro(id, e) {
  return `<div class="dcard er"><div class="dh"><div class="ico pdf">${ico(/\.pdf$/i.test(e.nome) ? 'pdf' : 'xls')}</div><div class="dt1"><b>${esc(e.nome)}</b><span>Não foi lido</span></div><button class="x" data-rmerr="${id}" aria-label="Descartar">${ico('x')}</button></div>
    <div class="al c">${esc(e.erro)}</div>
    ${bufs[id] ? `<div class="acs"><label class="tsel"><span>Ler como</span><select class="sel" data-tipo="${id}"><option value="">Escolher o tipo</option>${Object.entries(TIPOS_DOC).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select></label></div>` : ''}</div>`;
}
const normRub = (r, v) => { v = (v || '').trim(); if (!v) return r.padrao.rubrica || ''; const f = fold(v), ex = r.rubricas.find(k => fold(k.nome) === f) || r.rubricas.find(k => fold(k.nome).includes(f) || (f.length > 3 && f.includes(fold(k.nome)))); return ex ? ex.nome : v };
const normFonte = (r, v) => { const f = fold(v); if (!f) return r.padrao.fonte || r.meta.financiador; if (f.includes('contrap') || f.includes('propri')) return 'Contrapartida'; return r.meta.financiador };
const normDoc = v => { const f = fold(v); if (!f) return ''; if (/nfse|servic/.test(f)) return PRC.docTipos[1]; if (/nfe|notafiscal|^nf$/.test(f)) return PRC.docTipos[0]; if (/recibo/.test(f)) return 'Recibo'; if (/rpa/.test(f)) return 'RPA'; if (/fatura/.test(f)) return 'Fatura'; if (/folha/.test(f)) return 'Folha de pagamento'; if (/gps|fgts|darf|guia/.test(f)) return PRC.docTipos[6]; return PRC.docTipos.find(t => fold(t) === f) || v };
function setPath(r, campo, valor) { set(r, campo, valor); if (campo === 'ident.cnpj') r.ident.cnpj = cnpjDig(valor).length === 14 ? cnpjFmt(cnpjDig(valor)) : valor }

async function lerDocs(files, tipo) {
  const r = cur(); const ctx = JSON.stringify({ inicio: r.ident.inicio, fim: r.ident.fim });
  for (const f of files) {
    if (!/\.(pdf|xlsx|xlsm|csv)$/i.test(f.name)) { erros['e' + (++seq)] = { nome: f.name, erro: 'Formato não suportado. Envie PDF, XLSX ou CSV.' }; continue }
    if (cur().docs.some(d => d.nome === f.name)) { window.UI && UI.toast(f.name + ' já foi lido. Remova da lista para ler de novo.', 'er'); continue }
    lendo++; render(true);
    const buf = await f.arrayBuffer(); const id = 'd' + (++seq); bufs[id] = { buf: buf.slice(0), nome: f.name };
    await processar(id, buf, f.name, tipo, ctx);
    lendo--;
  }
  persist(); render(true);
}
async function processar(id, buf, nome, tipo, ctx) {
  const r = cur(), o = await call({ t: 'prc_doc', buf, nome, tipo: tipo || '', ctx }, [buf]);
  if (!o.ok) { erros[id] = { nome, erro: o.erro || 'Não foi possível ler.' }; if (o.detalhe) console.error(o.detalhe); return }
  delete erros[id];
  const d = { id, nome, tipo: o.tipo, rotulo: o.rotulo, resumo: o.resumo, avisos: o.avisos || [], sugestoes: o.sugestoes || [], acoes: [], add: '' };
  const cn = cnpjDig(r.ident.cnpj);
  if (o.despesas.length) {
    const novas = o.despesas.map(x => { const n = parseNum(x.valor); return { ...x, valor: n != null && !isNaN(n) ? fmt2(n) : x.valor, rubrica: normRub(r, x.rubrica), fonte: normFonte(r, x.fonte), doc_tipo: normDoc(x.doc_tipo), origem: nome } });
    r.despesas.push(...novas); d.add = `${novas.length} despesa(s) adicionada(s) em Despesas.`;
    if (cn.length === 14) (o.dest || []).forEach((dd, i) => { if (dd && dd !== cn) d.avisos.push(`Documento ${novas[i]?.doc_num || ''}: emitido para o CNPJ ${cnpjFmt(dd)}, diferente do informado na identificação.`) });
  }
  if (o.pagamentos.length) { o.pagamentos.forEach(p => r.pagamentos.push({ ...p, arquivo: nome })); d.add = `${o.pagamentos.length} pagamento(s) reconhecido(s) para conciliar.` }
  if (o.rubricas.length) { d.dados = { rubricas: o.rubricas }; const vazio = r.rubricas.every(x => !num(x.fin) && !num(x.cp)); d.acoes.push({ k: 'rub', rotulo: 'Usar como orçamento', feito: false }); if (vazio) aplicarAcao(d, 0) }
  if (o.atividades.length) { d.dados = { atividades: o.atividades }; d.acoes.push({ k: 'ati', rotulo: r.atividades.length ? 'Substituir atividades' : 'Importar atividades', feito: false }); if (!r.atividades.some(a => (a.atividade || '').trim())) aplicarAcao(d, 0) }
  d.sugestoes.forEach(s => {
    if (FLD[s.campo] && FLD[s.campo].t === 'money') { const n = parseNum(s.valor); if (n != null && !isNaN(n)) s.valor = fmt2(n) }
    const atual = String(get(r, s.campo) || '').trim(), igual = FLD[s.campo] && FLD[s.campo].t === 'cnpj' ? cnpjDig(atual) === cnpjDig(s.valor) : atual === s.valor;
    if (igual) s.aplicado = true; else if (!s.nota && !atual) { setPath(r, s.campo, s.valor); s.aplicado = true }
  });
  r.docs = r.docs.filter(x => x.id !== id); r.docs.push(d); revisao = null;
}
function aplicarAcao(d, i) {
  const r = cur(), a = d.acoes[i];
  if (a.k === 'rub') { r.rubricas = d.dados.rubricas.map(x => ({ ...x, fin: fmt2(num(x.fin)), cp: fmt2(num(x.cp)) })); r.despesas.forEach(x => { x.rubrica = normRub(r, x.rubrica) }) }
  else if (a.k === 'ati') r.atividades = d.dados.atividades.map(x => ({ ...x }));
  a.feito = true;
}
async function conciliar() {
  const r = cur(), m = $('#m_conc'); if (m) m.textContent = 'Conciliando…';
  const o = await call({ t: 'prc_conciliar', json: JSON.stringify({ despesas: r.despesas, pagamentos: r.pagamentos }) });
  if (!o.ok) { msgs.conc = o.erro; render(true); return }
  o.itens.forEach(it => { r.despesas[it.i].pgto_data = it.pgto_data; r.despesas[it.i].pgto_ref = it.pgto_ref });
  msgs.conc = o.itens.length ? `${o.itens.length} despesa(s) com data de pagamento preenchida.` : 'Nenhum pagamento com o mesmo valor foi encontrado.';
  revisao = null; persist(); render(true); window.UI && UI.toast(msgs.conc, o.itens.length ? 'ok' : 'er');
}

/* ----- demais seções ----- */
function viewId() {
  const r = cur(), I = r.ident;
  return `<h2>Identificação${tip(SECS[1].tip)}</h2>
  ${blk('Contrato e projeto', fld('ident.contrato') + fld('ident.titulo'), 'c2')}
  ${blk('Empresa', fld('ident.empresa') + fld('ident.cnpj'), 'c2')}
  ${blk('Período', fld('ident.numero') + fld('ident.inicio') + fld('ident.fim'), 'c3')}
  ${blk('Valores do contrato', fld('ident.valor_total') + fld('ident.valor_fin') + fld('ident.valor_cp') + fld('ident.liberado') + fld('ident.comprovado_ant'), 'c3')}`;
}
function viewEx() {
  const r = cur();
  const ats = r.atividades.map((a, i) => `<div class="act"><div class="hd2"><span>Atividade ${i + 1}</span><button class="x" data-rmati="${i}" aria-label="Remover atividade ${i + 1}">${ico('trash')}</button></div>
    <div class="fg c4"><div class="f s2"><label><span>Atividade</span></label><div class="ip"><input data-t="ati" data-i="${i}" data-c="atividade" value="${esc(a.atividade)}"></div></div>
    <div class="f"><label><span>Início</span></label><div class="ip"><input type="date" data-t="ati" data-i="${i}" data-c="inicio" value="${esc(a.inicio)}"></div></div>
    <div class="f"><label><span>Fim</span></label><div class="ip"><input type="date" data-t="ati" data-i="${i}" data-c="fim" value="${esc(a.fim)}"></div></div>
    <div class="f"><label><span>Progresso</span></label><div class="ip"><input inputmode="decimal" data-t="ati" data-i="${i}" data-c="progresso" value="${esc(a.progresso)}" placeholder="0 a 100"><span class="suf">%</span></div></div>
    <div class="f s3"><label><span>Resultado</span></label><div class="ip"><input data-t="ati" data-i="${i}" data-c="resultado" value="${esc(a.resultado)}"></div></div>
    <div class="f s4"><label><span>Justificativa de atraso ou adiantamento</span></label><div class="ip"><input data-t="ati" data-i="${i}" data-c="justificativa" value="${esc(a.justificativa)}"></div></div></div></div>`).join('');
  let cron = null; try { cron = JSON.parse(localStorage.getItem('fi_cron_v1') || 'null') } catch (e) { }
  const nc = cron && cron.atividades ? cron.atividades.filter(a => (a.atividade || '').trim()).length : 0;
  return `<h2>Execução técnica${tip(SECS[2].tip)}</h2>
  ${blk('Atividades do período', (ats || '<div class="vazio">Nenhuma atividade.</div>') + `<div class="acs"><button class="btn ghost sm" id="b_addati">${ico('plus')}Adicionar atividade</button>
    <button class="btn ghost sm" id="b_cron" ${nc ? '' : 'disabled'} data-tip="${nc ? 'Copia as atividades do Cronograma técnico salvo neste navegador.' : 'Nenhum Cronograma técnico salvo neste navegador. Preencha-o na ferramenta Cronograma técnico ou anexe a planilha em Documentos de apoio.'}">${ico('gantt')}Importar do Cronograma técnico${nc ? ` (${nc})` : ''}</button></div>`)}
  ${blk('Relatório técnico', `<div class="fg" style="grid-template-columns:1fr">${area('exec.resumo', 'Resumo da execução no período')}${area('exec.resultados', 'Resultados alcançados')}${area('exec.dificuldades', 'Dificuldades e ajustes')}${r.ident.tipo === 'Final' ? '' : area('exec.proximos', 'Próximos passos')}</div>`)}`;
}
function viewOr() {
  const r = cur(), C = calc(r), fin = FIN();
  const lin = r.rubricas.map((x, i) => `<tr><td><input data-t="rub" data-i="${i}" data-c="nome" value="${esc(x.nome)}" aria-label="Nome da rubrica ${i + 1}"></td>
    <td><select data-t="rub" data-i="${i}" data-c="grupo" aria-label="Grupo">${Object.entries(PRC.grupos).map(([k, v]) => `<option value="${k}" ${x.grupo === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}</select></td>
    <td class="n"><input inputmode="decimal" data-t="rub" data-i="${i}" data-c="fin" data-m="1" value="${esc(x.fin)}" placeholder="0,00" aria-label="Aprovado ${fin}"></td>
    <td class="n"><input inputmode="decimal" data-t="rub" data-i="${i}" data-c="cp" data-m="1" value="${esc(x.cp)}" placeholder="0,00" aria-label="Aprovado contrapartida"></td>
    <td><button class="x" data-rmrub="${i}" aria-label="Remover rubrica">${ico('trash')}</button></td></tr>`).join('');
  return `<h2>Orçamento${tip(SECS[3].tip + ' ' + MOD(r.mod).tip)}</h2>
  ${blk('Rubricas aprovadas', `<div class="scroll2"><table class="et"><thead><tr><th style="min-width:250px">Rubrica</th><th style="min-width:170px">Grupo</th><th class="n" style="min-width:140px">Aprovado, ${esc(fin)}</th><th class="n" style="min-width:150px">Aprovado, contrapartida</th><th style="width:40px"></th></tr></thead><tbody>${lin}</tbody>
    <tfoot><tr><td colspan="2">Total</td><td class="n" id="o_f">${brl(C.tot.aprov_fin)}</td><td class="n" id="o_c">${brl(C.tot.aprov_cp)}</td><td></td></tr></tfoot></table></div>
    <div class="acs"><button class="btn ghost sm" id="b_addrub">${ico('plus')}Adicionar rubrica</button><button class="btn ghost sm" id="b_rubpad" data-tip="Troca a lista de rubricas pelo padrão da modalidade. Os valores digitados são perdidos.">Restaurar rubricas padrão</button></div>`)}
  ${blk('Limites da modalidade' , ['limites.capital_pct', 'limites.opadm_pct', 'limites.comprov_min_pct', 'limites.contra_min_pct'].map(p => fld(p, { tip: { 'limites.capital_pct': 'Percentual máximo das despesas de capital sobre o valor do financiador. Deixe em branco se o contrato não limitar.', 'limites.opadm_pct': 'Percentual máximo das despesas operacionais e administrativas sobre o valor do financiador. Deixe em branco se o contrato não limitar.', 'limites.comprov_min_pct': 'Percentual mínimo do valor liberado que precisa estar comprovado para liberar a parcela seguinte.', 'limites.contra_min_pct': 'Percentual mínimo de contrapartida sobre o valor total do projeto, na prestação final.' }[p] })).join(''), 'c4')}`;
}
const colD = [['data', 'Data', 'date', 118], ['fornecedor', 'Fornecedor', 'text', 180], ['rubrica', 'Rubrica', 'rub', 190], ['fonte', 'Fonte', 'fon', 112], ['valor', 'Valor', 'money', 118], ['doc_tipo', 'Documento', 'doc', 150], ['doc_num', 'Nº', 'text', 80], ['pgto_data', 'Pagamento', 'date', 118], ['doc_cnpj', 'CNPJ ou CPF', 'text', 150], ['descricao', 'Descrição', 'text', 200]];
function linhaDesp(x, i) {
  const r = cur(), fin = FIN(); const ok = despOk(r, x);
  const cel = ([k, , t]) => {
    const v = x[k] ?? '', b = `data-t="des" data-i="${i}" data-c="${k}"`;
    if (t === 'date') return `<input type="date" ${b} value="${esc(v)}"${k === 'pgto_data' && x.pgto_ref ? ` data-tip="${esc('Conciliado: ' + x.pgto_ref)}"` : ''}>`;
    if (t === 'rub') { const ex = r.rubricas.some(q => q.nome.trim() === (v || '').trim()); return `<select ${b}><option value="">Escolher</option>${r.rubricas.filter(q => q.nome.trim()).map(q => `<option ${q.nome.trim() === (v || '').trim() ? 'selected' : ''}>${esc(q.nome.trim())}</option>`).join('')}${v && !ex ? `<option selected>${esc(v)}</option>` : ''}</select>` }
    if (t === 'fon') return `<select ${b}><option value="">Escolher</option>${[fin, 'Contrapartida'].map(f => `<option ${v === f ? 'selected' : ''}>${esc(f)}</option>`).join('')}</select>`;
    if (t === 'doc') return `<select ${b}><option value="">Escolher</option>${PRC.docTipos.map(f => `<option ${v === f ? 'selected' : ''}>${esc(f)}</option>`).join('')}${v && !PRC.docTipos.includes(v) ? `<option selected>${esc(v)}</option>` : ''}</select>`;
    if (t === 'money') return `<input ${b} data-m="1" inputmode="decimal" class="n" value="${esc(v)}" placeholder="0,00">`;
    return `<input ${b} value="${esc(v)}">`;
  };
  return `<tr data-row="${i}"><td class="st"><span class="dot2 ${ok ? 'ok' : 'pd'}" data-tip="${ok ? 'Completa' : 'Faltam dados obrigatórios: data, rubrica, fonte e valor.'}"></span></td>${colD.map(c => `<td>${cel(c)}</td>`).join('')}<td><button class="x" data-rmdes="${i}" aria-label="Remover despesa ${i + 1}">${ico('trash')}</button></td></tr>`;
}
function resumoDesp() {
  const r = cur(), C = calc(r);
  return `<div class="scroll2"><table class="t"><thead><tr><th>Rubrica</th><th class="n">Aprovado</th><th class="n">Executado</th><th class="n">Saldo</th><th></th></tr></thead><tbody>${C.linhas.map(l => { const ex = l.exec_fin - l.aprov_fin > 0.005; return `<tr><td>${esc(l.nome)}</td><td class="n">${brl(l.aprov_fin)}</td><td class="n">${brl(l.exec_fin)}</td><td class="n">${brl(l.saldo_fin)}</td><td>${ex ? '<span class="tag-s wn">Excede</span>' : ''}</td></tr>` }).join('')}
  <tr><td><b>Total</b></td><td class="n"><b>${brl(C.tot.aprov_fin)}</b></td><td class="n"><b>${brl(C.tot.exec_fin)}</b></td><td class="n"><b>${brl(C.tot.saldo_fin)}</b></td><td></td></tr></tbody></table></div>`;
}
let pasteAberto = false;
function viewDe() {
  const r = cur(), C = calc(r);
  const linhas = r.despesas.map(linhaDesp).join('');
  return `<h2>Despesas${tip(SECS[4].tip)}</h2>
  <div class="acs" style="margin:0 0 14px"><button class="btn sm" id="b_adddes">${ico('plus')}Adicionar despesa</button><button class="btn ghost sm" id="b_paste">${ico('table')}Colar do Excel</button>
    <label class="btn ghost sm">${ico('folder')}Importar arquivo<input type="file" id="f_des" accept=".xlsx,.xlsm,.csv" hidden></label><button class="btn ghost sm" id="b_csv" data-tip="Baixa uma planilha CSV com as colunas que o importador reconhece.">${ico('dl')}Modelo de colunas</button>
    <span class="grow"></span><span class="saved"><b id="d_n">${r.despesas.length}</b> lançamento(s), <b id="d_t">${brl(C.lancado)}</b></span></div>
  <div class="${pasteAberto ? '' : 'hide'}" id="paste_box"><div class="f"><label for="paste"><span>Cole as linhas copiadas do Excel, com o cabeçalho</span>${tip('Colunas reconhecidas: Data, Rubrica, Fonte, Fornecedor, CNPJ ou CPF, Tipo de documento, Nº do documento, Descrição, Valor e Data de pagamento. A ordem não importa.')}</label><div class="ip"><textarea id="paste" rows="5"></textarea></div></div>
    <div class="acs"><button class="btn sm" id="b_pasteok">Importar linhas</button><button class="btn ghost sm" id="b_pastex">Cancelar</button><span class="saved" id="m_paste"></span></div></div>
  ${r.despesas.length ? `<div class="scroll2 dt"><table class="et"><thead><tr><th></th>${colD.map(c => `<th${c[2] === 'money' ? ' class="n"' : ''} style="min-width:${c[3]}px">${c[1]}</th>`).join('')}<th></th></tr></thead><tbody id="d_body">${linhas}</tbody></table></div>`
    : `<div class="vazio">Nenhuma despesa lançada. Leia notas fiscais em Documentos de apoio, cole do Excel ou adicione uma linha.</div>`}
  <div class="blk" style="margin-top:24px"><h3>Execução por rubrica${tip('Soma das despesas lançadas com recursos do financiador, comparada ao orçamento aprovado.')}</h3><div id="d_res">${resumoDesp()}</div></div>`;
}
function viewSd() {
  const r = cur(), C = calc(r);
  return `<h2>Saldo e rendimentos${tip(SECS[5].tip)}</h2>
  ${blk('Aplicação financeira', fld('saldo.rend') + fld('saldo.rend_usado') + fld('saldo.saldo_conta'), 'c3')}
  ${blk('Devolução ao financiador', fld('saldo.devolvido') + fld('saldo.devolucao_data') + (r.ident.tipo === 'Final' ? calcF('Saldo a devolver calculado', brl(C.a_devolver)) : calcF('Saldo a comprovar do liberado', brl(C.saldo_comprovar))), 'c3')}`;
}
function viewAn() {
  const r = cur();
  return `<h2>Checklist de entrega${tip(SECS[6].tip)}</h2><ul class="vl chk2">${r.anexos.map((a, i) => `<li><label><input type="checkbox" data-an="${i}" ${a.ok ? 'checked' : ''}><span class="t">${esc(a.nome)}</span></label><button class="x" data-rman="${i}" aria-label="Remover item">${ico('trash')}</button></li>`).join('')}</ul>
  <div class="acs"><div class="ip" style="flex:1;min-width:260px"><input id="an_novo" placeholder="Adicionar documento à lista" aria-label="Novo documento"></div><button class="btn ghost sm" id="b_anadd">${ico('plus')}Adicionar</button></div>`;
}
function viewRv() {
  const r = cur(), R = revisao, C = calc(r), res = R && R.res ? R.res : null; const fin = FIN(); const bloq = R ? R.erros.length : 0;
  const lin = (res ? res.linhas : C.linhas);
  const tot = res ? res.tot : C.tot, pc = res ? res.pct_comprov : C.pct_comprov;
  return `<h2>Revisão e geração${tip(SECS[7].tip)}</h2>
  <div class="kv" style="grid-template-columns:repeat(4,1fr)"><div><small>Executado, ${esc(fin)}</small><span>${brl(tot.exec_fin)}</span></div><div><small>Contrapartida executada</small><span>${brl(tot.exec_cp)}</span></div><div><small>Comprovado do liberado</small><span>${pc == null ? 'sem liberado' : pctf(pc)}</span></div><div><small>${r.ident.tipo === 'Final' ? 'Saldo a devolver' : 'Saldo a comprovar'}</small><span>${brl(r.ident.tipo === 'Final' ? (res ? res.a_devolver : C.a_devolver) : (res ? res.saldo_comprovar : C.saldo_comprovar))}</span></div></div>
  <div class="scroll2"><table class="t"><thead><tr><th>Rubrica</th><th class="n">Aprovado</th><th class="n">Executado</th><th class="n">Saldo</th><th class="n">Execução</th></tr></thead><tbody>${lin.map(l => `<tr><td>${esc(l.nome)}</td><td class="n">${brl(l.aprov_fin)}</td><td class="n">${brl(l.exec_fin)}</td><td class="n">${brl(l.saldo_fin)}</td><td class="n">${l.pct == null ? '' : pctf(l.pct)}</td></tr>`).join('')}</tbody></table></div>
  ${R && R.erros.length ? `<div class="al c"><b>Corrija antes de gerar</b><br>${R.erros.map(esc).join('<br>')}</div>` : ''}
  ${R && R.avisos.length ? `<div class="al"><b>Avisos</b><br>${R.avisos.map(esc).join('<br>')}</div>` : ''}
  ${R && !R.erros.length && !R.avisos.length ? '<div class="al ok">Sem erros ou avisos.</div>' : ''}
  ${!ready ? '<div class="al">Aguardando o motor iniciar para conferir.</div>' : ''}
  <div class="big"><button class="btn ok" id="b_xlsx" ${!ready || bloq || !R ? 'disabled' : ''}>${ico('dl')}Gerar planilha</button><button class="btn ok" id="b_docx" ${!ready || bloq || !R ? 'disabled' : ''}>${ico('word')}Gerar relatório técnico</button>
    <button class="btn ghost" id="b_conf" ${!ready ? 'disabled' : ''}>${ico('sync')}Conferir de novo</button></div><div id="m_gen" class="msg"></div>`;
}
const VIEWS = { dc: viewDc, id: viewId, ex: viewEx, or: viewOr, de: viewDe, sd: viewSd, an: viewAn, rv: viewRv };

/* ---------- estrutura da página ---------- */
function side() {
  const st = SECS.map(s => ({ s, st: stat(s) })), n = st.filter(x => x.st.ok).length;
  $('#side').innerHTML = st.map(({ s, st }) => `<button data-s="${s.id}" class="${s.id === secAtual ? 'on ' : ''}${st.ok ? 'ok' : st.parte ? 'part' : ''}"><span class="dot">${st.ok ? ico('check') : ''}</span><span class="tt">${s.nome}<small>${st.txt}</small></span></button>`).join('') +
    `<div class="prog">${n} de ${SECS.length} etapas<span class="bar-v"><i style="width:${Math.round(n / SECS.length * 100)}%"></i></span></div>`;
  $('#side').querySelectorAll('button').forEach(b => b.onclick = () => go(b.dataset.s));
  window.UI && UI.slide($('#side'));
}
function segSet(el, itens, val) { // reaproveita os botões para o indicador deslizar entre as opções
  const chave = itens.map(x => x[0] + x[1]).join('|');
  if (el.dataset.k !== chave) { el.innerHTML = itens.map(([v, t]) => `<button type="button" role="radio" data-v="${esc(v)}">${esc(t)}</button>`).join(''); el.dataset.k = chave; const i = el.querySelector(':scope > .ind'); if (i) i.remove() }
  el.querySelectorAll('button').forEach(b => { const on = b.dataset.v === String(val); b.classList.toggle('on', on); b.setAttribute('aria-checked', on) });
  window.UI && UI.seg(el);
}
function ctx() {
  const r = cur(), m = MOD(r.mod);
  segSet($('#sg_f'), [['Finep', 'Finep'], ['BNDES', 'BNDES']], m.financiador);
  segSet($('#sg_r'), [['0', m.financiador === 'Finep' ? 'Subvenção' : 'Não reembolsável'], ['1', 'Reembolsável']], m.reemb ? 1 : 0);
  segSet($('#sg_t'), PRC.tipos.map(t => [t, t]), r.ident.tipo || '');
  $('#ctx_tip').innerHTML = tip(m.tip);
}
function topo() {
  const r = cur(), m = MOD(r.mod);
  $('#h_mod').textContent = 'Prestação de contas'; $('#p_mod').textContent = m.curto; document.title = 'Prestação de contas, ' + m.curto + ', FI Doc Flow';
  $('#sel').innerHTML = db.itens.map(x => `<option value="${x.id}" ${x.id === db.atual ? 'selected' : ''}>${esc(nomeDe(x))}</option>`).join('');
  ctx();
}
function navHtml() { const i = SECS.findIndex(s => s.id === secAtual), a = SECS[i - 1], b = SECS[i + 1];
  return `<div class="nav2"><div>${a ? `<button class="btn ghost" data-s="${a.id}">Voltar: ${a.nome}</button>` : ''}</div><div>${b ? `<button class="btn" data-s="${b.id}">Continuar: ${b.nome}</button>` : ''}</div></div>` }
function render(manter) {
  if (!cur()) return;
  const y = window.scrollY, foco = document.activeElement && document.activeElement.id, ss = document.activeElement && document.activeElement.selectionStart;
  $('#pane').innerHTML = VIEWS[secAtual]() + navHtml(); topo(); side();
  $('#pane').querySelectorAll('[data-s]').forEach(b => b.onclick = () => go(b.dataset.s));
  if (manter) { const el = foco && document.getElementById(foco); if (el) { el.focus(); try { if (ss != null) el.setSelectionRange(ss, ss) } catch (e) { } } window.scrollTo(0, y) }
}
async function go(id) { secAtual = id; render(); window.scrollTo({ top: 0 }); if (id === 'rv') await conferir() }
async function conferir() { if (!ready) return; const o = await call({ t: 'prc_conferir', json: JSON.stringify(payload()) }); if (o.ok) { revisao = o; if (secAtual === 'rv') render(true); side() } }
const payload = () => { const { docs, pagamentos, upd, ...r } = cur(); return r };

/* ---------- eventos (delegados) ---------- */
function live() { // atualiza só o que depende dos números, sem refazer a tela e sem perder o foco
  const r = cur(), C = calc(r);
  const f = $('#o_f'); if (f) { f.textContent = brl(C.tot.aprov_fin); $('#o_c').textContent = brl(C.tot.aprov_cp) }
  const n = $('#d_n'); if (n) { n.textContent = r.despesas.length; $('#d_t').textContent = brl(C.lancado); $('#d_res').innerHTML = resumoDesp() }
  document.querySelectorAll('[data-calc="Saldo a devolver calculado"]').forEach(i => { i.value = brl(C.a_devolver) });
  document.querySelectorAll('[data-calc="Saldo a comprovar do liberado"]').forEach(i => { i.value = brl(C.saldo_comprovar) });
  side();
}
const P = $('#pane');
P.addEventListener('input', e => {
  const el = e.target, r = cur();
  if (el.dataset.p) {
    let v = el.type === 'radio' ? el.value : el.value; const p = el.dataset.p, f = FLD[p];
    if (f && f.t === 'cnpj') { const d = cnpjDig(v).slice(0, 14); v = d.length === 14 ? cnpjFmt(d) : d; if (v !== el.value) el.value = v }
    set(r, p, v); revisao = null; persist(); live(); if (p === 'ident.empresa' || p === 'ident.contrato') topo();
  } else if (el.dataset.t) {
    const i = +el.dataset.i, c = el.dataset.c, t = el.dataset.t, arr = t === 'des' ? r.despesas : t === 'rub' ? r.rubricas : r.atividades; arr[i][c] = el.value; revisao = null; persist();
    if (t === 'des') { const tr = el.closest('tr'); if (tr) { const d = tr.querySelector('.dot2'); const ok = despOk(r, arr[i]); d.className = 'dot2 ' + (ok ? 'ok' : 'pd'); d.setAttribute('data-tip', ok ? 'Completa' : 'Faltam dados obrigatórios: data, rubrica, fonte e valor.') } }
    if (t === 'rub' && c === 'nome') { /* a lista de rubricas das despesas é atualizada ao sair do campo */ }
    live();
  } else if (el.dataset.an != null) { r.anexos[+el.dataset.an].ok = el.checked; persist(); side() }
  else if (el.dataset.pad) { r.padrao[el.dataset.pad] = el.value; persist() }
  else if (el.id === 'an_novo') { }
});
P.addEventListener('change', e => {
  const el = e.target, r = cur();
  if (el.dataset.p && el.type === 'radio') { revisao = null; persist(); render(true) }
  else if (el.dataset.p && FLD[el.dataset.p]) { const p = el.dataset.p; const msg = chk(p, get(r, p)); const f = el.closest('.f'); if (f) { f.classList.toggle('bad', !!msg); let er = f.querySelector('.err'); if (msg) { if (!er) { er = document.createElement('div'); er.className = 'err'; f.appendChild(er) } er.textContent = msg } else if (er) er.remove() } if (p === 'ident.inicio' || p === 'ident.fim') render(true) }
  else if (el.dataset.t === 'des' && ['rubrica', 'fonte', 'doc_tipo'].includes(el.dataset.c)) { live() }
  else if (el.dataset.tipo) { const id = el.dataset.tipo; if (el.value && bufs[id]) { const e0 = erros[id]; delete erros[id]; lendo++; render(true); processar(id, bufs[id].buf.slice(0), bufs[id].nome, el.value, JSON.stringify({ inicio: r.ident.inicio, fim: r.ident.fim })).then(() => { lendo--; persist(); render(true) }) } }
  else if (el.id === 'f_docs') { lerDocs([...el.files]); el.value = '' }
  else if (el.id === 'f_des') { const f = el.files[0]; el.value = ''; if (f) lerDocs([f], 'despesas') }
});
P.addEventListener('focusout', e => {
  const el = e.target, r = cur();
  if (el.dataset.m || (el.dataset.p && FLD[el.dataset.p] && FLD[el.dataset.p].t === 'money')) {
    const n = parseNum(el.value); if (n != null && !isNaN(n) && el.value.trim() !== '') { el.value = fmt2(n); if (el.dataset.p) set(r, el.dataset.p, el.value); else { const arr = el.dataset.t === 'des' ? r.despesas : r.rubricas; arr[+el.dataset.i][el.dataset.c] = el.value } persist() }
  }
  if (el.dataset.t === 'rub' && el.dataset.c === 'nome' && secAtual === 'or') { /* nomes novos aparecem nas despesas na próxima abertura */ }
});
P.addEventListener('click', async e => {
  const b = e.target.closest('button, label'); if (!b) return; const r = cur();
  const q = a => b.dataset[a] != null;
  if (q('rmdes')) { r.despesas.splice(+b.dataset.rmdes, 1); persist(); revisao = null; render(true) }
  else if (q('rmrub')) { r.rubricas.splice(+b.dataset.rmrub, 1); persist(); revisao = null; render(true) }
  else if (q('rmati')) { r.atividades.splice(+b.dataset.rmati, 1); persist(); revisao = null; render(true) }
  else if (q('rman')) { r.anexos.splice(+b.dataset.rman, 1); persist(); render(true) }
  else if (q('rmdoc')) { const d = r.docs.find(x => x.id === b.dataset.rmdoc); r.docs = r.docs.filter(x => x.id !== d.id); r.despesas = r.despesas.filter(x => x.origem !== d.nome); r.pagamentos = r.pagamentos.filter(x => x.arquivo !== d.nome); delete bufs[d.id]; revisao = null; persist(); render(true) }
  else if (q('rmerr')) { delete erros[b.dataset.rmerr]; delete bufs[b.dataset.rmerr]; render(true) }
  else if (q('sug')) { const [id, i] = b.dataset.sug.split(':'), d = r.docs.find(x => x.id === id), s = d.sugestoes[+i]; setPath(r, s.campo, s.valor); s.aplicado = true; revisao = null; persist(); render(true) }
  else if (q('ac')) { const [id, i] = b.dataset.ac.split(':'), d = r.docs.find(x => x.id === id); aplicarAcao(d, +i); revisao = null; persist(); render(true); window.UI && UI.toast('Dados aplicados.') }
  else if (b.id === 'b_adddes') { r.despesas.push({ data: '', rubrica: r.padrao.rubrica || '', fonte: r.padrao.fonte || FIN(), fornecedor: '', doc_cnpj: '', doc_tipo: '', doc_num: '', descricao: '', valor: '', pgto_data: '' }); persist(); render(true); const rows = document.querySelectorAll('#d_body tr'); const last = rows[rows.length - 1]; if (last) { last.scrollIntoView({ block: 'center' }); last.querySelector('input').focus() } }
  else if (b.id === 'b_addrub') { r.rubricas.push({ nome: '', grupo: 'custeio', fin: '', cp: '' }); persist(); render(true) }
  else if (b.id === 'b_rubpad') { r.rubricas = MOD(r.mod).rubricas.map(([nome, grupo]) => ({ nome, grupo, fin: '', cp: '' })); persist(); render(true) }
  else if (b.id === 'b_addati') { r.atividades.push({ atividade: '', inicio: '', fim: '', progresso: '', resultado: '', justificativa: '' }); persist(); render(true) }
  else if (b.id === 'b_cron') { try { const c = JSON.parse(localStorage.getItem('fi_cron_v1')); r.atividades = c.atividades.filter(a => (a.atividade || '').trim()).map(a => ({ atividade: a.atividade, inicio: a.inicio || '', fim: a.fim || '', progresso: a.progresso || '', resultado: a.resultado || '', justificativa: a.justificativa || '' })); persist(); render(true); window.UI && UI.toast('Atividades importadas do Cronograma técnico.') } catch (e) { } }
  else if (b.id === 'b_anadd') { const i = $('#an_novo'); if (i.value.trim()) { r.anexos.push({ nome: i.value.trim(), ok: false }); persist(); render(true) } }
  else if (b.id === 'b_paste') { pasteAberto = true; render(true); $('#paste').focus() }
  else if (b.id === 'b_pastex') { pasteAberto = false; render(true) }
  else if (b.id === 'b_pasteok') { const t = $('#paste').value; if (!t.trim()) return; if (!ready) { $('#m_paste').textContent = 'Aguarde o motor iniciar.'; return } pasteAberto = false; const f = new File([t], 'Colado ' + (cur().docs.filter(d => /^Colado/.test(d.nome)).length + 1) + '.csv', { type: 'text/csv' }); await lerDocs([f], 'despesas') }
  else if (b.id === 'b_csv') { const cab = ['Data', 'Rubrica', 'Fonte', 'Fornecedor', 'CNPJ ou CPF', 'Tipo de documento', 'Nº do documento', 'Descrição', 'Valor', 'Data de pagamento'].join(';'); save('﻿' + cab + '\n', 'Modelo_despesas.csv', 'text/csv') }
  else if (b.id === 'b_conc') await conciliar();
  else if (b.id === 'b_conf') await conferir();
  else if (b.id === 'b_xlsx') await gerar('prc_xlsx', 'xlsx', 'Prestacao_', '.xlsx');
  else if (b.id === 'b_docx') await gerar('prc_docx', 'docx', 'Relatorio_tecnico_', '.docx');
  else if (b.id === 'drop' || b.closest('#drop')) { }
});
P.addEventListener('dragover', e => { const d = e.target.closest('#drop'); if (d) { e.preventDefault(); d.classList.add('over') } });
P.addEventListener('dragleave', e => { const d = e.target.closest('#drop'); if (d) d.classList.remove('over') });
P.addEventListener('drop', e => { const d = e.target.closest('#drop'); if (d) { e.preventDefault(); d.classList.remove('over'); lerDocs([...e.dataTransfer.files]) } });
P.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'an_novo') { e.preventDefault(); $('#b_anadd').click() } if ((e.key === 'Enter' || e.key === ' ') && e.target.id === 'drop') { e.preventDefault(); $('#f_docs').click() } });

async function gerar(tipo, k, prefixo, ext) {
  const m = $('#m_gen'); m.textContent = 'Gerando…'; m.className = 'msg'; const r = cur();
  const o = await call({ t: tipo, json: JSON.stringify(payload()) });
  if (!o.ok) { m.textContent = o.erro + (o.erros ? ' ' + o.erros.join(' ') : ''); m.className = 'msg err'; console.error(o.detalhe); window.UI && UI.toast(o.erro, 'er'); return }
  const nome = prefixo + MOD(r.mod).financiador + '_' + ((r.ident.contrato || 'contrato').replace(/[^\w.-]+/g, '_')) + '_' + (r.ident.tipo || '') + ext;
  save(o[k], nome, MIME[k]); m.className = 'msg okm'; m.innerHTML = ico('check') + esc(nome + ' gerado.');
}

/* ---------- troca de financiador e modalidade na própria tela ---------- */
function trocarMod(id) {
  const r = cur(), velho = MOD(r.mod), m = MOD(id); if (!m || id === r.mod) return;
  const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  Object.keys(m.limites).forEach(k => { if (String(r.limites[k] ?? '') === String(velho.limites[k] ?? '')) r.limites[k] = m.limites[k] });
  const rubOk = !r.despesas.length && igual(r.rubricas.map(x => [x.nome, x.grupo, x.fin, x.cp]), velho.rubricas.map(([n, g]) => [n, g, '', '']));
  if (rubOk) r.rubricas = m.rubricas.map(([nome, grupo]) => ({ nome, grupo, fin: '', cp: '' }));
  const anOk = igual(r.anexos.map(x => [x.nome, x.ok]), velho.anexos.map(n => [n, false]));
  if (anOk) r.anexos = m.anexos.map(nome => ({ nome, ok: false }));
  if (velho.financiador !== m.financiador) { r.despesas.forEach(d => { if (d.fonte === velho.financiador) d.fonte = m.financiador }); if (r.padrao.fonte === velho.financiador) r.padrao.fonte = m.financiador }
  r.mod = id; r.meta = { nome: m.nome, financiador: m.financiador, reemb: m.reemb }; revisao = null; persist(); render(true);
  window.UI && UI.toast(m.curto + (rubOk && anOk ? '. Rubricas, limites e checklist atualizados.' : '. Rubricas e checklist que você editou foram mantidos.'));
}
$('#ctx').addEventListener('click', e => {
  const b = e.target.closest('button[data-v]'); if (!b || !cur()) return; const r = cur(), m = MOD(r.mod), g = b.parentElement.id;
  if (g === 'sg_f') trocarMod(modDe(b.dataset.v, m.reemb));
  else if (g === 'sg_r') trocarMod(modDe(m.financiador, b.dataset.v === '1'));
  else if (g === 'sg_t') { r.ident.tipo = b.dataset.v; revisao = null; persist(); render(true) }
});

/* ---------- barra superior ---------- */
$('#sel').onchange = e => { db.atual = e.target.value; secAtual = 'dc'; revisao = null; Object.keys(erros).forEach(k => delete erros[k]); history.replaceState(null, '', location.pathname + '?id=' + db.atual); persist(); render() };
let delArmado = false;
$('#b_del').onclick = e => { const b = e.currentTarget; if (!delArmado) { delArmado = true; b.lastChild.textContent = 'Confirmar exclusão'; setTimeout(() => { delArmado = false; b.lastChild.textContent = 'Excluir' }, 4000); return }
  delArmado = false; b.lastChild.textContent = 'Excluir'; db.itens = db.itens.filter(r => r.id !== db.atual); db.atual = db.itens.length ? db.itens[0].id : null; revisao = null;
  try { localStorage.setItem(KEY, JSON.stringify(db)) } catch (x) { } if (db.atual) render(); else wzAbrir() };

/* ---------- assistente de início ---------- */
const WZ = { i: 0, e: {}, dir: 1 };
const WZ_P = [
  { k: 'fin', t: 'Qual é o financiador?', op: () => [['Finep', 'Finep', 'Financiadora de Estudos e Projetos'], ['BNDES', 'BNDES', 'Banco Nacional de Desenvolvimento Econômico e Social']] },
  { k: 'reemb', t: 'Qual é a modalidade?', op: e => [['0', e.fin === 'BNDES' ? 'Não reembolsável' : 'Subvenção', 'Recurso sem devolução'], ['1', 'Reembolsável', 'Financiamento com devolução']] },
  { k: 'tipo', t: 'Qual é o tipo de prestação?', op: () => [['Parcial', 'Parcial', 'Acompanha cada liberação'], ['Final', 'Final', 'Encerra o projeto']] },
];
function wzAbrir() {
  WZ.i = 0; WZ.e = {}; WZ.dir = 1; const w = $('#wz'); w.classList.remove('hide', 'fim', 'out'); wzDesenhar(true); requestAnimationFrame(() => requestAnimationFrame(() => w.classList.add('in')));
  document.body.style.overflow = 'hidden';
}
function wzDesenhar(foco) {
  const p = WZ_P[WZ.i], ops = p.op(WZ.e), sel = WZ.e[p.k], ultimo = WZ.i === WZ_P.length - 1, pct = Math.round(((WZ.i + (sel != null ? 1 : .25)) / WZ_P.length) * 100);
  $('#wz').innerHTML = `<div class="wt"><button class="x" type="button" id="wz_x" aria-label="Fechar">${ico('x')}</button><div class="trk" role="progressbar" aria-valuemin="0" aria-valuemax="${WZ_P.length}" aria-valuenow="${WZ.i}"><i style="--p:${pct}%"></i></div></div>
  <div class="wb"><div class="ws ${WZ.dir < 0 ? 'back' : ''}"><h2>${p.t}</h2><div class="ops" role="radiogroup" aria-label="${esc(p.t)}">${ops.map(([v, t, d], i) => `<button type="button" class="op ${sel === v ? 'sel' : ''}" role="radio" aria-checked="${sel === v}" data-v="${esc(v)}"><kbd>${i + 1}</kbd><b>${esc(t)}</b><small>${esc(d)}</small></button>`).join('')}</div></div></div>
  <div class="wf"><div>${WZ.i ? '<button class="btn ghost" type="button" id="wz_b">Voltar</button>' : '<span></span>'}<button class="btn" type="button" id="wz_n" ${sel == null ? 'disabled' : ''}>${ultimo ? 'Criar prestação' : 'Continuar'}</button></div></div>`;
  if (foco) { const o = $('#wz .op.sel') || $('#wz .op'); o && o.focus({ preventScroll: true }) }
}
function wzEscolher(v) { const p = WZ_P[WZ.i]; WZ.e[p.k] = v; const antes = $('#wz .ws'); WZ.dir = 1;
  $('#wz').querySelectorAll('.op').forEach(o => { const on = o.dataset.v === v; o.classList.toggle('sel', on); o.setAttribute('aria-checked', on) });
  $('#wz_n').disabled = false; $('#wz .trk i').style.setProperty('--p', Math.round(((WZ.i + 1) / WZ_P.length) * 100) + '%'); $('#wz_n').focus({ preventScroll: true }) }
function wzAvancar() {
  const p = WZ_P[WZ.i]; if (WZ.e[p.k] == null) return;
  if (WZ.i < WZ_P.length - 1) { WZ.i++; WZ.dir = 1; wzDesenhar(true); return }
  const m = modDe(WZ.e.fin, WZ.e.reemb === '1'), n = novo(m); n.ident.tipo = WZ.e.tipo; db.itens.push(n); db.atual = n.id; secAtual = 'dc'; revisao = null;
  try { localStorage.setItem(KEY, JSON.stringify(db)) } catch (x) { } history.replaceState(null, '', location.pathname + '?id=' + n.id); render();
  const w = $('#wz'); w.classList.add('fim'); const M = MOD(m);
  w.innerHTML = `<div class="wb"><div class="dn"><div class="ck"><svg viewBox="0 0 64 64"><path d="M14 33l12 12 24-26"/></svg></div><h2>Prestação criada</h2><div class="chs"><span>${esc(M.financiador)}</span><span>${esc(WZ.e.reemb === '1' ? 'Reembolsável' : M.financiador === 'BNDES' ? 'Não reembolsável' : 'Subvenção')}</span><span>${esc(WZ.e.tipo)}</span></div><button class="btn" type="button" id="wz_go" style="margin-top:14px">Preencher agora</button></div></div>`;
  $('#wz_go').focus({ preventScroll: true }); setTimeout(() => wzFechar(true), 1700);
}
function wzFechar(ok) {
  const w = $('#wz'); if (w.classList.contains('hide')) return;
  if (!ok && !cur()) { location.href = 'docflow.html'; return }
  w.classList.add('out'); w.classList.remove('in'); document.body.style.overflow = '';
  setTimeout(() => { w.classList.add('hide'); w.classList.remove('out', 'fim'); w.innerHTML = '' }, 520);
  if (QS.get('novo')) history.replaceState(null, '', location.pathname + (cur() ? '?id=' + db.atual : ''));
}
$('#b_new').onclick = () => wzAbrir();
$('#wz').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.classList.contains('op')) wzEscolher(b.dataset.v); else if (b.id === 'wz_n') wzAvancar(); else if (b.id === 'wz_b') { WZ.i--; WZ.dir = -1; wzDesenhar(true) } else if (b.id === 'wz_x') wzFechar(false); else if (b.id === 'wz_go') wzFechar(true);
});
document.addEventListener('keydown', e => {
  const w = $('#wz'); if (w.classList.contains('hide') || w.classList.contains('fim')) return;
  if (e.key === 'Escape') { e.preventDefault(); wzFechar(false) }
  else if (/^[1-9]$/.test(e.key) && !e.metaKey && !e.ctrlKey) { const o = w.querySelectorAll('.op')[+e.key - 1]; if (o) { e.preventDefault(); wzEscolher(o.dataset.v) } }
  else if (e.key === 'Enter' && !e.target.closest('.op')) { const n = $('#wz_n'); if (n && !n.disabled) { e.preventDefault(); wzAvancar() } }
  else if (e.key === 'Tab') { const f = [...w.querySelectorAll('button:not([disabled])')]; if (!f.length) return; const i = f.indexOf(document.activeElement); if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus() } else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus() } }
}, true);
render();
if (!cur() || querNovo) wzAbrir();
