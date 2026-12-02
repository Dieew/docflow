// Executa o motor Python (Pyodide) fora da thread da página. 100% estático: funciona no GitHub Pages.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
importScripts(PYODIDE + "pyodide.js");
let py, ready;
const say = m => postMessage({ t: "status", m });

async function init() {
  say("Carregando o motor Python (na primeira vez pode levar 1 a 2 minutos)…");
  py = await loadPyodide({ indexURL: PYODIDE });
  say("Instalando bibliotecas…");
  await py.loadPackage(["micropip", "lxml", "cryptography", "Pillow", "typing-extensions"]);
  await py.runPythonAsync(`
import micropip
await micropip.install(["et-xmlfile", "charset-normalizer", "openpyxl==3.1.5", "python-docx==1.2.0", "pdfminer.six==20260107", "pdfplumber==0.11.10"], deps=False)
`);
  say("Carregando o FI DocFlow…");
  const files = await (await fetch("py/files.json")).json();
  py.FS.mkdirTree("/pkg/docflow");
  for (const f of files) py.FS.writeFile("/pkg/" + f, await (await fetch("py/" + f)).text());
  py.FS.mkdirTree("/pkg/model");
  const modelo = await (await fetch("model/modelo_contestacao.docx")).arrayBuffer();   // modelo Word base (binário)
  py.FS.writeFile("/pkg/model/modelo_contestacao.docx", new Uint8Array(modelo));
  py.runPython("import sys; sys.path.insert(0, '/pkg'); import bridge");
  py.globals.set("REPORT", m => say(m));
  say("Pronto.");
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
    } else if (m.t === "rh") {
      out = JSON.parse(py.runPython("bridge.rh()"));
      if (out.ok) { out.xlsx = get("planilha_rh.xlsx"); xfer.push(out.xlsx); }
    }
    postMessage({ t: "done", id: m.id, out }, xfer);
  } catch (e) {
    postMessage({ t: "done", id: m.id, out: { ok: false, erro: "Erro interno: " + e } });
  }
};
