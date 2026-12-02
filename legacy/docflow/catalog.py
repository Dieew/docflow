"""Catálogo GENÉRICO de rótulos e categorias. Serve só para LOCALIZAR campos; nunca fornece valores."""
import re
from .util import norm

# rótulos de campos de projeto (chave canônica -> variações normalizadas, sem acento)
PROJECT_LABELS = {
 "nome": ["nome do projeto", "nome da atividade de pd&i", "nome da atividade", "titulo do projeto", "titulo da atividade", "nome do projeto/atividade"],
 "classificacao": ["classificacao da atividade", "classificacao da atividade de pd&i", "tipo de pd&i", "tipo da atividade", "natureza da atividade", "tipo de pesquisa"],
 "natureza": ["natureza da inovacao", "tipo de inovacao", "natureza do projeto", "natureza"],
 "area": ["area do projeto", "area tecnologica", "linha tecnologica", "area/linha tecnologica", "area de conhecimento", "area"],
 "continuidade": ["projeto em continuidade", "continuidade", "projeto de continuacao", "atividade de continuidade", "continuidade de projeto de anos anteriores"],
 "data_inicio": ["data de inicio", "data inicio", "inicio do projeto", "inicio"],
 "data_termino": ["data de termino", "previsao de termino", "termino do projeto", "data de termino prevista", "data prevista de termino", "termino"],
 "objetivo": ["objetivo do projeto", "objetivo da atividade", "objetivo geral", "objetivo"],
 "descricao": ["descricao geral", "descricao do projeto", "descricao da atividade de pd&i", "descricao da atividade", "resumo do projeto", "descricao"],
 "elemento_novo": ["elemento tecnologicamente novo ou inovador", "elemento tecnologicamente novo", "elemento novo ou inovador", "inovacao tecnologica", "descricao do elemento tecnologicamente novo"],
 "barreira": ["descricao da barreira ou desafio tecnologico superavel", "barreira ou desafio tecnologico superavel", "barreira ou desafio tecnologico", "barreira tecnologica", "desafio tecnologico superavel", "desafio tecnologico"],
 "incerteza": ["incerteza tecnologica", "descricao da incerteza tecnologica", "incertezas tecnologicas"],
 "metodologia": ["metodologia e metodos utilizados", "metodologia utilizada", "metodos utilizados", "metodologia"],
 "atividades": ["atividades realizadas no ano-base", "atividades realizadas no ano base", "atividades de pd&i realizadas", "descricao das atividades realizadas", "atividades desenvolvidas", "atividades realizadas"],
 "testes": ["testes e validacoes realizados", "testes e validacoes", "testes realizados", "validacoes realizadas"],
 "resultados": ["resultados alcancados", "resultados obtidos"],
 "resultados_nao": ["resultados nao alcancados", "resultados nao obtidos"],
 "dificuldades": ["dificuldades encontradas", "dificuldades"],
 "riscos": ["riscos tecnologicos", "riscos"],
 "conhecimentos": ["conhecimentos adquiridos", "conhecimento adquirido"],
 "situacao": ["situacao do projeto ao final do periodo", "situacao ao final do periodo", "situacao do projeto", "situacao final"],
}
PROJECT_TEXT_FIELDS = ["objetivo", "descricao", "elemento_novo", "barreira", "incerteza", "metodologia", "atividades",
                       "testes", "resultados", "resultados_nao", "dificuldades", "riscos", "conhecimentos"]

GENERAL_LABELS = {
 "razao_social": ["razao social", "nome empresarial", "nome da empresa", "empresa", "beneficiaria", "pessoa juridica"],
 "cnpj": ["cnpj"],
 "ano_base": ["ano-base", "ano base"],
 "remetente": ["nome do remetente", "remetente", "responsavel pelo envio", "responsavel pela informacao", "responsavel legal"],
 "cpf_remetente": ["cpf do remetente", "cpf do responsavel", "cpf"],
 "expedicao": ["data de expedicao", "data e hora de expedicao", "expedido em", "data de envio", "data da transmissao"],
 "formulario": ["numero do formulario", "n do formulario", "identificador do formulario", "numero de controle", "numero do recibo", "recibo"],
}

# cabeçalhos de tabelas de dispêndios (chave -> variações normalizadas)
COLUMN_HEADERS = {
 "item": ["item", "n item", "no item", "n do item", "numero do item", "seq", "sequencial", "n", "no", "num", "#"],
 "projeto": ["projeto", "n projeto", "no projeto", "numero do projeto", "projeto relacionado", "projeto vinculado", "n do projeto"],
 "cpf": ["cpf"],
 "cnpj_cpf": ["cnpj/cpf", "cpf/cnpj", "cnpj ou cpf", "cnpj", "cpf/cnpj do prestador", "cnpj do fornecedor"],
 "nome": ["nome completo", "nome", "colaborador", "pesquisador", "profissional", "nome do colaborador"],
 "razao": ["razao social/nome", "nome/razao social", "razao social", "prestador", "fornecedor", "beneficiario", "contratada", "prestador de servico", "empresa contratada", "empresa"],
 "cargo": ["cargo/funcao", "cargo ou funcao", "cargo", "funcao"],
 "titulacao": ["titulacao", "titulo", "grau de instrucao", "escolaridade"],
 "formacao": ["area de formacao", "formacao"],
 "vinculo": ["tipo de vinculo", "vinculo", "vinculo empregaticio"],
 "dedicacao": ["dedicacao", "regime de dedicacao", "regime"],
 "horas": ["quantidade de horas", "horas anuais", "total de horas", "qtd horas", "qtd de horas", "horas", "carga horaria"],
 "periodo": ["periodo de atuacao", "periodo de execucao", "periodo de utilizacao", "periodo", "vigencia"],
 "atividade": ["atividades desempenhadas", "atividade desenvolvida", "descricao da atividade", "atividades", "atividade"],
 "descricao": ["descricao do servico", "descricao do item", "descricao do material", "descricao do bem", "especificacao", "servico", "material", "bem", "objeto", "descricao"],
 "quantidade": ["quantidade", "qtde", "qtd"],
 "unidade": ["unidade de medida", "unidade", "unid", "un"],
 "valor_unit": ["valor unitario", "vlr unitario", "preco unitario", "vl unitario"],
 "valor_total": ["valor total declarado", "valor total", "vlr total", "valor do dispendio", "valor declarado", "valor (r$)", "valor r$", "valor", "total"],
 "valor_considerado": ["valor considerado no beneficio", "valor considerado"],
 "remuneracao": ["remuneracao considerada", "remuneracao", "salario"],
 "encargos": ["encargos sociais", "encargos"],
 "nf": ["documento fiscal", "nota fiscal", "nf-e", "nf"],
 "data_aquisicao": ["data de aquisicao", "data aquisicao", "data da aquisicao"],
 "percentual_uso": ["percentual de utilizacao em pd&i", "percentual de utilizacao", "% de utilizacao", "% utilizacao", "% pd&i"],
 "depreciacao": ["depreciacao/amortizacao", "depreciacao declarada", "depreciacao", "amortizacao"],
 "pais": ["pais"],
 "finalidade": ["finalidade declarada", "finalidade"],
 "tipo": ["tipo de bem", "tipo de ativo", "natureza do ativo", "tipo"],
}

# categorias de dispêndio: (chave, aba, rótulo, regex sobre texto sem acento). Ordem = prioridade.
CATEGORIES = [
 ("ter_univ", "Terceiros", "Serviços de terceiros – universidades/ICTs", r"universidade|instituicoes? (?:de pesquisa|cientific)|\bicts?\b"),
 ("ter_mpe", "Terceiros", "Serviços de terceiros – microempresas e EPP", r"microempresa|empresas? de pequeno porte|\bmpe\b|\bepp\b"),
 ("ter_inv", "Terceiros", "Serviços de terceiros – inventor independente", r"inventor independente"),
 ("ter_apoio", "Terceiros", "Serviços de apoio técnico", r"apoio tecnico"),
 ("ter", "Terceiros", "Serviços de terceiros", r"servicos? (?:de|por) terceiros|servicos? contratados|terceiros|prestadores? de servicos?"),
 ("rh", "RH", "Recursos humanos", r"recursos humanos|dispendios com pessoal|pesquisadores? (?:diretamente|contratados)|\bpessoal\b"),
 ("mat", "Materiais", "Materiais de consumo", r"materia(?:l|is) de consumo|insumos"),
 ("intang", "Bens e Equipamentos", "Bens intangíveis (amortização)", r"intangiveis?|amortizacao de bens"),
 ("deprec", "Bens e Equipamentos", "Depreciação", r"depreciacao"),
 ("bens", "Bens e Equipamentos", "Bens e equipamentos", r"aquisicao de bens|equipamentos|maquinas|aparelhos|instrumentos|bens destinados|bens de capital"),
 ("remessa", "Outros Dispêndios", "Remessas ao exterior", r"remessas?|exterior"),
 ("pat", "Outros Dispêndios", "Patentes, marcas e cultivares", r"patentes?|marcas?\b|cultivares?"),
 ("art19a", "Outros Dispêndios", "Transferências – Art. 19-A", r"19-?a\b"),
 ("oper", "Outros Dispêndios", "Despesas operacionais", r"despesas? operacionais|custeio"),
]
CAT_BY_KEY = {c[0]: c for c in CATEGORIES}
CAT_RES = [(k, s, l, re.compile(rx)) for k, s, l, rx in CATEGORIES]

def detect_category(text_folded):
    """Retorna (chave, aba, rótulo) da primeira categoria cujo padrão aparece, ou None."""
    for k, s, l, rx in CAT_RES:
        if rx.search(text_folded): return (k, s, l)
    return None

SHEET_PREFIX = {"Projetos": "PRJ", "RH": "RH", "Terceiros": "TER", "Materiais": "MAT",
                "Bens e Equipamentos": "BEM", "Outros Dispêndios": "DSP", "Documentos": "DOC", "Validações": "VAL"}

# documentos sugeridos por categoria (orientativo; o consultor valida)
DOCS_SUGERIDOS = {
 "RH": [("Currículo / diploma", "Recomendável"), ("Contrato de trabalho / ficha de registro", "Obrigatório"), ("Folha de pagamento", "Obrigatório"),
        ("Relatório de atividades", "Obrigatório"), ("Apontamento de horas em PD&I", "Obrigatório"), ("Evidência de participação no projeto", "Recomendável")],
 "Terceiros": [("Contrato ou proposta técnico-comercial", "Obrigatório"), ("Nota fiscal", "Obrigatório"), ("Comprovante de pagamento", "Obrigatório"),
        ("Memória de cálculo", "Recomendável"), ("Timesheet", "Recomendável"), ("Relatório técnico / entregável", "Obrigatório"),
        ("Evidência de aceite", "Recomendável"), ("Demonstração de vínculo com o projeto e a barreira tecnológica", "Obrigatório")],
 "Materiais": [("Nota fiscal", "Obrigatório"), ("Requisição / registro de uso no projeto", "Obrigatório"), ("Demonstração da finalidade em PD&I", "Recomendável")],
 "Bens e Equipamentos": [("Nota fiscal de aquisição", "Obrigatório"), ("Memória de cálculo da depreciação/amortização", "Obrigatório"), ("Registro de uso em PD&I", "Recomendável")],
 "Outros Dispêndios": [("Documento comprobatório do dispêndio", "Obrigatório"), ("Demonstração de vínculo com o projeto", "Recomendável")],
}
