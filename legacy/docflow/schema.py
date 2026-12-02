"""Fonte única da estrutura do Excel (usada na geração e na importação)."""
# (chave, cabeçalho, tipo, largura) – tipo: x = extraído/bloqueado, c = editável pelo consultor
def _c(k, h, w=18): return (k, h, "c", w)
def _x(k, h, w=16): return (k, h, "x", w)

_REV = [_c("status", "Status da revisão", 16), _c("incluir", "Incluir no Word", 10)]
_JUS = [_c("justificativa", "Justificativa do Consultor", 60)]
_OBS = [_c("obs", "Observações do consultor", 34)]

SHEETS = {
"Projetos": [_x("id", "ID do projeto", 10), _x("numero", "Nº do projeto", 9), _x("nome", "Nome do projeto", 34), _x("classificacao", "Classificação de PD&I", 20),
  _x("natureza", "Natureza da inovação", 16), _x("area", "Área tecnológica", 20), _x("continuidade", "Continuidade", 14), _x("data_inicio", "Data de início", 12),
  _x("data_termino", "Data de término", 12), _x("objetivo", "Objetivo", 40), _x("descricao", "Descrição geral", 40),
  _x("elemento_novo", "Elemento tecnologicamente novo ou inovador", 40), _x("barreira", "Barreira ou desafio tecnológico", 40),
  _x("incerteza", "Incerteza tecnológica", 40), _x("metodologia", "Metodologia", 40), _x("atividades", "Atividades realizadas", 40),
  _x("testes", "Testes e validações", 36), _x("resultados", "Resultados alcançados", 36), _x("resultados_nao", "Resultados não alcançados", 30),
  _x("dificuldades", "Dificuldades", 30), _x("riscos", "Riscos tecnológicos", 30), _x("conhecimentos", "Conhecimentos adquiridos", 30),
  _x("situacao", "Situação do projeto", 20), _x("enquadramento", "Enquadramento no parecer", 22), _x("obs_parecer", "Observação do parecer", 40),
  _x("motivo", "Motivo da não recomendação", 40), _x("valor_declarado", "Valor declarado do projeto", 16), _x("valor_glosado", "Valor glosado do projeto", 16),
  _x("pagina", "Página inicial no Espelho", 10), _x("pagina_parecer", "Página de origem no parecer", 10), _x("confianca", "Confiança da extração", 11),
  *_REV, _x("sugestao", "Sugestão inicial do sistema", 44), _c("aprovar_sugestao", "Aprovar sugestão (Sim/Não)", 12), *_JUS],
"RH": [_x("id", "ID do item", 10), _x("item", "Nº do item", 8), _x("id_projeto", "ID do projeto", 10), _x("projeto", "Nº do projeto", 8),
  _x("cpf", "CPF", 15), _x("nome", "Nome completo", 28), _x("cargo", "Cargo ou função", 22), _x("titulacao", "Titulação", 16), _x("formacao", "Formação", 20),
  _x("vinculo", "Tipo de vínculo", 14), _x("dedicacao", "Dedicação", 12), _x("horas", "Qtd. anual de horas", 10), _x("periodo", "Período de atuação", 16),
  _x("atividade", "Atividade declarada", 40), _x("remuneracao", "Remuneração considerada", 15), _x("encargos", "Encargos", 13), _x("valor_total", "Valor total declarado", 15),
  _x("situacao_parecer", "Situação no parecer", 20), _x("motivo", "Motivo da contestação", 40), _x("valor_glosado", "Valor glosado", 14),
  _x("docs_sugeridos", "Documentos sugeridos", 40), _c("docs_recebidos", "Documentos recebidos", 30), _x("pagina", "Página de origem", 9),
  _x("confianca", "Confiança da extração", 11), *_REV, *_JUS, *_OBS],
"Terceiros": [_x("id", "ID do item", 10), _x("item", "Nº do item no FormP&D", 9), _x("id_projeto", "ID do projeto", 10), _x("projeto", "Nº do projeto", 8),
  _x("categoria", "Categoria do terceiro", 26), _x("razao", "Razão social ou nome", 30), _x("cnpj_cpf", "CNPJ ou CPF", 18), _x("descricao", "Descrição declarada do serviço", 40),
  _x("atividade", "Atividade executada", 30), _x("etapa", "Etapa do projeto", 18), _x("periodo", "Período de execução", 16), _x("quantidade", "Quantidade", 9),
  _x("unidade", "Unidade", 9), _x("valor_unit", "Valor unitário", 14), _x("valor_total", "Valor total declarado", 15), _x("nf", "Documento fiscal informado", 16),
  _x("situacao_parecer", "Situação no parecer", 20), _x("motivo", "Motivo da contestação", 40), _x("valor_glosado", "Valor glosado", 14),
  _c("necessidade", "Necessidade técnica do serviço", 34), _c("vinculo_barreira", "Vínculo com a barreira tecnológica", 34),
  _c("responsabilidade", "Responsabilidade mantida pela beneficiária", 30), _x("docs_sugeridos", "Documentos sugeridos", 40),
  _c("rec_contrato", "Contrato/proposta recebido", 12), _c("rec_nf", "Nota fiscal recebida", 12), _c("rec_pagto", "Comprovante de pagamento recebido", 12),
  _c("rec_memoria", "Memória de cálculo recebida", 12), _c("rec_timesheet", "Timesheet recebido", 12), _c("rec_entregavel", "Entregáveis recebidos", 12),
  _c("rec_aceite", "Evidência de aceite recebida", 12), _x("pagina", "Página do Espelho", 9), _x("pagina_parecer", "Página do parecer", 9),
  _x("confianca", "Confiança da extração", 11), *_REV, *_JUS, *_OBS],
"Materiais": [_x("id", "ID do item", 10), _x("item", "Nº do item", 8), _x("id_projeto", "ID do projeto", 10), _x("projeto", "Nº do projeto", 8),
  _x("descricao", "Descrição do material", 36), _x("finalidade", "Finalidade declarada", 30), _x("quantidade", "Quantidade", 9), _x("unidade", "Unidade", 9),
  _x("valor_unit", "Valor unitário", 14), _x("valor_total", "Valor total", 15), _x("fornecedor", "Fornecedor", 26), _x("periodo", "Período de utilização", 16),
  _x("situacao_parecer", "Situação no parecer", 20), _x("motivo", "Motivo da contestação", 40), _x("valor_glosado", "Valor glosado", 14),
  _x("docs_sugeridos", "Documento sugerido", 36), _c("evidencia", "Evidência recebida", 28), _x("pagina", "Página de origem", 9), _x("confianca", "Confiança", 11),
  *_REV, *_JUS, *_OBS],
"Bens e Equipamentos": [_x("id", "ID do item", 10), _x("item", "Nº do item", 8), _x("id_projeto", "ID do projeto", 10), _x("projeto", "Nº do projeto", 8),
  _x("descricao", "Descrição do bem", 36), _x("tipo", "Tipo", 22), _x("fornecedor", "Fornecedor", 26), _x("data_aquisicao", "Data de aquisição", 12),
  _x("valor_total", "Valor de aquisição", 15), _x("periodo", "Período de utilização", 16), _x("percentual_uso", "% de utilização em PD&I", 11),
  _x("depreciacao", "Depreciação/amortização declarada", 15), _x("valor_considerado", "Valor considerado", 15), _x("situacao_parecer", "Situação no parecer", 20),
  _x("motivo", "Motivo da contestação", 40), _x("valor_glosado", "Valor glosado", 14), _x("docs_sugeridos", "Documentos sugeridos", 36),
  _c("evidencia", "Evidências recebidas", 28), _x("pagina", "Página de origem", 9), _x("confianca", "Confiança", 11), *_REV, *_JUS, *_OBS],
"Outros Dispêndios": [_x("id", "ID do item", 10), _x("item", "Nº do item", 8), _x("id_projeto", "ID do projeto", 10), _x("projeto", "Nº do projeto", 8),
  _x("categoria", "Categoria", 26), _x("subcategoria", "Subcategoria", 20), _x("beneficiario", "Beneficiário", 28), _x("cnpj_cpf", "CNPJ ou CPF", 18), _x("pais", "País", 10),
  _x("descricao", "Descrição", 36), _x("finalidade", "Finalidade", 28), _x("periodo", "Período", 16), _x("quantidade", "Quantidade", 9), _x("unidade", "Unidade", 9),
  _x("valor_unit", "Valor unitário", 14), _x("valor_total", "Valor total", 15), _x("situacao_parecer", "Situação no parecer", 20), _x("motivo", "Motivo da contestação", 40),
  _x("valor_glosado", "Valor glosado", 14), _x("docs_sugeridos", "Documentos sugeridos", 36), _c("evidencia", "Evidências recebidas", 28),
  _x("pagina", "Página de origem", 9), _x("confianca", "Confiança da extração", 11), *_REV, *_JUS, *_OBS],
"Incentivos e Totais": [_x("id", "ID", 9), _x("rotulo", "Total / incentivo", 44), _x("valor_espelho", "Valor extraído do Espelho", 18), _x("valor_parecer", "Valor extraído do parecer", 18),
  _x("valor_calculado", "Soma calculada dos itens", 18), _x("diferenca", "Diferença encontrada", 16), _x("status_validacao", "Status de validação", 16),
  _x("pagina", "Página", 8), _c("incluir", "Incluir no Word", 10), _c("obs", "Observações do consultor", 34)],
"Validações": [_x("id", "ID da validação", 10), _x("tipo", "Tipo", 30), _x("criticidade", "Criticidade", 12), _x("fonte", "Fonte", 12), _x("relacionado", "Projeto ou item relacionado", 22),
  _x("descricao", "Descrição da divergência", 60), _x("valor_espelho", "Valor do Espelho", 15), _x("valor_parecer", "Valor do parecer", 15), _x("valor_calculado", "Valor calculado", 15),
  _x("pagina", "Página de origem", 10), _x("acao", "Ação recomendada", 40), _c("responsavel", "Responsável pela revisão", 20), _c("status", "Status", 14),
  _c("obs", "Observação", 30), _c("data_tratamento", "Data de tratamento", 14)],
"Documentos": [_x("id", "ID", 9), _x("id_item", "ID do item", 10), _x("projeto", "Projeto", 8), _x("categoria", "Categoria", 22), _x("item", "Item", 8), _x("relacionado", "Empresa ou pessoa relacionada", 30),
  _x("motivo", "Motivo da solicitação", 44), _x("documento", "Documento necessário", 40), _x("obrigatoriedade", "Obrigatório/recomendável", 16),
  _c("recebido", "Recebido (Sim/Não)", 12), _c("arquivo", "Nome do arquivo recebido", 30), _c("validade", "Validade da evidência", 14), _c("obs", "Observação", 30), _c("responsavel", "Responsável pela conferência", 22)],
}
ITEM_SHEETS = ["RH", "Terceiros", "Materiais", "Bens e Equipamentos", "Outros Dispêndios"]
MONEY = {"valor_declarado", "valor_glosado", "valor_unit", "valor_total", "remuneracao", "encargos", "valor_considerado", "valor_espelho",
         "valor_parecer", "valor_calculado", "diferenca", "depreciacao"}
STATUS_LIST = ["Pendente", "Em revisão", "Revisado", "Revisão obrigatória", "Não se aplica"]
SIM_NAO = ["Sim", "Não"]

RESUMO = [  # (chave, rótulo, editável)
 ("processamento_id", "ID do processamento", False), ("arq_espelho", "Arquivo do Espelho FormP&D", False), ("arq_parecer", "Arquivo do parecer", False),
 ("razao_espelho", "Razão social (Espelho)", False), ("razao_parecer", "Razão social (parecer)", False), ("cnpj_espelho", "CNPJ (Espelho)", False),
 ("cnpj_parecer", "CNPJ (parecer)", False), ("ano_base", "Ano-base", False), ("numero_parecer", "Número do parecer", False), ("data_parecer", "Data do parecer", False),
 ("n_projetos", "Quantidade de projetos encontrada", False), ("n_contestados", "Quantidade de itens contestados", False), ("valor_declarado", "Valor total declarado", False),
 ("valor_glosado", "Valor total glosado", False), ("valor_recomendado", "Valor total recomendado", False), ("status_geral", "Status geral da extração", False),
 ("n_pendencias", "Quantidade de pendências", False),
 ("empresa_word", "Razão social para o Word", True), ("cnpj_word", "CNPJ para o Word", True), ("endereco", "Endereço da empresa", True),
 ("responsavel", "Responsável / consultor", True), ("lote", "Lote", True), ("data_documento", "Data do documento", True),
]
