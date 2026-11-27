// Executa o motor Python (Pyodide) fora da thread da página.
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
  for (const f of files) {
    const txt = await (await fetch("py/" + f)).text();
    py.FS.writeFile("/pkg/" + f, txt);
  }
  py.runPython("import sys; sys.path.insert(0, '/pkg'); import bridge");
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
    if (m.t === "processar") {
      py.runPython("bridge.reset()");
      put("espelho.pdf", m.espelho); put("parecer.pdf", m.parecer);
      py.globals.set("NE", m.ne); py.globals.set("NP", m.np);
      out = JSON.parse(py.runPython("bridge.processar(NE, NP)"));
      if (out.ok) { out.xlsx = get("planilha.xlsx"); xfer.push(out.xlsx); }
    } else if (m.t === "importar") {
      put("revisada.xlsx", m.xlsx);
      out = JSON.parse(py.runPython("bridge.importar()"));
    } else if (m.t === "gerar") {
      if (m.modelo) put("modelo.docx", m.modelo);
      out = JSON.parse(py.runPython("bridge.gerar()"));
      if (out.ok) { out.docx = get("contestacao.docx"); xfer.push(out.docx); }
    }
    postMessage({ t: "done", id: m.id, out }, xfer);
  } catch (e) {
    postMessage({ t: "done", id: m.id, out: { ok: false, erro: "Erro interno: " + e } });
  }
};
