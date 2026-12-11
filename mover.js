const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const ico = n => `<svg><use href="#i-${n}"/></svg>`;
const tip = t => `<button type="button" class="tp" aria-label="Mais informações" data-tip="${esc(t)}">${ico('info')}</button>`;
const MIME = { xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', zip: 'application/zip' };
const KEY = 'fi_mover_v2';

/* ---------- motor (worker) ---------- */
let ready = false;
let worker = null;
function semMotor(motivo) { ready = false; const b = $('#boot'); if (!b) return; b.classList.remove('wait'); b.classList.add('off');
  b.innerHTML = '<span>Motor indisponível</span>'; b.setAttribute('data-tip', location.protocol === 'file:' ? 'Abra o site pelo endereço publicado no GitHub Pages. Abrindo o arquivo direto do computador, o motor não inicia.' : (motivo || 'Não foi possível iniciar o motor. Verifique a internet e recarregue a página.')); b.tabIndex = 0 }
try { worker = new Worker('worker.js'); worker.onerror = () => semMotor() } catch (e) { semMotor() }
let seq = 0; const pend = {};
const call = (msg, xfer = []) => new Promise(res => { const id = ++seq; if (!worker) return res({ ok: false, erro: 'Motor indisponível' }); pend[id] = res; worker.postMessage({ ...msg, id }, xfer) });
if (worker) worker.onmessage = ev => {
  const m = ev.data;
  if (m.t === 'status') {
    if (m.m === 'Pronto.') { ready = true; $('#boot').classList.remove('wait'); $('#boot').innerHTML = ico('check') + 'Motor pronto'; render() }
    else if (!ready) { $('#boot span').textContent = m.m; window.UI && UI.prog(m.p) }
  } else if (m.t === 'fatal') { semMotor('Falha ao iniciar o motor: ' + m.m + '. Verifique a internet e recarregue.') }
  else if (m.t === 'done') { pend[m.id](m.out); delete pend[m.id] }
};
const save = (buf, nome, type) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([buf], { type })); a.download = nome; document.body.appendChild(a); a.click(); a.remove(); window.UI && UI.toast(nome + ' baixado.'); setTimeout(() => URL.revokeObjectURL(a.href), 4000) };

/* ---------- estado e rascunhos ---------- */
const novo = () => ({ id: 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), valores: {}, unidades: [{ loc: '', atv: '' }] });
let db = { atual: null, itens: [] };
try { const j = localStorage.getItem(KEY); if (j) db = JSON.parse(j) } catch (e) { }
if (!db.itens || !db.itens.length) { const n = novo(); db = { atual: n.id, itens: [n] } }
if (!db.itens.find(r => r.id === db.atual)) db.atual = db.itens[0].id;
const cur = () => db.itens.find(r => r.id === db.atual);
const QS = new URLSearchParams(location.search);
if (QS.get('id') && db.itens.find(r => r.id === QS.get('id'))) db.atual = QS.get('id');
if (QS.get('novo') === '1') { const vazio = !Object.values(cur().valores).some(v => String(v || '').trim()); if (!vazio) { const n = novo(); db.itens.push(n); db.atual = n.id } history.replaceState(null, '', location.pathname + '?id=' + db.atual) }
let tSave; const persist = () => { const c = cur(); if (c) c.upd = Date.now(); clearTimeout(tSave); tSave = setTimeout(() => { try { localStorage.setItem(KEY, JSON.stringify(db)); $('#saved').textContent = 'Rascunho salvo' } catch (e) { $('#saved').textContent = 'Não foi possível salvar o rascunho' } }, 350) };

/* ---------- números e validação (espelha as regras do template) ---------- */
const parseNum = v => {
  if (v == null) return null; if (typeof v === 'number') return v;
  let s = String(v).trim().replace(/R\$/g, '').replace(/\s/g, ''); if (!s) return null;
  if (/^-?\d{1,3}(\.\d{3})+(,\d+)?$/.test(s)) s = s.replace(/\./g, '').replace(',', '.');
  else if (s.includes(',')) s = s.replace(/\./g, '').replace(',', '.');
  else if (/^-?\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
  const n = Number(s); return isNaN(n) ? NaN : n;
};
const brl = n => n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const cnpjDig = v => String(v || '').replace(/\D/g, '');
const cnpjFmt = d => d.length === 14 ? `${d.slice(0, 2)}.${d.slice(2, 5)}.${d.slice(5, 8)}/${d.slice(8, 12)}-${d.slice(12)}` : d;
const cnpjOk = d => { if (d.length !== 14 || /^(\d)\1+$/.test(d)) return false; const dv = b => { const w = b.length === 12 ? [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] : [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]; const r = [...b].reduce((a, c, i) => a + +c * w[i], 0) % 11; return r < 2 ? '0' : String(11 - r) }; return d[12] === dv(d.slice(0, 12)) && d[13] === dv(d.slice(0, 12) + d[12]) };
function checar(key, raw) {
  const f = MVS.campos[key]; if (raw == null || String(raw).trim() === '') return '';
  const t = f.tipo, L = MVS.listas;
  if (t === 'cnpj') { const d = cnpjDig(raw); if (d.length !== 14) return 'O CNPJ precisa ter 14 dígitos.'; if (!cnpjOk(d)) return 'Os dígitos verificadores não conferem. Confira o número.'; return '' }
  if (t === 'text') { const s = String(raw).trim(); return s.length < 3 || s.length > 250 ? 'Use de 3 a 250 caracteres.' : '' }
  if (t === 'ano') return L.anos.includes(+raw) ? '' : 'O modelo aceita os anos ' + L.anos.join(', ') + '.';
  if (['money', 'int', 'dec10', 'dec250', 'pct'].includes(t)) {
    const n = parseNum(raw); if (isNaN(n)) return 'Informe um número.'; if (n < 0) return 'Não pode ser negativo.';
    if (t === 'int' && n !== Math.floor(n)) return 'Use número inteiro.'; if (t === 'dec10' && n > 10) return 'Informe de 0 a 10.'; if (t === 'dec250' && n > 250) return 'Informe de 0 a 250.';
    if (t === 'pct' && n > 100) return 'Informe de 0 a 100.'; if (t === 'pct' && n > 0 && n <= 1) return 'Parece uma fração. Informe de 0 a 100, por exemplo 85.'; return '';
  }
  if (t === 'uf') { const bad = String(raw).toUpperCase().split(/[,;\s/]+/).filter(x => x && !MVS.ufs.includes(x)); return bad.length ? 'UF não reconhecida: ' + bad.join(', ') + '.' : '' }
  return '';
}
const V = () => cur().valores;
const num = k => { const n = parseNum(V()[k]); return isNaN(n) || n == null ? 0 : n };
const cheio = k => V()[k] != null && String(V()[k]).trim() !== '';
const totais = () => ({
  cred: num('cred_pd') + num('cred_np') + num('cred_rel'), pd: num('pd_t1') + num('pd_t2') + num('pd_t3') + num('pd_t4'),
  af: [1, 2, 3, 4, 5, 6].reduce((a, i) => a + num('af' + i + '_v'), 0), exp: num('exp_sul') + num('exp_norte') + num('exp_eur') + num('exp_afr') + num('exp_asia'),
});
const verifs = () => MVS.checks.map(([nome, ks]) => ({ nome, ok: ks.every(cheio), ks }));

/* ---------- seções ---------- */
const SECS = [
  { id: 'id', tip: 'Um relatório por empresa, mesmo com mais de uma habilitação.', nome: 'Identificação', keys: ['cnpj', 'razao', 'ano'] },
  { id: 'cr', tip: 'Valores em reais. Quando não houver valor, informe 0.', nome: 'Créditos Mover', keys: ['cred_pd', 'cred_np', 'cred_rel', 'cred_apur', 'cred_util'] },
  { id: 'pd', tip: 'Informações referentes apenas aos projetos do Programa MOVER.', nome: 'P&D', keys: ['pd_t1', 'pd_t2', 'pd_t3', 'pd_t4', 'pi_inpi', 'pi_int', 'pi_sw', 'pi_di', 'ict_aut_n', 'ict_aut_v', 'univ_n', 'univ_v'] },
  { id: 'af', tip: 'Todos os investimentos da empresa em ativos fixos, não só os do Programa MOVER. Em mais de uma UF, separe por vírgula.', nome: 'Ativos fixos', keys: [1, 2, 3, 4, 5, 6].map(i => 'af' + i + '_v') },
  { id: 'de', tip: 'Valores monetários em reais. Quando não houver valor, informe 0.', nome: 'Desempenho', keys: ['rol', 'exp_sul', 'exp_norte', 'exp_eur', 'exp_afr', 'exp_asia', 'mercados', 'idm1', 'idm2', 'idm3', 'idm4', 'massa', 'emp_prod', 'emp_pd', 'emp_adm', 'taxa', 'iafie', 'itpa', 'tec', 'mtm'] },
  { id: 'rv', tip: 'Verificações da aba VALIDAÇÃO do template v3.1 (Portaria MDIC nº 68/2026). Pendências não bloqueiam a geração. O PDF assinado para o SEI continua sendo gerado pela empresa.', nome: 'Revisão e geração', keys: [] },
];
let secAtual = 'id', revisao = null, aberta = {};

function campo(key, o = {}) {
  const f = MVS.campos[key], t = f.tipo, v = V()[key] ?? '', err = checar(key, v), L = MVS.listas;
  const rot = o.rotulo || f.rotulo.replace(/ \((R\$|nº|quantidade|UF|área tecnológica|0 a \d+)\)$/i, '').replace(/ \(0 a 100\)$/, '');
  let ctl;
  const base = `data-k="${key}" id="c_${key}"`;
  if (t === 'money') ctl = `<span class="pre">R$</span><input ${base} inputmode="decimal" autocomplete="off" value="${esc(v)}" placeholder="0,00">`;
  else if (t === 'int') ctl = `<input ${base} inputmode="numeric" autocomplete="off" value="${esc(v)}" placeholder="0">`;
  else if (t === 'dec10' || t === 'dec250') ctl = `<input ${base} inputmode="decimal" autocomplete="off" value="${esc(v)}" placeholder="0,00">`;
  else if (t === 'pct') ctl = `<input ${base} inputmode="decimal" autocomplete="off" value="${esc(v)}" placeholder="0"><span class="suf">%</span>`;
  else if (t === 'ano') ctl = `<select ${base}><option value="">Selecione</option>${L.anos.map(a => `<option ${String(v) === String(a) ? 'selected' : ''}>${a}</option>`).join('')}</select>`;
  else if (t === 'iafie') ctl = `<select ${base}><option value="">Selecione</option>${L.iafie.map(a => `<option ${String(v) === String(a) ? 'selected' : ''}>${esc(a)}</option>`).join('')}</select>`;
  else if (t === 'tec' || t === 'mtm') ctl = `<select ${base}><option value="">Selecione</option>${L[t].map(a => `<option ${v === a ? 'selected' : ''} value="${esc(a)}">${esc(a.length > 90 ? a.slice(0, 88) + '…' : a)}</option>`).join('')}</select>`;
  else if (t === 'cnpj') ctl = `<input ${base} class="l" inputmode="numeric" autocomplete="off" value="${esc(v)}" placeholder="00.000.000/0000-00" maxlength="18">`;
  else ctl = `<input ${base} autocomplete="off" value="${esc(v)}" ${t === 'uf' ? 'placeholder="SP, MG" maxlength="40"' : ''}>`;
  const aj = f.ajuda ? tip(f.ajuda) : '';
  return `<div class="f${err ? ' bad' : ''}${o.calc ? ' calc' : ''}" data-f="${key}"><label for="c_${key}"><span>${esc(rot)}</span>${aj}</label><div class="ip"${f.ajuda ? ` data-tip="${esc(f.ajuda)}"` : ''}>${ctl}</div>${err ? `<div class="err">${esc(err)}</div>` : ''}</div>`;
}
const calcF = (rot, val) => `<div class="f calc"><label><span>${esc(rot)}</span></label><div class="ip"><input readonly tabindex="-1" value="${esc(val)}"></div></div>`;
const blk = (t, inner, cls = '') => `<div class="blk"><h3>${esc(t)}</h3>${cls ? `<div class="fg ${cls}">${inner}</div>` : inner}</div>`;

function viewId() {
  const r = cur(), u = r.unidades, s = r.situacao;
  const sit = `<div class="sit${s ? ' has' : ''}"><div class="top2"><div class="grow"><b>Situação cadastral (PDF)${tip('Anexe o comprovante da Receita Federal para preencher CNPJ, razão social e a primeira unidade operacional.')}</b></div>
    <label class="btn ghost sm">${ico('folder')}${s ? 'Trocar PDF' : 'Anexar PDF'}<input type="file" id="f_sit" accept=".pdf,application/pdf" hidden></label></div>
    <div id="sit_msg" class="msg" style="margin:0"></div>
    ${s ? `<div class="sitd">${[['Razão social', s.razao], ['CNPJ', s.cnpj], ['Situação', (s.situacao || '') + (s.data_situacao ? ' desde ' + s.data_situacao : '')], ['Atividade principal', s.cnae], ['Endereço', [s.logradouro, s.numero, s.complemento].filter(Boolean).join(', ')], ['Município/UF', [s.municipio, s.uf].filter(Boolean).join('/')], ['CEP', s.cep]].filter(x => x[1]).map(([a, b]) => `<div><small>${a}</small><span>${esc(b)}</span></div>`).join('')}</div>` : ''}</div>`;
  const units = u.map((x, i) => `<div class="unit"><div class="f"><div class="ip" data-tip="${esc(MVS.unidades.loc)}"><input data-u="${i}" data-p="loc" value="${esc(x.loc)}" placeholder="Município/UF, por exemplo Campinas/SP" aria-label="Localização da unidade ${i + 1}"></div></div>
    <div class="f"><div class="ip" data-tip="${esc(MVS.unidades.atv)}"><select data-u="${i}" data-p="atv" aria-label="Atividade principal da unidade ${i + 1}"><option value="">Atividade principal</option>${MVS.listas.atividades.map(a => `<option ${x.atv === a ? 'selected' : ''}>${esc(a)}</option>`).join('')}</select></div></div>
    <button class="x" data-rm="${i}" aria-label="Remover unidade ${i + 1}" ${u.length === 1 ? 'disabled style="opacity:.4"' : ''}>${ico('trash')}</button></div>`).join('');
  return `<h2>Identificação e dados cadastrais${tip(SECS.find(x => x.id === secAtual).tip)}</h2>${sit}
    ${blk('Informações básicas da empresa', campo('cnpj') + campo('razao') + campo('ano'), 'c3')}
    ${blk('Unidades operacionais', units + `<button class="btn ghost sm" id="b_addu" ${u.length >= MVS.maxUnidades ? 'disabled' : ''}>${ico('plus')}Adicionar unidade</button><span class="saved" style="margin-left:10px">${u.length} de ${MVS.maxUnidades}</span>`)}`;
}
function viewCr() { const T = totais(); return `<h2>Créditos financeiros Mover${tip(SECS.find(x => x.id === secAtual).tip)}</h2>
  ${blk('Crédito financeiro autorizado no período', campo('cred_pd', { rotulo: 'P&D' }) + campo('cred_np', { rotulo: 'Novo produto' }) + campo('cred_rel', { rotulo: 'Relocalização' }) + calcF('Total autorizado', brl(T.cred)), 'c4')}
  ${blk('Apurado e utilizado no período', campo('cred_apur') + campo('cred_util'), 'c2')}`; }
function viewPd() { const T = totais();
  const pi = [['inpi', 'Patentes depositadas no INPI'], ['int', 'Patentes depositadas internacionalmente'], ['sw', 'Registro de software'], ['di', 'Registro de desenho industrial']].map(([k, n]) => `<div class="fg" style="grid-template-columns:minmax(0,1fr) minmax(0,2fr);margin-bottom:12px">${campo('pi_' + k, { rotulo: n })}${campo('pi_' + k + '_area', { rotulo: 'Área tecnológica' })}</div>`).join('');
  return `<h2>Pesquisa, desenvolvimento e inovação${tip(SECS.find(x => x.id === secAtual).tip)}</h2>
  ${blk('Dispêndios em P&D por trimestre', [1, 2, 3, 4].map(i => campo('pd_t' + i, { rotulo: i + 'º trimestre' })).join('') + calcF('Total', brl(T.pd)), 'c4')}
  ${blk('Propriedade intelectual', pi)}
  ${blk('Projetos em parceria', `<div class="fg"><div class="w2"><b style="font-size:13px;color:var(--ink)">ICTs autônomos, não vinculados a universidades</b></div>${campo('ict_aut_n', { rotulo: 'Número de projetos' })}${campo('ict_aut_v', { rotulo: 'Montante repassado' })}<div class="w2"><b style="font-size:13px;color:var(--ink)">Universidades, fundações de apoio e ICTs vinculados</b></div>${campo('univ_n', { rotulo: 'Número de projetos' })}${campo('univ_v', { rotulo: 'Montante repassado' })}</div>`)}`; }
const EXEMPLOS = ['Robôs, prensas, linhas de montagem, centros de usinagem.', 'Moldes de injeção, matrizes de estamparia, gabaritos.', 'Construção ou expansão de galpões, subestações de energia.', 'Sensores IoT, sistemas de automação, servidores.', 'Construção e equipagem de laboratórios, protótipos, dummies.', 'AGVs, empilhadeiras, racks.'];
function viewAf() { const T = totais();
  const linhas = MVS.cats_af.map((n, i) => `<div class="fg" style="grid-template-columns:minmax(0,1.2fr) minmax(0,1fr) minmax(0,.7fr);margin-bottom:14px;align-items:start"><div style="padding-top:2px"><b style="font-size:13.5px;color:var(--ink)">${esc(n)}${tip('Exemplos: ' + EXEMPLOS[i])}</b></div>${campo('af' + (i + 1) + '_v', { rotulo: 'Valor' })}${campo('af' + (i + 1) + '_uf', { rotulo: 'UF' })}</div>`).join('');
  return `<h2>Investimentos em ativos fixos${tip(SECS.find(x => x.id === secAtual).tip)}</h2>${blk('Discriminação por categoria de investimento', linhas)}<div class="fg" style="grid-template-columns:minmax(0,1fr) 260px">${'<div></div>'}${calcF('Total investido', brl(T.af))}</div>`; }
function viewDe() { const T = totais(), part = num('rol') > 0 ? (T.exp / num('rol') * 100).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + '%' : '0%';
  return `<h2>Desempenho econômico-financeiro${tip(SECS.find(x => x.id === secAtual).tip)}</h2>
  ${blk('Receita e faturamento', campo('rol') + '<div class="w2" style="grid-column:1/-1"></div>' + [['exp_sul', 'América do Sul e Central'], ['exp_norte', 'América do Norte'], ['exp_eur', 'Europa'], ['exp_afr', 'África'], ['exp_asia', 'Ásia e Oceania']].map(([k, n]) => campo(k, { rotulo: 'Exportações, ' + n })).join('') + calcF('Total das exportações', brl(T.exp)) + calcF('Participação das exportações na receita', part) + campo('mercados'), 'c3')}
  ${blk('IDM apurado por trimestre', [1, 2, 3, 4].map(i => campo('idm' + i, { rotulo: i + 'º trimestre' })).join(''), 'c4')}
  ${blk('Emprego e renda', campo('massa') + campo('emp_prod') + campo('emp_pd') + campo('emp_adm'), 'c4')}
  ${blk('Produção e agregação de valor', campo('taxa', { rotulo: 'Taxa de utilização da capacidade instalada' }) + campo('iafie', { rotulo: 'IAFIE1 ou IAFIE2 apurado' }) + campo('itpa', { rotulo: 'ITPA apurado' }) + `<div></div>` + `<div class="w2">${campo('tec', { rotulo: 'ITPA, tecnologia' })}</div><div class="w2">${campo('mtm', { rotulo: 'ITPA, maturidade tecnológica da manufatura' })}</div>`, 'c3')}`; }
function viewRv() {
  const vs = verifs(), n = vs.filter(x => x.ok).length, R = revisao;
  const secDe = ks => SECS.find(s => s.keys.some(k => ks.includes(k)))?.id || 'id';
  const bloq = R ? R.erros.length : 0;
  return `<h2>Revisão e geração${tip(SECS.find(x => x.id === secAtual).tip)}</h2>
  <div class="two"><div>
    <ul class="vl">${vs.map(v => `<li><span class="${v.ok ? 'ok' : 'pd'}">${ico(v.ok ? 'check' : 'info')}</span><span class="t">${esc(v.nome)}</span>${v.ok ? '' : `<button data-go="${secDe(v.ks)}">Preencher</button>`}</li>`).join('')}</ul></div>
    <div>
      <div class="kv" style="grid-template-columns:1fr"><div><small>Verificações preenchidas</small><span>${n} de ${vs.length}</span></div><div><small>Arquivo gerado</small><span>${esc(R ? R.arquivo : 'MOVER_[CNPJ]_[ANO].xlsx')}</span></div></div>
      ${R && R.erros.length ? `<div class="al c"><b>Corrija antes de gerar</b><br>${R.erros.map(esc).join('<br>')}</div>` : ''}
      ${R && R.avisos.length ? `<div class="al"><b>Avisos</b><br>${R.avisos.map(esc).join('<br>')}</div>` : ''}
      ${R && !R.erros.length && !R.avisos.length ? '<div class="al ok">Sem erros ou avisos.</div>' : ''}
      ${!ready ? '<div class="al">Aguardando o motor iniciar.</div>' : ''}
      <div class="big"><button class="btn ok" id="b_gen" ${!ready || bloq || !R ? 'disabled' : ''}>${ico('dl')}Gerar arquivo MOVER</button>
      <button class="btn ghost" id="b_lote" ${!ready || db.itens.length < 1 ? 'disabled' : ''}>${ico('dl')}Gerar todos os relatórios (${db.itens.length})</button></div><div id="m_gen" class="msg"></div>
    </div></div>`;
}
const VIEWS = { id: viewId, cr: viewCr, pd: viewPd, af: viewAf, de: viewDe, rv: viewRv };

function stat(s) { if (!s.keys.length) return { ok: false, parte: false, txt: `${verifs().filter(x => x.ok).length} de ${MVS.checks.length}` };
  const c = s.keys.filter(cheio).length; return { ok: c === s.keys.length, parte: c > 0 && c < s.keys.length, txt: `${c} de ${s.keys.length} campos` } }
function side() {
  const n = verifs().filter(x => x.ok).length;
  $('#side').innerHTML = SECS.map(s => { const st = stat(s); return `<button data-s="${s.id}" class="${s.id === secAtual ? 'on ' : ''}${st.ok ? 'ok' : st.parte ? 'part' : ''}"><span class="dot">${st.ok ? ico('check') : ''}</span><span class="tt">${s.nome}<small>${st.txt}</small></span></button>` }).join('') +
    `<div class="prog">${n} de ${MVS.checks.length} verificações<span class="bar-v"><i style="width:${Math.round(n / MVS.checks.length * 100)}%"></i></span></div>`;
  $('#side').querySelectorAll('button').forEach(b => b.onclick = () => go(b.dataset.s));
  window.UI && UI.slide($('#side'));
}
function sel() { $('#sel').innerHTML = db.itens.map(r => `<option value="${r.id}" ${r.id === db.atual ? 'selected' : ''}>${esc(r.valores.razao || 'Relatório sem nome')}${r.valores.ano ? ', ' + esc(r.valores.ano) : ''}</option>`).join('') }
function render(manter) {
  const y = window.scrollY, foco = document.activeElement && document.activeElement.id, selS = document.activeElement && document.activeElement.selectionStart;
  $('#pane').innerHTML = VIEWS[secAtual]() + navHtml();
  side(); sel(); bind();
  if (manter) { const el = foco && document.getElementById(foco); if (el) { el.focus(); try { if (selS != null) el.setSelectionRange(selS, selS) } catch (e) { } } window.scrollTo(0, y) }
}
function navHtml() { const i = SECS.findIndex(s => s.id === secAtual), a = SECS[i - 1], b = SECS[i + 1];
  return `<div class="nav2"><div>${a ? `<button class="btn ghost" data-s="${a.id}">Voltar: ${a.nome}</button>` : ''}</div><div>${b ? `<button class="btn" data-s="${b.id}">Continuar: ${b.nome}</button>` : ''}</div></div>` }
async function go(id) { secAtual = id; render(); window.scrollTo({ top: 0 }); if (id === 'rv') await revisar() }
async function revisar() { if (!ready) return; const o = await call({ t: 'mv_revisar', json: JSON.stringify({ valores: limpo(), unidades: cur().unidades }) }); if (o.ok) { revisao = o; if (secAtual === 'rv') render() } }
const limpo = () => { const o = {}; for (const [k, v] of Object.entries(V())) if (v != null && String(v).trim() !== '') o[k] = v; return o };

/* ---------- eventos ---------- */
function bind() {
  const p = $('#pane');
  p.querySelectorAll('[data-s]').forEach(b => b.onclick = () => go(b.dataset.s));
  p.querySelectorAll('[data-go]').forEach(b => b.onclick = () => go(b.dataset.go));
  p.querySelectorAll('[data-k]').forEach(el => {
    const k = el.dataset.k, t = MVS.campos[k].tipo;
    el.oninput = () => { let v = el.value; if (t === 'cnpj') { const d = cnpjDig(v).slice(0, 14); v = d.length === 14 ? cnpjFmt(d) : d; if (v !== el.value) el.value = v } V()[k] = v; revisao = null; persist(); atualizarCalc(); side(); if (k === 'razao' || k === 'ano') sel() };
    el.onchange = el.onblur = () => { const msg = checar(k, V()[k]); const f = el.closest('.f'); f.classList.toggle('bad', !!msg); let e = f.querySelector('.err'); if (msg) { if (!e) { e = document.createElement('div'); e.className = 'err'; f.appendChild(e) } e.textContent = msg } else if (e) e.remove();
      if (t === 'money' && !msg && V()[k]) { const n = parseNum(V()[k]); if (!isNaN(n)) { el.value = V()[k] = n.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) } } atualizarCalc() };
  });
  p.querySelectorAll('[data-u]').forEach(el => { el.oninput = el.onchange = () => { cur().unidades[+el.dataset.u][el.dataset.p] = el.value; revisao = null; persist() } });
  p.querySelectorAll('[data-rm]').forEach(b => b.onclick = () => { cur().unidades.splice(+b.dataset.rm, 1); persist(); render() });
  const add = $('#b_addu'); if (add) add.onclick = () => { cur().unidades.push({ loc: '', atv: '' }); persist(); render() };
  const fs = $('#f_sit'); if (fs) fs.onchange = lerSituacao;
  const g = $('#b_gen'); if (g) g.onclick = gerar; const l = $('#b_lote'); if (l) l.onclick = lote;
}
function atualizarCalc() { // atualiza só os campos calculados, sem refazer a tela (não perde o foco)
  const T = totais(); const alvo = { 'Total autorizado': T.cred, 'Total': T.pd, 'Total investido': T.af, 'Total das exportações': T.exp };
  document.querySelectorAll('.f.calc').forEach(f => { const n = f.querySelector('label span').textContent, i = f.querySelector('input');
    if (n in alvo) i.value = brl(alvo[n]); else if (n.startsWith('Participação')) i.value = num('rol') > 0 ? (T.exp / num('rol') * 100).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + '%' : '0%' });
}
async function lerSituacao(ev) {
  const f = ev.target.files[0], m = $('#sit_msg'); if (!f) return;
  if (!ready) { m.textContent = 'Aguarde o motor iniciar e tente de novo.'; m.className = 'msg err'; return }
  m.textContent = 'Lendo o PDF…'; m.className = 'msg'; const buf = await f.arrayBuffer();
  const o = await call({ t: 'situacao', pdf: buf }, [buf]);
  if (!o.ok) { m.textContent = o.erro; m.className = 'msg err'; console.error(o.detalhe); return }
  const s = o.dados, r = cur(); r.situacao = s;
  if (s.cnpj) V().cnpj = s.cnpj; if (s.razao) V().razao = s.razao;
  const loc = [s.municipio ? s.municipio.toLowerCase().replace(/(^|\s)\S/g, c => c.toUpperCase()) : '', s.uf].filter(Boolean).join('/');
  if (loc && !r.unidades.some(u => u.loc)) r.unidades[0].loc = loc;
  persist(); render();
  const mm = $('#sit_msg'); if (mm && s.situacao && !s.ativa) { mm.textContent = 'Atenção: situação cadastral ' + s.situacao + '.'; mm.className = 'msg err' }
}
async function gerar() {
  const m = $('#m_gen'); m.textContent = 'Gerando…'; m.className = 'msg'; $('#b_gen').disabled = true;
  const o = await call({ t: 'mv_arquivo', json: JSON.stringify({ valores: limpo(), unidades: cur().unidades }) }); $('#b_gen').disabled = false;
  if (!o.ok) { m.textContent = o.erro + (o.erros ? ' ' + o.erros.join(' ') : ''); m.className = 'msg err'; console.error(o.detalhe); return }
  save(o.xlsx, o.arquivo, MIME.xlsx); m.textContent = o.arquivo + ' gerado e baixado.'; m.className = 'msg'; m.style.color = 'var(--ok)';
}
async function lote() {
  const m = $('#m_gen'); m.textContent = 'Gerando todos…'; m.className = 'msg';
  const o = await call({ t: 'mv_lote', json: JSON.stringify(db.itens.map(r => ({ valores: Object.fromEntries(Object.entries(r.valores).filter(([, v]) => v != null && String(v).trim() !== '')), unidades: r.unidades }))) });
  if (!o.ok) { m.textContent = o.erro; m.className = 'msg err'; console.error(o.detalhe); return }
  save(o.zip, 'MOVER_arquivos_gerados.zip', MIME.zip);
  m.textContent = o.arquivos.length + ' arquivo(s) no zip, com a planilha Conferencia.xlsx.' + (o.ignoradas.length ? ' Não gerados por erro: ' + o.ignoradas.join(', ') + '.' : ''); m.style.color = o.ignoradas.length ? '' : 'var(--ok)';
}
$('#sel').onchange = e => { db.atual = e.target.value; secAtual = 'id'; revisao = null; history.replaceState(null, '', location.pathname + '?id=' + db.atual); persist(); render() };
$('#b_new').onclick = () => { const n = novo(); db.itens.push(n); db.atual = n.id; secAtual = 'id'; revisao = null; persist(); render() };
let delArmado = false;
$('#b_del').onclick = e => { const b = e.currentTarget; if (!delArmado) { delArmado = true; b.lastChild.textContent = 'Confirmar exclusão'; setTimeout(() => { delArmado = false; b.lastChild.textContent = 'Excluir' }, 4000); return }
  delArmado = false; b.lastChild.textContent = 'Excluir'; db.itens = db.itens.filter(r => r.id !== db.atual); if (!db.itens.length) db.itens.push(novo()); db.atual = db.itens[0].id; revisao = null; persist(); render() };
$('#f_open').onchange = async e => {
  const f = e.target.files[0]; if (!f) return; if (!ready) { alert('Aguarde o motor iniciar e tente de novo.'); return }
  const buf = await f.arrayBuffer(); const o = await call({ t: 'mv_abrir', buf }, [buf]);
  if (!o.ok) { $('#saved').textContent = o.erro; return }
  const n = novo(); for (const [k, v] of Object.entries(o.valores)) n.valores[k] = typeof v === 'number' ? String(v).replace('.', ',') : String(v);
  if (o.unidades.length) n.unidades = o.unidades; db.itens.push(n); db.atual = n.id; secAtual = 'id'; revisao = null; persist(); render(); e.target.value = '';
};
render();
