const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const fold = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const fmtD = iso => iso.split('-').reverse().join('/');
const ST = { vigente: 'Vigente', revisao: 'Em revisão', obsoleto: 'Obsoleto' };
const AREAS = [...new Set(MODELOS.map(m => m.area))];
let fArea = '', fTema = '', shown = 24;
const loc = m => m.area + (m.tema ? ', ' + m.tema : '');

function kpis() {
  const c = s => MODELOS.filter(m => m.status === s).length;
  $('#kpis').innerHTML = `<span class="pill">${MODELOS.length} modelos</span><span class="pill ok">${c('vigente')} vigentes</span><span class="pill wn">${c('revisao')} em revisão</span><span class="pill">${c('obsoleto')} obsoletos</span>`;
}
function chips() {
  const n = a => a ? MODELOS.filter(m => m.area === a).length : MODELOS.length;
  $('#areas').innerHTML = ['', ...AREAS].map(a => `<button class="fc${a === fArea ? ' on' : ''}" data-a="${esc(a)}">${esc(a || 'Todas as áreas')}<span>${n(a)}</span></button>`).join('');
  document.querySelectorAll('.fc').forEach(b => b.onclick = () => { fArea = b.dataset.a; fTema = ''; shown = 24; chips(); draw() });
  const T = fArea === 'Consultoria' ? [...new Set(MODELOS.filter(m => m.area === fArea).map(m => m.tema))] : [];
  const nt = t => MODELOS.filter(m => m.area === fArea && (!t || m.tema === t)).length;
  $('#temas').innerHTML = T.length ? ['', ...T].map(t => `<button class="fc tm${t === fTema ? ' on' : ''}" data-t="${esc(t)}">${esc(t || 'Todos os temas')}<span>${nt(t)}</span></button>`).join('') : '';
  document.querySelectorAll('.tm').forEach(b => b.onclick = () => { fTema = b.dataset.t; shown = 24; chips(); draw() });
}
function filtered() {
  const q = fold($('#q').value.trim()), st = $('#fs').value, ord = $('#fo').value;
  let r = MODELOS.filter(m => (!fArea || m.area === fArea) && (!fTema || m.tema === fTema) && (!st || m.status === st) && (!q || fold(m.nome + ' ' + m.area + ' ' + m.tema).includes(q)));
  r.sort(ord === 'nome' ? (a, b) => a.nome.localeCompare(b.nome, 'pt-BR') : (a, b) => b.atualizado.localeCompare(a.atualizado));
  return r;
}
function draw() {
  const r = filtered();
  $('#grid').innerHTML = r.slice(0, shown).map(m => `<button class="mc" data-id="${m.id}"><div class="t"><div class="ico" aria-hidden="true"><svg><use href="#i-doc"/></svg></div><span class="st ${m.status}">${ST[m.status]}</span></div>
    <h3>${esc(m.nome)}</h3><p>${esc(loc(m))}, ${esc(m.versao)}</p><p>Atualizado em ${fmtD(m.atualizado)}</p>${m.fluxo ? '<span class="tag">Preenchimento automático</span>' : ''}</button>`).join('') || '<div class="empty">Nenhum modelo encontrado.</div>';
  $('#more').style.display = r.length > shown ? '' : 'none';
  $('#more').textContent = `Mostrar mais (${r.length - shown})`;
  document.querySelectorAll('.mc').forEach(b => b.onclick = () => openM(b.dataset.id));
}
function openM(id) {
  const m = MODELOS.find(x => x.id === id), sub = m.substituto && MODELOS.find(x => x.id === m.substituto);
  $('#dr').innerHTML = `<button class="x" id="cl" aria-label="Fechar"><svg><use href="#i-x"/></svg></button>
    <span class="st ${m.status}">${ST[m.status]}</span><h2>${esc(m.nome)}</h2><div class="sub">${esc(loc(m))}, ${esc(m.versao)}</div>
    ${m.status === 'obsoleto' && sub ? `<div class="note">Substituído por <b>${esc(sub.nome)}</b> (${esc(sub.versao)}).</div>` : ''}
    ${m.status === 'revisao' ? '<div class="note">Em revisão. Prefira o modelo vigente equivalente.</div>' : ''}
    <table><tr><td>Responsável</td><td>${esc(m.responsavel)}</td></tr><tr><td>Última atualização</td><td>${fmtD(m.atualizado)}</td></tr><tr><td>O que mudou</td><td>${esc(m.mudanca)}</td></tr><tr><td>Preenchimento</td><td>${m.fluxo ? 'Automático' : 'Manual nesta demonstração'}</td></tr></table>
    <h4>Histórico de versões</h4><ul>${m.historico.map(h => `<li><b>${esc(h.versao)}</b>, ${fmtD(h.data)}<small>${esc(h.mudanca)}</small></li>`).join('')}</ul>
    <div class="fl" id="fl"></div><div id="msg" class="msg"></div>`;
  const fl = $('#fl');
  if (m.fluxo) { fl.insertAdjacentHTML('beforeend', `<a class="btn ok" href="${m.pagina}"><svg><use href="#i-play"/></svg>Abrir preenchimento</a>`); }
  else { const b = document.createElement('button'); b.className = 'btn ok'; b.innerHTML = '<svg><use href="#i-play"/></svg>Abrir preenchimento'; b.onclick = () => { $('#msg').textContent = 'Este modelo ainda não tem preenchimento automático. Baixe o arquivo em branco.' }; fl.appendChild(b); }
  if (m.arquivo) fl.insertAdjacentHTML('beforeend', `<a class="btn ghost" href="${m.arquivo}" download><svg><use href="#i-dl"/></svg>Baixar em branco</a>`);
  else { const b = document.createElement('button'); b.className = 'btn ghost'; b.innerHTML = '<svg><use href="#i-dl"/></svg>Baixar em branco'; b.onclick = () => { $('#msg').textContent = 'O arquivo deste modelo de exemplo não está incluído nesta demonstração.' }; fl.appendChild(b); }
  if (sub) { const b = document.createElement('button'); b.className = 'btn ghost'; b.textContent = 'Abrir ' + sub.versao; b.onclick = () => openM(sub.id); fl.appendChild(b); }
  $('#cl').onclick = closeM; $('#ov').classList.add('show');
}
function closeM() { $('#ov').classList.remove('show') }
$('#ov').onclick = e => { if (e.target.id === 'ov') closeM() };
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeM() });
$('#q').oninput = () => { shown = 24; draw() }; $('#fs').onchange = $('#fo').onchange = () => { shown = 24; draw() };
$('#more').onclick = () => { shown += 24; draw() };

/* impacto */
const PREM = [
  ['modelos', 'Modelos de consultoria na rede', 'docx de consultoria hoje', MODELOS.filter(m => m.area === 'Consultoria').length],
  ['pessoas', 'Pessoas que usam modelos', 'premissa de exemplo', 30],
  ['buscas', 'Buscas por pessoa por mês', 'premissa de exemplo', 12],
  ['minHoje', 'Minutos por busca hoje', 'rede ou intranet', 12],
  ['minHub', 'Minutos por busca no hub', 'com busca e filtros', 1],
  ['docs', 'Documentos gerados por mês', 'premissa de exemplo', 150],
  ['erroHoje', '% com modelo desatualizado hoje', 'premissa de exemplo', 8],
  ['erroHub', '% com modelo desatualizado no hub', 'só a versão vigente aparece', 1],
  ['minRet', 'Minutos de retrabalho por erro', 'premissa de exemplo', 45],
  ['custo', 'Custo da hora (R$)', 'opcional', 0],
];
$('#fields').innerHTML = PREM.map(p => `<div class="fld"><label for="p_${p[0]}">${p[1]}<small>${p[2]}</small></label><input id="p_${p[0]}" type="number" min="0" step="any" value="${p[3]}"></div>`).join('');
const num = k => Math.max(0, parseFloat($('#p_' + k).value) || 0);
const f0 = n => Math.round(n).toLocaleString('pt-BR');
function calc() {
  const busca = num('pessoas') * num('buscas') * Math.max(0, num('minHoje') - num('minHub')) / 60;
  const errosEv = num('docs') * Math.max(0, num('erroHoje') - num('erroHub')) / 100;
  const retr = errosEv * num('minRet') / 60;
  const mes = busca + retr, ano = mes * 12, custo = num('custo');
  $('#res').innerHTML =
    `<div class="kpi"><small>Horas por mês em buscas</small><b>${f0(busca)}</b></div>` +
    `<div class="kpi"><small>Horas por mês em retrabalho</small><b>${f0(retr)}</b></div>` +
    `<div class="kpi ok"><small>Horas poupadas por ano</small><b>${f0(ano)}</b></div>` +
    `<div class="kpi"><small>Documentos corrigidos por mês</small><b>${f0(errosEv)}</b></div>` +
    (custo > 0 ? `<div class="kpi ok" style="grid-column:1/-1"><small>Valor estimado por ano</small><b>R$ ${f0(ano * custo)}</b></div>` : '');
}
document.querySelectorAll('#fields input').forEach(i => i.oninput = calc);
$('#t_cat').onclick = () => { $('#v_cat').classList.remove('hide'); $('#v_imp').classList.add('hide'); $('#t_cat').classList.add('on'); $('#t_imp').classList.remove('on') };
$('#t_imp').onclick = () => { $('#v_imp').classList.remove('hide'); $('#v_cat').classList.add('hide'); $('#t_imp').classList.add('on'); $('#t_cat').classList.remove('on') };
kpis(); chips(); draw(); calc();
