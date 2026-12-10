const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const R = n => n == null || n === '' || isNaN(Number(n)) ? (n || '—') : Number(n).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const step = n => document.querySelectorAll('#steps li').forEach((e, i) => { e.classList.toggle('on', i + 1 === n); e.classList.toggle('done', i + 1 < n) });
function pick(inp, lab, dflt, box) { inp.onchange = () => { const f = inp.files[0]; $(lab).textContent = f ? f.name : dflt; $(box).classList.toggle('has', !!f) } }
pick($('#f_e'), '#n_e', 'Arraste o arquivo aqui ou', '#dz'); pick($('#f_x'), '#n_x', 'Nenhum arquivo', '#r_x'); pick($('#f_m'), '#n_m', 'Modelo base', '#r_m'); pick($('#f_l'), '#n_l', 'PNG ou JPG', '#r_l'); pick($('#f_s'), '#n_s', 'PDF da Receita Federal', '#r_s');
const dz = $('#dz');
['dragenter', 'dragover'].forEach(e => dz.addEventListener(e, ev => { ev.preventDefault(); dz.classList.add('over') }));
['dragleave', 'drop'].forEach(e => dz.addEventListener(e, ev => { ev.preventDefault(); dz.classList.remove('over') }));
dz.addEventListener('drop', ev => { const f = ev.dataTransfer.files[0]; if (f) { const dt = new DataTransfer(); dt.items.add(f); $('#f_e').files = dt.files; $('#f_e').onchange() } });
const CHECK = '<svg><use href="#i-check"/></svg>';

let ready = false, hasData = false;
let worker = null;
function semMotor(motivo) { ready = false; const b = $('#boot'); if (!b) return; b.classList.remove('wait'); b.classList.add('off');
  b.innerHTML = '<span>Motor indisponível</span>'; b.setAttribute('data-tip', location.protocol === 'file:' ? 'Abra o site pelo endereço publicado no GitHub Pages. Abrindo o arquivo direto do computador, o motor não inicia.' : (motivo || 'Não foi possível iniciar o motor. Verifique a internet e recarregue a página.')); b.tabIndex = 0 }
try { worker = new Worker('worker.js'); worker.onerror = () => semMotor() } catch (e) { semMotor() }
let seq = 0; const pend = {};
const sync = () => { $('#b_proc').disabled = !ready; $('#b_imp').disabled = !ready; $('#b_gen').disabled = !(ready && hasData); $('#b_rh').disabled = !(ready && hasData) };
if (worker) worker.onmessage = ev => {
  const m = ev.data;
  if (m.t === 'status') {
    if (m.m === 'Pronto.') { ready = true; $('#boot').classList.remove('wait'); $('#boot').innerHTML = CHECK + 'Motor pronto'; sync() }
    else if (!ready) { $('#boot span').textContent = m.m; window.UI && UI.prog(m.p) }
    else { const el = $('#m1'); if (el.dataset.busy) el.textContent = m.m }
  } else if (m.t === 'fatal') { semMotor('Falha ao iniciar o motor: ' + m.m + '. Verifique a internet e recarregue.') }
  else if (m.t === 'done') { pend[m.id](m.out); delete pend[m.id] }
};
const call = (msg, xfer = []) => new Promise(res => { const id = ++seq; if (!worker) return res({ ok: false, erro: 'Motor indisponível' }); pend[id] = res; worker.postMessage({ ...msg, id }, xfer) });
const blobURL = (buf, type) => URL.createObjectURL(new Blob([buf], { type }));
const MIME = { xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', zip: 'application/zip' };

$('#b_proc').onclick = async () => {
  const e = $('#f_e').files[0], m = $('#m1'); m.className = 'msg';
  if (!e) { m.textContent = 'Selecione o PDF do Espelho.'; m.classList.add('err'); return }
  $('#b_proc').disabled = true; m.dataset.busy = '1'; m.textContent = 'Lendo o PDF…';
  const be = await e.arrayBuffer();
  const o = await call({ t: 'extrair', pdf: be, nome: e.name }, [be]);
  delete m.dataset.busy; $('#b_proc').disabled = false;
  if (!o.ok) { m.textContent = o.erro; m.classList.add('err'); console.error(o.detalhe); return }
  m.textContent = ''; const r = o.res;
  const kv = Object.entries(r.empresa).filter(([, v]) => v !== '' && v != null).map(([k, v]) => `<div><small>${esc(k)}</small><span>${esc(k.includes('(R$)') ? R(v) : v)}</span></div>`);
  kv.push(`<div><small>Total do programa</small><span>${esc(R(r.total_programa))}</span></div>`);
  $('#resumo').innerHTML = kv.join('');
  const v = r.validacoes;
  $('#pills').innerHTML = Object.entries(r.contagens).map(([k, n]) => `<span class="pill">${esc(k)}: ${esc(n)}</span>`).join('') +
    `<span class="pill ok">${v.ok} de ${v.total} conferências OK</span>` + (v.divergentes.length ? `<span class="pill er">${v.divergentes.length} divergência(s)</span>` : '') + (v.revisar.length ? `<span class="pill wn">${v.revisar.length} para revisar</span>` : '');
  $('#alertas').innerHTML = v.divergentes.map(a => `<div class="al c"><b>Divergente</b> · ${esc(a.relacionado)} — ${esc(a.verificacao)} (esperado ${esc(R(a.esperado))}, calculado ${esc(R(a.calculado))})</div>`).join('') +
    v.revisar.map(a => `<div class="al"><b>Revisar</b> · ${esc(a.relacionado)} — ${esc(a.status)}</div>`).join('') +
    (!v.divergentes.length && !v.revisar.length ? '<div class="al ok">Todas as conferências batem.</div>' : '');
  $('#tb_proj').innerHTML = '<tr><th>Nº</th><th>Título</th><th class="n">RH</th><th class="n">Terceiros</th><th class="n">Total</th></tr>' +
    r.projetos.map(p => `<tr><td>${esc(p.numero)}</td><td>${esc(p.titulo)}</td><td class="n">${esc(R(p.rh))}</td><td class="n">${esc(R(p.terceiros))}</td><td class="n">${esc(R(p.valor))}</td></tr>`).join('');
  $('#dl_x').href = blobURL(o.xlsx, MIME.xlsx); $('#dl_c').href = blobURL(o.zip, MIME.zip);
  hasData = true; sync(); await aplicarSit(false, o); $('#p2').classList.remove('hide'); step(2); $('#p2').scrollIntoView({ behavior: 'smooth' });
};

$('#b_imp').onclick = async () => {
  const f = $('#f_x').files[0], m = $('#m3'); m.className = 'msg'; $('#issues').innerHTML = '';
  if (!f) { m.textContent = 'Selecione a planilha (.xlsx ou .zip).'; m.classList.add('err'); return }
  m.textContent = 'Validando…'; const bx = await f.arrayBuffer();
  const o = await call({ t: 'importar', buf: bx, nome: f.name }, [bx]);
  if (!o.ok) { m.textContent = o.erro; m.classList.add('err'); console.error(o.detalhe); return }
  const mk = o.marcados;
  m.textContent = o.pode_gerar ? `Planilha válida. Marcados para o Word: ${mk.projetos} projeto(s), ${mk.terceiros} terceiro(s), ${mk.rh} profissional(is) de RH.` : 'Corrija os itens bloqueantes e reenvie.';
  $('#issues').innerHTML = [...o.bloqueios.map(i => `<div class="iss b"><b>Bloqueio</b> · ${esc(i.local)}: ${esc(i.msg)}</div>`), ...o.avisos.map(i => `<div class="iss a"><b>Aviso</b> · ${esc(i.local)}: ${esc(i.msg)}</div>`)].join('');
  hasData = o.pode_gerar || hasData; sync(); step(3);
};

$('#b_gen').onclick = async () => {
  $('#b_gen').disabled = true; const m = $('#m3'); m.className = 'msg'; m.textContent = 'Gerando o Word…';
  const mf = $('#f_m').files[0], mb = mf ? await mf.arrayBuffer() : null;
  const lf = $('#f_l').files[0], lb = lf ? await lf.arrayBuffer() : null;
  const o = await call({ t: 'gerar', modelo: mb, todos: $('#c_todos').checked, logo: lb, logoNome: lf ? lf.name : '' }, [...(mb ? [mb] : []), ...(lb ? [lb] : [])]); sync();
  if (!o.ok) { m.textContent = o.erro; m.classList.add('err'); console.error(o.detalhe); return }
  m.textContent = '';
  const r = o.relatorio;
  const list = a => a.length ? `<ul>${a.slice(0, 25).map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '';
  $('#rel').innerHTML = `<p><b>${r.projetos}</b> projeto(s) e <b>${r.itens}</b> item(ns) gerados.</p>` +
    (r.avisos.length ? `<div class="iss a"><b>Avisos</b>${list(r.avisos)}</div>` : '') + (r.limites.length ? `<div class="iss b"><b>Limite de caracteres excedido</b>${list(r.limites)}</div>` : '') +
    (r.marcadores_restantes.length ? `<div class="iss a"><b>${r.marcadores_restantes.length} marcador(es) amarelo(s) ainda sem preenchimento</b>${list(r.marcadores_restantes)}</div>` : '<div class="al ok">Nenhum marcador amarelo restante.</div>') +
    (r.secoes_removidas.length ? `<p class="muted">Seções do modelo sem itens contestados (removidas): ${esc(r.secoes_removidas.length)}.</p>` : '');
  $('#dl_w').href = blobURL(o.docx, MIME.docx); $('#p4').classList.remove('hide'); step(4); $('#p4').scrollIntoView({ behavior: 'smooth' });
};

$('#b_rh').onclick = async () => {
  $('#b_rh').disabled = true; const o = await call({ t: 'rh' }); sync();
  if (!o.ok) { $('#m3').textContent = o.erro; $('#m3').classList.add('err'); return }
  const a = document.createElement('a'); a.href = blobURL(o.xlsx, MIME.xlsx); a.download = 'FI_DocFlow_planilha_RH.xlsx'; document.body.appendChild(a); a.click(); a.remove();
};

/* situação cadastral: preenche no Resumo os campos de endereço e CNPJ que estiverem vazios */
async function aplicarSit(avisar = true, ext = null) {
  const f = $('#f_s').files[0], m = $('#m_s'); m.className = 'msg'; if (!f) return;
  if (!hasData && avisar) { m.textContent = 'Será aplicada quando o Espelho for extraído.'; return }
  if (!hasData) return;
  m.textContent = 'Lendo a situação cadastral…'; const buf = await f.arrayBuffer();
  const s = await call({ t: 'situacao', pdf: buf }, [buf]);
  if (!s.ok) { m.textContent = s.erro; m.classList.add('err'); return }
  const r = await call({ t: 'situacao_resumo', json: JSON.stringify(s.dados) });
  if (!r.ok) { m.textContent = r.erro; m.classList.add('err'); return }
  $('#dl_x').href = blobURL(r.xlsx, MIME.xlsx); $('#dl_c').href = blobURL(r.zip, MIME.zip);
  m.textContent = r.preenchidos + ' campo(s) do Resumo preenchido(s) com a situação cadastral' + (s.dados.situacao && !s.dados.ativa ? '. Atenção: situação cadastral ' + s.dados.situacao : '') + '.'; if (s.dados.ativa === false) m.classList.add('err');
}
$('#f_s').addEventListener('change', () => aplicarSit(true));
