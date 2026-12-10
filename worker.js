// Executa o motor Python (Pyodide) fora da thread da página. 100% estático: funciona no GitHub Pages.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
importScripts(PYODIDE + "pyodide.js");
let py, ready;
const say = (m, p) => postMessage({ t: "status", m, p });

async function init() {
  say("Carregando o motor Python (na primeira vez pode levar 1 a 2 minutos)…", 6);
  py = await loadPyodide({ indexURL: PYODIDE });
  say("Instalando bibliotecas…", 38);
  await py.loadPackage(["micropip", "lxml", "cryptography", "Pillow", "typing-extensions"]);
  await py.runPythonAsync(`
import micropip
await micropip.install(["et-xmlfile", "charset-normalizer", "openpyxl==3.1.5", "python-docx==1.2.0", "pdfminer.six==20260107", "pdfplumber==0.11.10"], deps=False)
`);
  say("Carregando o FI DocFlow…", 78);
  const files = await (await fetch("py/files.json")).json();
  py.FS.mkdirTree("/pkg/docflow");
  for (const f of files) py.FS.writeFile("/pkg/" + f, await (await fetch("py/" + f)).text());
  py.FS.mkdirTree("/pkg/model"); py.FS.mkdirTree("/tmp/job");
  const modelo = await (await fetch("model/modelo_contestacao.docx")).arrayBuffer();   // modelo Word base (binário)
  py.FS.writeFile("/pkg/model/modelo_contestacao.docx", new Uint8Array(modelo));
  const mv = await (await fetch("model/mover_relatorio_template_v3.xlsx")).arrayBuffer();   // template oficial MOVER
  py.FS.writeFile("/pkg/model/mover_relatorio_template_v3.xlsx", new Uint8Array(mv));
  py.runPython("import sys; sys.path.insert(0, '/pkg'); import bridge");
  py.globals.set("REPORT", m => say(m));
  say("Pronto.", 100);
}
ready = init().catch(e => postMessage({ t: "fatal", m: String(e) }));

const put = (name, buf) => py.FS.writeFile("/tmp/job/" + name, new Uint8Array(buf));
const get = name => { const b = py.FS.readFile("/tmp/job/" + name); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };

onmessage = async ev => {
  const m = ev.data;
  try {
    await ready;
    let out = {}, xfer = [];
    if (m.t === "extrair") {
      py.runPython("bridge.reset()");
      put("espelho.pdf", m.pdf); py.globals.set("NE", m.nome);
      out = JSON.parse(py.runPython("bridge.extrair(NE, REPORT)"));
      if (out.ok) { out.xlsx = get("dados.xlsx"); out.zip = get("dados_csv.zip"); xfer.push(out.xlsx, out.zip); }
    } else if (m.t === "importar") {
      const ext = (m.nome.match(/\.[A-Za-z0-9]+$/) || [".xlsx"])[0].toLowerCase();
      put("revisada" + ext, m.buf); py.globals.set("NF", m.nome);
      out = JSON.parse(py.runPython("bridge.importar(NF)"));
    } else if (m.t === "gerar") {
      if (m.modelo) put("modelo.docx", m.modelo);
      let logoName = null;
      if (m.logo) { const e = (m.logoNome.match(/\.[A-Za-z0-9]+$/) || [".png"])[0].toLowerCase(); logoName = "logo" + e; put(logoName, m.logo); }
      py.globals.set("TODOS", !!m.todos); py.globals.set("TM", !!m.modelo); py.globals.set("LG", logoName);
      out = JSON.parse(py.runPython("bridge.gerar(TODOS, TM, LG)"));
      if (out.ok) { out.docx = get("contestacao.docx"); xfer.push(out.docx); }
    } else if (m.t === "mv_modelo") {
      py.runPython("bridge.reset()"); py.globals.set("EX", !!m.exemplo);
      out = JSON.parse(py.runPython("bridge.mover_modelo(EX)"));
      if (out.ok) { out.xlsx = get("coleta.xlsx"); xfer.push(out.xlsx); }
    } else if (m.t === "mv_conferir") {
      put("mover_in.xlsx", m.buf); py.globals.set("NF", m.nome);
      out = JSON.parse(py.runPython("bridge.mover_conferir(NF)"));
    } else if (m.t === "mv_gerar") {
      out = JSON.parse(py.runPython("bridge.mover_gerar()"));
      if (out.ok) { out.zip = get("mover.zip"); xfer.push(out.zip); }
    } else if (m.t === "mv_oficiais") {
      py.runPython("bridge.reset()");
      m.itens.forEach((it, i) => { put("of_" + i + ".xlsx", it.buf); py.FS.writeFile("/tmp/job/of_" + i + ".name", it.nome); });
      py.globals.set("NN", m.itens.length);
      out = JSON.parse(py.runPython("bridge.mover_oficiais(NN)"));
      if (out.ok) { out.xlsx = get("coleta.xlsx"); xfer.push(out.xlsx); }
    } else if (m.t === "mv_revisar") {
      py.globals.set("JS", m.json); out = JSON.parse(py.runPython("bridge.mover_revisar(JS)"));
    } else if (m.t === "mv_arquivo") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)"); py.globals.set("JS", m.json);
      out = JSON.parse(py.runPython("bridge.mover_arquivo(JS)"));
      if (out.ok) { out.xlsx = get("mover.xlsx"); xfer.push(out.xlsx); }
    } else if (m.t === "mv_lote") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)"); py.globals.set("JS", m.json);
      out = JSON.parse(py.runPython("bridge.mover_lote(JS)"));
      if (out.ok) { out.zip = get("lote.zip"); xfer.push(out.zip); }
    } else if (m.t === "mv_abrir") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)"); put("oficial.xlsx", m.buf);
      out = JSON.parse(py.runPython("bridge.mover_abrir()"));
    } else if (m.t === "situacao") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)"); put("situacao.pdf", m.pdf);
      out = JSON.parse(py.runPython("bridge.situacao_ler()"));
    } else if (m.t === "situacao_resumo") {
      py.globals.set("JS", m.json); out = JSON.parse(py.runPython("bridge.aplicar_situacao_resumo(JS)"));
      if (out.ok) { out.xlsx = get("dados.xlsx"); out.zip = get("dados_csv.zip"); xfer.push(out.xlsx, out.zip); }
    } else if (m.t === "cron_conferir") {
      py.globals.set("JS", m.json); out = JSON.parse(py.runPython("bridge.cronograma_conferir(JS)"));
    } else if (m.t === "cron") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)"); py.globals.set("JS", m.json);
      let lg = null; if (m.logo) { const e = (m.logoNome.match(/\.[A-Za-z0-9]+$/) || [".png"])[0].toLowerCase(); lg = "logo_cron" + e; put(lg, m.logo); }
      py.globals.set("LG", lg); out = JSON.parse(py.runPython("bridge.cronograma(JS, LG)"));
      if (out.ok) { out.xlsx = get("cronograma.xlsx"); xfer.push(out.xlsx); }
    } else if (m.t === "prc_conferir") {
      py.globals.set("JS", m.json); out = JSON.parse(py.runPython("bridge.prestacao_conferir(JS)"));
    } else if (m.t === "prc_xlsx") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)"); py.globals.set("JS", m.json);
      out = JSON.parse(py.runPython("bridge.prestacao_xlsx(JS)"));
      if (out.ok) { out.xlsx = get("prestacao.xlsx"); xfer.push(out.xlsx); }
    } else if (m.t === "prc_docx") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)"); py.globals.set("JS", m.json);
      out = JSON.parse(py.runPython("bridge.prestacao_docx(JS)"));
      if (out.ok) { out.docx = get("prestacao.docx"); xfer.push(out.docx); }
    } else if (m.t === "prc_doc") {
      py.runPython("import os; os.makedirs('/tmp/job', exist_ok=True)");
      const ex = (m.nome.match(/\.[A-Za-z0-9]+$/) || [".pdf"])[0].toLowerCase(); put("doc" + ex, m.buf);
      py.globals.set("NF", m.nome); py.globals.set("TP", m.tipo || ""); py.globals.set("CX", m.ctx || "{}");
      out = JSON.parse(py.runPython("bridge.prestacao_documento(NF, TP, CX)"));
    } else if (m.t === "prc_conciliar") {
      py.globals.set("JS", m.json); out = JSON.parse(py.runPython("bridge.prestacao_conciliar(JS)"));
    } else if (m.t === "rh") {
      out = JSON.parse(py.runPython("bridge.rh()"));
      if (out.ok) { out.xlsx = get("planilha_rh.xlsx"); xfer.push(out.xlsx); }
    }
    postMessage({ t: "done", id: m.id, out }, xfer);
  } catch (e) {
    postMessage({ t: "done", id: m.id, out: { ok: false, erro: "Erro interno: " + e } });
  }
};
