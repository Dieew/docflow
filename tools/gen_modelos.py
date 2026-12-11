#!/usr/bin/env python3
"""Gera modelos.js: biblioteca organizada em pastas (as dez pastas de modelos) e tipos de documento.
Somente Contestação, Relatório anual MOVER, Cronograma técnico e Prestação de contas são ferramentas reais;
os demais itens são modelos ilustrativos. Uso: python3 tools/gen_modelos.py > modelos.js"""
import json, hashlib, sys

PASTAS = [
    ("ativo-intangivel", "Ativo Intangível", "Avaliação, titularidade e licenciamento de ativos de propriedade intelectual."),
    ("ex-tarifario", "Ex-Tarifário", "Pleitos de redução do imposto de importação de bens de capital e de informática."),
    ("finame", "FINAME", "Financiamento de máquinas e equipamentos nacionais credenciados."),
    ("financiamentos", "Financiamentos", "Propostas, acompanhamento e prestação de contas de Finep e BNDES."),
    ("importacao-inovacao", "Importação para Inovação", "Importação de bens e insumos para pesquisa e desenvolvimento."),
    ("insumos-inovacao", "Insumos para Inovação", "Levantamentos, dossiês e documentos de apoio aos projetos do cliente."),
    ("lei-de-informatica", "Lei de Informática (ZFM)", "Relatórios e planos de P&D da Lei de Informática na Zona Franca de Manaus."),
    ("lei-de-tics", "Lei de TICs", "Relatórios e planos de P&D da Lei de Informática fora da Zona Franca."),
    ("lei-do-bem", "Lei do Bem", "Incentivos à inovação tecnológica: relatório anual, dispêndios e contestação."),
    ("mover", "MOVER", "Programa Mobilidade Verde e Inovação: relatório anual e comprovações."),
]

# tipos de documento (subpastas) e as informações que o preenchimento realmente precisa pedir
TIPOS = {
    "Contestações": ["Projetos contestados", "Valores glosados", "Prazo do parecer"],
    "Prestações de contas": ["Contrato", "Período", "Despesas por rubrica"],
    "Relatórios": ["Período", "Valores por rubrica", "Datas dos marcos"],
    "Propostas e planos": ["Valor solicitado", "Prazo de execução", "Contrapartida"],
    "Declarações e termos": ["Razão social e CNPJ", "Data", "Valor declarado"],
    "Cartas e ofícios": ["Destinatário", "Data", "Assunto"],
    "Planilhas e quadros": ["Período", "Valores", "Quantidades"],
    "Contratos e minutas": ["Partes", "Valor", "Vigência"],
    "Laudos e pareceres": ["Objeto avaliado", "Valor apurado", "Data do documento"],
    "Checklists": ["Cliente", "Prazo de entrega"],
    "Dossiês": ["Cliente", "Período", "Documentos incluídos"],
    "Gestão de projetos": ["Projeto", "Datas", "Responsáveis"],
}

R, P, D, C, Q, K, L, CH, DS, G = ("Relatórios", "Propostas e planos", "Declarações e termos", "Cartas e ofícios",
    "Planilhas e quadros", "Contratos e minutas", "Laudos e pareceres", "Checklists", "Dossiês", "Gestão de projetos")
CT, PC = "Contestações", "Prestações de contas"

CAT = {
 "ativo-intangivel": [
  (L, ["Laudo de avaliação de ativo intangível", "Parecer de enquadramento contábil", "Relatório de identificação de ativos"]),
  (K, ["Contrato de licenciamento", "Termo de cessão de direitos", "Contrato de transferência de tecnologia"]),
  (D, ["Declaração de titularidade de PI", "Termo de confidencialidade de projeto"]),
  (Q, ["Quadro de ativos intangíveis", "Planilha de amortização", "Registro de patentes e software"]),
  (R, ["Relatório de mensuração contábil", "Política de gestão de PI"]),
 ],
 "ex-tarifario": [
  (P, ["Pleito de ex-tarifário", "Plano de importação do bem"]),
  (L, ["Laudo técnico do bem", "Parecer de inexistência de similar nacional", "Comparativo técnico com similar nacional"]),
  (D, ["Declaração de investimento", "Termo de responsabilidade técnica"]),
  (Q, ["Quadro de especificações técnicas", "Planilha de valor e NCM"]),
  (CH, ["Checklist do pleito"]),
  (C, ["Ofício de resposta a exigência"]),
 ],
 "finame": [
  (P, ["Pedido de financiamento FINAME", "Plano de aquisição de máquinas"]),
  (D, ["Declaração de conteúdo local", "Declaração de credenciamento do fornecedor"]),
  (Q, ["Cálculo do índice de nacionalização", "Quadro de itens financiados", "Planilha de cotações"]),
  (CH, ["Checklist de contratação FINAME"]),
  (C, ["Carta de solicitação de credenciamento"]),
  (R, ["Relatório de enquadramento do bem"]),
 ],
 "financiamentos": [
  (PC, ["Prestação de contas"]),
  (Q, ["Cronograma técnico", "Cronograma de desembolso", "Demonstrativo de fontes e usos", "Planilha de capacidade de pagamento", "Orçamento detalhado"]),
  (P, ["Proposta de crédito para inovação", "Plano de investimento financiado", "Plano de trabalho", "Carta-consulta", "Proposta de subvenção"]),
  (R, ["Relatório técnico-financeiro parcial", "Relatório técnico-financeiro final", "Relatório de acompanhamento técnico", "Memorial econômico-financeiro"]),
  (D, ["Declaração de garantias", "Declaração de não duplicidade de recursos", "Termo de contrapartida", "Termo de aditamento de crédito"]),
  (C, ["Carta de solicitação de crédito"]),
  (CH, ["Checklist de contratação", "Checklist de prestação de contas"]),
 ],
 "importacao-inovacao": [
  (P, ["Plano de importação para pesquisa"]),
  (D, ["Declaração de uso exclusivo em P&D", "Termo de responsabilidade do importador"]),
  (L, ["Laudo técnico de bem importado", "Parecer de classificação fiscal"]),
  (Q, ["Quadro de itens importados", "Controle de licenças"]),
  (C, ["Ofício à instituição de pesquisa", "Carta de anuência da ICT"]),
  (CH, ["Checklist de importação"]),
  (R, ["Relatório de utilização dos bens importados"]),
 ],
 "insumos-inovacao": [
  (Q, ["Levantamento de projetos de inovação", "Planilha de dispêndios por projeto", "Matriz de elegibilidade", "Quadro de recursos humanos"]),
  (CH, ["Checklist de documentos do cliente", "Checklist de elegibilidade"]),
  (DS, ["Dossiê do cliente", "Capa e índice de dossiê", "Resumo de incentivos utilizados", "Ficha cadastral do cliente"]),
  (C, ["Ofício de solicitação de documentos", "Carta de cobrança de pendências", "Carta de procuração"]),
  (G, ["Ata de reunião", "Briefing de cliente", "Termo de abertura de projeto", "Matriz de riscos", "Relatório mensal de acompanhamento"]),
 ],
 "lei-de-informatica": [
  (R, ["Relatório demonstrativo anual", "Relatório de investimentos em P&D", "Relatório de produtos incentivados"]),
  (P, ["Plano de aplicação em P&D", "Projeto de P&D"]),
  (Q, ["Quadro de investimentos obrigatórios", "Planilha de faturamento incentivado", "Demonstrativo do processo produtivo básico"]),
  (D, ["Declaração de produtos incentivados", "Termo de convênio com instituição de pesquisa"]),
  (CH, ["Checklist de entrega anual"]),
  (L, ["Parecer de auditoria independente"]),
  (C, ["Ofício de resposta a exigência da SUFRAMA"]),
 ],
 "lei-de-tics": [
  (R, ["Relatório demonstrativo anual", "Relatório de dispêndios em P&D", "Relatório de produtos habilitados"]),
  (P, ["Plano de aplicação em P&D", "Projeto de P&D"]),
  (Q, ["Quadro de dispêndios", "Planilha de faturamento incentivado"]),
  (D, ["Declaração de produtos habilitados", "Termo de convênio com instituição de pesquisa"]),
  (CH, ["Checklist de entrega anual"]),
  (L, ["Parecer de auditoria independente"]),
  (C, ["Ofício de resposta a exigência do MCTI"]),
 ],
 "lei-do-bem": [
  (CT, ["Contestação"]),
  (R, ["Relatório anual de P&D", "Relatório de glosas", "Resumo executivo Lei do Bem", "Justificativa técnica por projeto"]),
  (D, ["Declaração de enquadramento", "Declaração de dedicação de RH", "Termo de confidencialidade de projeto", "Anexo de terceiros contratados"]),
  (Q, ["Quadro de dispêndios", "Ficha de profissional de RH", "Plano de contestação por projeto"]),
  (L, ["Parecer interno de elegibilidade", "Memorial descritivo de projeto"]),
  (C, ["Carta de encaminhamento ao MCTI", "Ofício de resposta a exigência"]),
  (CH, ["Checklist de documentos Lei do Bem"]),
  (DS, ["Dossiê de contestação", "Dossiê de projeto de P&D"]),
 ],
 "mover": [
  (R, ["Relatório anual MOVER", "Relatório de comprovação de investimentos"]),
  (P, ["Plano de investimento MOVER", "Memorial de projeto de mobilidade"]),
  (Q, ["Quadro de dispêndios MOVER"]),
  (D, ["Declaração de habilitação", "Termo de compromisso de P&D automotivo"]),
  (C, ["Carta de encaminhamento MOVER"]),
  (CH, ["Checklist de documentos MOVER"]),
 ],
}

REAL = {
 ("lei-do-bem", "Contestação"): dict(pagina="contestacao.html", arquivo="model/modelo_contestacao.docx", versao="v2.3", atualizado="2026-12-02",
    responsavel="Equipe Lei do Bem", mudanca="Tabela de dispêndios no layout oficial; logo na capa",
    historico=[("v2.3", "2026-12-02", "Tabela de dispêndios no layout oficial; logo na capa"), ("v2.2", "2026-11-20", "Geração sem bookmarks"), ("v2.0", "2026-09-10", "Modelo reorganizado por projeto")]),
 ("mover", "Relatório anual MOVER"): dict(pagina="mover.html", arquivo="model/mover_relatorio_template_v3.xlsx", versao="v3.1", atualizado="2026-12-10",
    responsavel="Equipe MOVER", mudanca="Preenchimento por formulário, template oficial v3.1",
    historico=[("v3.1", "2026-12-10", "Preenchimento por formulário, template oficial v3.1")]),
 ("financiamentos", "Cronograma técnico"): dict(pagina="cronograma.html", versao="v1.0", atualizado="2026-12-10",
    responsavel="Equipe de Financiamento", mudanca="Preenchimento por formulário, planilha no layout do modelo",
    historico=[("v1.0", "2026-12-10", "Preenchimento por formulário, planilha no layout do modelo")]),
 ("financiamentos", "Prestação de contas"): dict(pagina="prestacao.html", versao="v1.0", atualizado="2026-12-10",
    responsavel="Equipe de Financiamento", mudanca="Finep e BNDES, subvenção e reembolsável, a partir dos documentos de apoio",
    historico=[("v1.0", "2026-12-10", "Finep e BNDES, subvenção e reembolsável, a partir dos documentos de apoio")]),
}

RESP = {"ativo-intangivel": "Equipe de PI", "ex-tarifario": "Equipe de Comércio Exterior", "finame": "Equipe de Financiamento", "financiamentos": "Equipe de Financiamento",
        "importacao-inovacao": "Equipe de Comércio Exterior", "insumos-inovacao": "Operações de Consultoria", "lei-de-informatica": "Equipe Lei de Informática",
        "lei-de-tics": "Equipe Lei de Informática", "lei-do-bem": "Equipe Lei do Bem", "mover": "Equipe MOVER"}
MUD = ["Ajuste de redação", "Campos reorganizados", "Atualização de referências normativas", "Novo layout de tabela", "Cabeçalho padronizado", "Revisão jurídica incorporada", "Correção de cálculo de totais"]


def h(s, n):
    return int(hashlib.sha1(s.encode()).hexdigest(), 16) % n


def data(s, base=(2026, 2)):
    m = base[1] + h(s + "m", 10)
    d = 1 + h(s + "d", 27)
    return f"{base[0]}-{m:02d}-{d:02d}"


def main():
    out, n = [], 0
    for pid, nome, _ in PASTAS:
        for tipo, nomes in CAT[pid]:
            for nm in nomes:
                n += 1
                key = (pid, nm)
                real = REAL.get(key)
                m = dict(id=f"m{n:03d}", nome=nm, pasta=pid, tipo=tipo, versao="v1.0", status="vigente", responsavel=RESP[pid], fluxo=False)
                if real:
                    m.update(fluxo=True, pagina=real["pagina"], versao=real["versao"], atualizado=real["atualizado"], responsavel=real["responsavel"], mudanca=real["mudanca"],
                             historico=[dict(versao=a, data=b, mudanca=c) for a, b, c in real["historico"]])
                    if real.get("arquivo"):
                        m["arquivo"] = real["arquivo"]
                else:
                    k = nm + pid
                    major = 1 + h(k + "v", 3)
                    minor = h(k + "n", 4)
                    m["versao"] = f"v{major}.{minor}"
                    m["atualizado"] = data(k)
                    m["mudanca"] = MUD[h(k + "c", len(MUD))]
                    hist = [dict(versao=m["versao"], data=m["atualizado"], mudanca=m["mudanca"])]
                    if minor > 0:
                        hist.append(dict(versao=f"v{major}.{minor-1}", data=data(k + "a", (2026, 1)), mudanca=MUD[h(k + "d", len(MUD))]))
                    if major > 1:
                        hist.append(dict(versao=f"v{major-1}.0", data=data(k + "b", (2025, 3)), mudanca="Versão anterior do modelo"))
                    m["historico"] = hist
                    r = h(k + "s", 100)
                    m["status"] = "revisao" if r < 9 else "obsoleto" if r < 15 else "vigente"
                m["campos"] = TIPOS[tipo]
                out.append(m)
    # obsoletos apontam para um sucessor vigente de mesmo nome quando existir; senão, voltam a vigentes
    byname = {}
    for m in out:
        byname.setdefault((m["pasta"], m["tipo"]), []).append(m)
    for m in out:
        if m["status"] == "obsoleto":
            irm = [x for x in byname[(m["pasta"], m["tipo"])] if x is not m and x["status"] == "vigente"]
            if irm:
                m["substituto"] = irm[0]["id"]
            else:
                m["status"] = "vigente"
    pastas = [dict(id=p, nome=nm, descricao=ds) for p, nm, ds in PASTAS]
    sys.stdout.write("const PASTAS = " + json.dumps(pastas, ensure_ascii=False, indent=1) + ";\n")
    sys.stdout.write("const TIPOS = " + json.dumps(list(TIPOS), ensure_ascii=False) + ";\n")
    sys.stdout.write("const MODELOS = " + json.dumps(out, ensure_ascii=False, indent=1) + ";\n")


main()
