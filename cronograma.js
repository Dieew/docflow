const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const ico = n => `<svg><use href="#i-${n}"/></svg>`;
const KEY = 'fi_cron_v1';
const COLS = [
  ['atividade', 'Atividade', 60, 'in'], ['detalhe', 'Detalhamento da atividade', 150, 'ta'], ['indicador', 'Indicador físico', 150, 'ta'],
  ['inicio', 'Início', 0, 'date'], ['fim', 'Fim', 0, 'date'], ['progresso', 'Progresso (0 a 100)', 0, 'pct'], ['efetiva', 'Data efetiva de finalização', 0, 'date'],
  ['desenvolvimento', 'Desenvolvimento da atividade, relacionando os recursos utilizados', 0, 'ta'], ['resultado', 'Comente sobre o resultado', 0, 'ta'],
  ['justificativa', 'Justificativa de eventual atraso ou adiantamento em relação à previsão inicial', 0, 'ta'],
];
let ready = false, logo = null, d = { empresa: '', cnpj: '', tipo: '', data_inicio: '', data_fim: '', meses: '', atividades: [{}] };
try { const j = localStorage.getItem(KEY); if (j) d = Object.assign(d, JSON.parse(j)) } catch (e) { }
if (!d.atividades || !d.atividades.length) d.atividades = [{}];
let worker = null;
function semMotor(motivo) { ready = false; const b = $('#boot'); if (!b) return; b.classList.remove('wait'); b.classList.add('off');
  b.innerHTML = '<span>Motor indisponível</span>'; b.setAttribute('data-tip', location.protocol === 'file:' ? 'Abra o site pelo endereço publicado no GitHub Pages. Abrindo o arquivo direto do computador, o motor não inicia.' : (motivo || 'Não foi possível iniciar o motor. Verifique a internet e recarregue a página.')); b.tabIndex = 0 }
try { worker = new Worker('worker.js'); worker.onerror = () => semMotor() } catch (e) { semMotor() }
let seq = 0; const pend = {};
const call = (msg, xfer = []) => new Promise(res => { const id = ++seq; if (!worker) return res({ ok: false, erro: 'Motor indisponível' }); pend[id] = res; worker.postMessage({ ...msg, id }, xfer) });
if (worker) worker.onmessage = ev => { const m = ev.data;
  if (m.t === 'status') { if (m.m === 'Pronto.') { ready = true; $('#boot').classList.remove('wait'); $('#boot').innerHTML = ico('check') + 'Motor pronto'; conferir() } else if (!ready) { $('#boot span').textContent = m.m; window.UI && UI.prog(m.p) } }
  else if (m.t === 'fatal') semMotor('Falha ao iniciar o motor: ' + m.m + '. Verifique a internet e recarregue.');
  else if (m.t === 'done') { pend[m.id](m.out); delete pend[m.id] } };
let tS; const persist = () => { d.upd = Date.now(); clearTimeout(tS); tS = setTimeout(() => { try { localStorage.setItem(KEY, JSON.stringify(d)) } catch (e) { } }, 350) };
const cnpjDig = v => String(v || '').replace(/\D/g, '');
const cnpjFmt = x => x.length === 14 ? `${x.slice(0, 2)}.${x.slice(2, 5)}.${x.slice(5, 8)}/${x.slice(8, 12)}-${x.slice(12)}` : x;

function atividades() {
  $('#atv').innerHTML = d.atividades.map((a, i) => `<div class="act"><div class="hd2"><span>Atividade ${i + 1}</span><button class="btn ghost sm" data-rm="${i}" ${d.atividades.length === 1 ? 'disabled' : ''} aria-label="Remover atividade ${i + 1}">${ico('trash')}Remover</button></div>
    <div class="fg">${COLS.map(([k, rot, lim, t]) => { const v = a[k] ?? '', id = `a${i}_${k}`;
      const ctl = t === 'ta' ? `<textarea id="${id}" data-i="${i}" data-c="${k}" rows="${lim ? 2 : 3}">${esc(v)}</textarea>` : t === 'date' ? `<input type="date" id="${id}" data-i="${i}" data-c="${k}" value="${esc(v)}">` : t === 'pct' ? `<input id="${id}" data-i="${i}" data-c="${k}" inputmode="decimal" value="${esc(v)}" placeholder="0"><span class="suf">%</span>` : `<input id="${id}" data-i="${i}" data-c="${k}" value="${esc(v)}" autocomplete="off">`;
      const wide = (t === 'ta' || k === 'atividade') ? ' w2' : '';
      return `<div class="f${wide}"><label for="${id}"><span>${rot}</span></label><div class="ip">${ctl}</div>${lim ? `<div class="cnt${String(v).length > lim ? ' over' : ''}" id="cnt_${i}_${k}">${String(v).length} de ${lim} caracteres</div>` : ''}</div>` }).join('')}</div></div>`).join('');
  document.querySelectorAll('[data-c]').forEach(el => el.oninput = el.onchange = () => { const i = +el.dataset.i, k = el.dataset.c; d.atividades[i][k] = el.value;
    const c = COLS.find(x => x[0] === k); if (c[2]) { const e = $(`#cnt_${i}_${k}`); e.textContent = `${el.value.length} de ${c[2]} caracteres`; e.classList.toggle('over', el.value.length > c[2]) } persist(); agendar() });
  document.querySelectorAll('[data-rm]').forEach(b => b.onclick = () => { d.atividades.splice(+b.dataset.rm, 1); persist(); atividades(); agendar() });
}
let tC; const agendar = () => { clearTimeout(tC); tC = setTimeout(conferir, 500) };
async function conferir() {
  const body = $('#rs_body'); if (!ready) { body.innerHTML = '<span style="color:var(--mu);font-size:13px">Aguardando o motor iniciar.</span>'; return }
  const o = await call({ t: 'cron_conferir', json: JSON.stringify(d) });
  if (!o.ok) { body.textContent = o.erro; return }
  body.innerHTML = (o.erros.length ? `<ul>${o.erros.map(e => `<li class="e">${esc(e)}</li>`).join('')}</ul>` : '<div class="okm">Sem erros que impeçam a geração.</div>') + (o.avisos.length ? `<ul style="margin-top:10px">${o.avisos.map(e => `<li class="a">${esc(e)}</li>`).join('')}</ul>` : '');
  $('#b_gen').disabled = !!o.erros.length;
}
function bind() {
  [['empresa', 'c_empresa'], ['cnpj', 'c_cnpj'], ['data_inicio', 'c_data_inicio'], ['data_fim', 'c_data_fim'], ['meses', 'c_meses']].forEach(([k, id]) => { const el = $('#' + id); el.value = d[k] || '';
    el.oninput = el.onchange = () => { let v = el.value; if (k === 'cnpj') { const x = cnpjDig(v).slice(0, 14); v = x.length === 14 ? cnpjFmt(x) : x; if (v !== el.value) el.value = v } d[k] = v; persist(); agendar() } });
  document.querySelectorAll('[name=tipo]').forEach(r => { r.checked = d.tipo === r.value; r.onchange = () => { d.tipo = r.value; persist(); agendar() } });
  $('#b_add').onclick = () => { d.atividades.push({}); persist(); atividades(); agendar(); const l = document.querySelectorAll('.act'); l[l.length - 1].querySelector('input').focus() };
  $('#f_l').onchange = async e => { const f = e.target.files[0]; logo = f ? { buf: await f.arrayBuffer(), nome: f.name } : null; $('#n_l').textContent = f ? f.name : 'PNG ou JPG'; $('#r_l').classList.toggle('has', !!f) };
  $('#f_sit').onchange = async e => { const f = e.target.files[0], m = $('#sit_msg'); if (!f) return; if (!ready) { m.textContent = 'Aguarde o motor iniciar e tente de novo.'; m.className = 'msg err'; return }
    m.textContent = 'Lendo o PDF…'; m.className = 'msg'; const buf = await f.arrayBuffer(); const o = await call({ t: 'situacao', pdf: buf }, [buf]);
    if (!o.ok) { m.textContent = o.erro; m.className = 'msg err'; return }
    if (o.dados.razao) { d.empresa = o.dados.razao; $('#c_empresa').value = d.empresa } if (o.dados.cnpj) { d.cnpj = o.dados.cnpj; $('#c_cnpj').value = d.cnpj }
    $('#sit').classList.add('has'); m.textContent = 'Preenchido: ' + (o.dados.razao || '') + (o.dados.situacao && !o.dados.ativa ? '. Atenção: situação cadastral ' + o.dados.situacao + '.' : '.'); m.className = o.dados.ativa === false ? 'msg err' : 'msg'; persist(); agendar() };
  $('#b_gen').onclick = async () => { const m = $('#m_gen'); m.textContent = 'Gerando…'; m.className = 'msg'; $('#b_gen').disabled = true;
    const lb = logo ? logo.buf.slice(0) : null; const o = await call(logo ? { t: 'cron', json: JSON.stringify(d), logo: lb, logoNome: logo.nome } : { t: 'cron', json: JSON.stringify(d) }, logo ? [lb] : []); $('#b_gen').disabled = false;
    if (!o.ok) { m.textContent = o.erro + ' ' + (o.erros || []).join(' '); m.className = 'msg err'; console.error(o.detalhe); return }
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([o.xlsx], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })); a.download = 'Cronograma_Tecnico_' + (cnpjDig(d.cnpj) || 'empresa') + '.xlsx'; document.body.appendChild(a); a.click(); a.remove(); window.UI && UI.toast('Cronograma técnico baixado.');
    m.textContent = 'Cronograma técnico gerado com ' + o.atividades + ' atividade(s) e baixado.'; m.style.color = 'var(--ok)'; };
  $('#b_clear').onclick = () => { if (!confirm('Limpar todo o formulário?')) return; d = { empresa: '', cnpj: '', tipo: '', data_inicio: '', data_fim: '', meses: '', atividades: [{}] }; persist(); bind(); atividades(); conferir() };
}
bind(); atividades(); conferir();
