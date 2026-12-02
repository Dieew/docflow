"""Mapeamento entre colunas/abas da planilha e pontos do Word (bookmarks, {{campos}} e marcadores de bloco)."""
# bookmark do Word -> chave da aba Resumo (nomes alternativos aceitos, sem distinção de maiúsculas)
BOOKMARKS = {
    "bm_empresa": "empresa_word", "empresa": "empresa_word", "razao_social": "empresa_word", "nome_empresa": "empresa_word",
    "bm_cnpj": "cnpj_word", "cnpj": "cnpj_word",
    "bm_ano_base": "ano_base", "ano_base": "ano_base", "anobase": "ano_base",
    "bm_num_parecer": "numero_parecer", "numero_parecer": "numero_parecer", "n_parecer": "numero_parecer",
    "bm_lote": "lote", "lote": "lote",
    "bm_endereco": "endereco", "endereco": "endereco",
    "bm_responsavel": "responsavel", "responsavel": "responsavel",
    "bm_data": "data_documento", "data_documento": "data_documento",
}
# {{CAMPO}} no texto -> chave do Resumo
PLACEHOLDERS = {"EMPRESA": "empresa_word", "CNPJ": "cnpj_word", "ANO_BASE": "ano_base", "NUM_PARECER": "numero_parecer",
                "LOTE": "lote", "ENDERECO": "endereco", "RESPONSAVEL": "responsavel", "DATA": "data_documento"}
# marcador de bloco -> (aba, título da seção)
BLOCKS = [("BLOCO_PROJETOS", "Projetos", "Projetos contestados"), ("BLOCO_RH", "RH", "Recursos humanos"),
          ("BLOCO_TERCEIROS", "Terceiros", "Serviços de terceiros"), ("BLOCO_MATERIAIS", "Materiais", "Materiais de consumo"),
          ("BLOCO_BENS", "Bens e Equipamentos", "Bens e equipamentos"), ("BLOCO_OUTROS", "Outros Dispêndios", "Outros dispêndios"),
          ("BLOCO_TOTAIS", "Incentivos e Totais", "Quadro consolidado de valores"), ("BLOCO_ANEXOS", "Documentos", "Relação de anexos")]
LEFTOVER = r"XXXX|Aaa\b|\{\{|\}\}|\b(?:PRJ|TER|MAT|BEM|DSP)-\d{3}|\bRH-\d{3}|\[COMPLETAR|\[inserir|<inserir|Texto orientativo|Preencher aqui"
