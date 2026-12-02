const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const R = n => n == null || n === '' ? '—' : Number(n).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const step = n => document.querySelectorAll('.steps li').forEach((e, i) => e.classList.toggle('on', i + 1 === n));
function pick(inp, lab, dflt) { inp.onchange = () => { const f = inp.files[0]; $(lab).textContent = f ? f.name : dflt; inp.parentElement.classList.toggle('has', !!f) } }
pick($('#f_e'), '#n_e', 'Selecionar PDF…'); pick($('#f_p'), '#n_p', 'Selecionar PDF…'); pick($('#f_x'), '#n_x', 'Selecionar planilha…'); pick($('#f_m'), '#n_m', 'Usar o modelo base…');

const worker = new Worker('worker.js'); let seq = 0; const pend = {};
worker.onmessage = ev => {
  const m = ev.data;
  if (m.t === 'status') { $('#boot').textContent = m.m; if (m.m === 'Pronto.') { $('#boot').classList.add('ready'); $('#boot').textContent = '✔ Motor pronto'; $('#b_proc').disabled = false; $('#b_imp').disabled = false } }
  else if (m.t === 'fatal') { $('#boot').textContent = 'Falha ao iniciar o motor Python: ' + m.m + '. Verifique a conexão com a internet e recarregue a página.' }
  else if (m.t === 'done') { pend[m.id](m.out); delete pend[m.id] }
};
const call = (msg, xfer = []) => new Promise(res => { const id = ++seq; pend[id] = res; worker.postMessage({ ...msg, id }, xfer) });
const blobURL = (buf, type) => URL.createObjectURL(new Blob([buf], { type }));
const XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', DOCX = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document';

$('#b_proc').onclick = async () => {
  const e = $('#f_e').files[0], p = $('#f_p').files[0], m = $('#m1'); m.className = 'msg';
  if (!e || !p) { m.textContent = 'Selecione os dois PDFs.'; m.classList.add('err'); return }
  $('#b_proc').disabled = true; m.textContent = 'Lendo os PDFs…';
  const [be, bp] = [await e.arrayBuffer(), await p.arrayBuffer()];
  const o = await call({ t: 'processar', espelho: be, parecer: bp, ne: e.name, np: p.name }, [be, bp]);
  $('#b_proc').disabled = false;
  if (!o.ok) { m.textContent = o.erro; m.classList.add('err'); return }
  m.textContent = ''; const r = o.res.resumo;
  const L = { razao_espelho: 'Razão social (Espelho)', razao_parecer: 'Razão social (parecer)', cnpj_espelho: 'CNPJ (Espelho)', cnpj_parecer: 'CNPJ (parecer)', ano_base: 'Ano-base', numero_parecer: 'Parecer nº', n_projetos: 'Projetos', n_contestados: 'Itens contestados', valor_declarado: 'Valor declarado', valor_glosado: 'Valor glosado', status_geral: 'Status', n_pendencias: 'Pendências' };
  $('#resumo').innerHTML = Object.keys(L).map(k => `<b>${L[k]}</b><span>${esc(k.startsWith('valor') ? R(r[k]) : r[k] || '—')}</span>`).join('');
  $('#alertas').innerHTML = o.res.alertas.length ? o.res.alertas.map(a => `<div class="al ${a.criticidade === 'Crítica' ? 'c' : ''}"><b>${esc(a.criticidade)}</b> · ${esc(a.descricao)}</div>`).join('') : '<div class="al ok">Nenhum alerta crítico.</div>';
  $('#dl_x').href = blobURL(o.xlsx, XLSX); $('#p2').classList.remove('hide'); step(2); $('#p2').scrollIntoView({ behavior: 'smooth' });
};
$('#b_imp').onclick = async () => {
  const f = $('#f_x').files[0], m = $('#m3'); m.className = 'msg'; $('#issues').innerHTML = ''; $('#b_gen').classList.add('hide');
  if (!f) { m.textContent = 'Selecione a planilha.'; m.classList.add('err'); return }
  m.textContent = 'Validando…'; const bx = await f.arrayBuffer();
  const o = await call({ t: 'importar', xlsx: bx }, [bx]);
  if (!o.ok) { m.textContent = o.erro; m.classList.add('err'); return }
  m.textContent = o.pode_gerar ? 'Planilha válida.' : 'Corrija os itens bloqueantes e reenvie.';
  $('#issues').innerHTML = [...o.bloqueios.map(i => `<div class="iss b"><b>Bloqueio</b> · ${esc(i.local)}: ${esc(i.msg)}</div>`), ...o.avisos.map(i => `<div class="iss a"><b>Aviso</b> · ${esc(i.local)}: ${esc(i.msg)}</div>`)].join('');
  if (o.pode_gerar) { $('#b_gen').classList.remove('hide'); $('#b_gen').onclick = gerar }
};
async function gerar() {
  $('#b_gen').disabled = true; const mf = $('#f_m').files[0], mb = mf ? await mf.arrayBuffer() : null;
  const o = await call({ t: 'gerar', modelo: mb }, mb ? [mb] : []); $('#b_gen').disabled = false;
  if (!o.ok) { $('#m3').textContent = o.erro; $('#m3').classList.add('err'); return }
  const r = o.relatorio, bl = Object.entries(r.blocos_duplicados).map(([k, v]) => `${esc(k)}: ${v}`).join(' · ') || '—';
  $('#rel').innerHTML = `<p>Blocos gerados: ${bl}</p><p>Seções omitidas (sem itens): ${esc(r.secoes_omitidas.join(', ') || 'nenhuma')}</p>` +
    (r.pendencias.length ? `<div class="iss a"><b>Baixar com ressalvas</b>${r.pendencias.map(p => `<div>${esc(p)}</div>`).join('')}</div>` : '<div class="al ok">Verificação final sem pendências.</div>') +
    (r.bookmarks_nao_encontrados.length ? `<p class="muted">Bookmarks não encontrados no modelo: ${esc(r.bookmarks_nao_encontrados.join(', '))}</p>` : '');
  $('#dl_w').href = blobURL(o.docx, DOCX); $('#p4').classList.remove('hide'); step(4); $('#p4').scrollIntoView({ behavior: 'smooth' });
}
