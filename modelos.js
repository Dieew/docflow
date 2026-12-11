const PASTAS = [
 {
  "id": "ativo-intangivel",
  "nome": "Ativo Intangível",
  "descricao": "Avaliação, titularidade e licenciamento de ativos de propriedade intelectual."
 },
 {
  "id": "ex-tarifario",
  "nome": "Ex-Tarifário",
  "descricao": "Pleitos de redução do imposto de importação de bens de capital e de informática."
 },
 {
  "id": "finame",
  "nome": "FINAME",
  "descricao": "Financiamento de máquinas e equipamentos nacionais credenciados."
 },
 {
  "id": "financiamentos",
  "nome": "Financiamentos",
  "descricao": "Propostas, acompanhamento e prestação de contas de Finep e BNDES."
 },
 {
  "id": "importacao-inovacao",
  "nome": "Importação para Inovação",
  "descricao": "Importação de bens e insumos para pesquisa e desenvolvimento."
 },
 {
  "id": "insumos-inovacao",
  "nome": "Insumos para Inovação",
  "descricao": "Levantamentos, dossiês e documentos de apoio aos projetos do cliente."
 },
 {
  "id": "lei-de-informatica",
  "nome": "Lei de Informática (ZFM)",
  "descricao": "Relatórios e planos de P&D da Lei de Informática na Zona Franca de Manaus."
 },
 {
  "id": "lei-de-tics",
  "nome": "Lei de TICs",
  "descricao": "Relatórios e planos de P&D da Lei de Informática fora da Zona Franca."
 },
 {
  "id": "lei-do-bem",
  "nome": "Lei do Bem",
  "descricao": "Incentivos à inovação tecnológica: relatório anual, dispêndios e contestação."
 },
 {
  "id": "mover",
  "nome": "MOVER",
  "descricao": "Programa Mobilidade Verde e Inovação: relatório anual e comprovações."
 }
];
const TIPOS = ["Contestações", "Prestações de contas", "Relatórios", "Propostas e planos", "Declarações e termos", "Cartas e ofícios", "Planilhas e quadros", "Contratos e minutas", "Laudos e pareceres", "Checklists", "Dossiês", "Gestão de projetos"];
const MODELOS = [
 {
  "id": "m001",
  "nome": "Laudo de avaliação de ativo intangível",
  "pasta": "ativo-intangivel",
  "tipo": "Laudos e pareceres",
  "versao": "v1.1",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-07-10",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-07-10",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2026-04-04",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m002",
  "nome": "Parecer de enquadramento contábil",
  "pasta": "ativo-intangivel",
  "tipo": "Laudos e pareceres",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-05-21",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-05-21",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v3.1",
    "data": "2026-01-11",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.0",
    "data": "2025-04-27",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m003",
  "nome": "Relatório de identificação de ativos",
  "pasta": "ativo-intangivel",
  "tipo": "Laudos e pareceres",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-02-03",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-02-03",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v3.2",
    "data": "2026-08-10",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-10-13",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m004",
  "nome": "Contrato de licenciamento",
  "pasta": "ativo-intangivel",
  "tipo": "Contratos e minutas",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-09-21",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-09-21",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.0",
    "data": "2025-07-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Partes",
   "Valor",
   "Vigência"
  ]
 },
 {
  "id": "m005",
  "nome": "Termo de cessão de direitos",
  "pasta": "ativo-intangivel",
  "tipo": "Contratos e minutas",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-04-11",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-04-11",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v3.1",
    "data": "2026-01-05",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2025-05-04",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Partes",
   "Valor",
   "Vigência"
  ]
 },
 {
  "id": "m006",
  "nome": "Contrato de transferência de tecnologia",
  "pasta": "ativo-intangivel",
  "tipo": "Contratos e minutas",
  "versao": "v1.1",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-07-07",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-07-07",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.0",
    "data": "2026-06-01",
    "mudanca": "Novo layout de tabela"
   }
  ],
  "campos": [
   "Partes",
   "Valor",
   "Vigência"
  ]
 },
 {
  "id": "m007",
  "nome": "Declaração de titularidade de PI",
  "pasta": "ativo-intangivel",
  "tipo": "Declarações e termos",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-10-23",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-10-23",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.2",
    "data": "2026-08-25",
    "mudanca": "Cabeçalho padronizado"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m008",
  "nome": "Termo de confidencialidade de projeto",
  "pasta": "ativo-intangivel",
  "tipo": "Declarações e termos",
  "versao": "v1.2",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-08-06",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.2",
    "data": "2026-08-06",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.1",
    "data": "2026-03-19",
    "mudanca": "Correção de cálculo de totais"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m009",
  "nome": "Quadro de ativos intangíveis",
  "pasta": "ativo-intangivel",
  "tipo": "Planilhas e quadros",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-11-18",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-11-18",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.2",
    "data": "2026-03-06",
    "mudanca": "Revisão jurídica incorporada"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m010",
  "nome": "Planilha de amortização",
  "pasta": "ativo-intangivel",
  "tipo": "Planilhas e quadros",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-02-19",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-02-19",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-07-16",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m011",
  "nome": "Registro de patentes e software",
  "pasta": "ativo-intangivel",
  "tipo": "Planilhas e quadros",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-04-11",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-04-11",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-08-06",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m012",
  "nome": "Relatório de mensuração contábil",
  "pasta": "ativo-intangivel",
  "tipo": "Relatórios",
  "versao": "v1.2",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-07-08",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.2",
    "data": "2026-07-08",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.1",
    "data": "2026-01-07",
    "mudanca": "Campos reorganizados"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m013",
  "nome": "Política de gestão de PI",
  "pasta": "ativo-intangivel",
  "tipo": "Relatórios",
  "versao": "v1.2",
  "status": "vigente",
  "responsavel": "Equipe de PI",
  "fluxo": false,
  "atualizado": "2026-09-22",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.2",
    "data": "2026-09-22",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.1",
    "data": "2026-08-27",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m014",
  "nome": "Pleito de ex-tarifário",
  "pasta": "ex-tarifario",
  "tipo": "Propostas e planos",
  "versao": "v2.3",
  "status": "revisao",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-10-24",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-10-24",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.2",
    "data": "2026-05-25",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-04-11",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m015",
  "nome": "Plano de importação do bem",
  "pasta": "ex-tarifario",
  "tipo": "Propostas e planos",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-06-11",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-06-11",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v1.2",
    "data": "2026-04-12",
    "mudanca": "Revisão jurídica incorporada"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m016",
  "nome": "Laudo técnico do bem",
  "pasta": "ex-tarifario",
  "tipo": "Laudos e pareceres",
  "versao": "v2.0",
  "status": "revisao",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-10-19",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-10-19",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-12-16",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m017",
  "nome": "Parecer de inexistência de similar nacional",
  "pasta": "ex-tarifario",
  "tipo": "Laudos e pareceres",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-07-23",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-07-23",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-12-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m018",
  "nome": "Comparativo técnico com similar nacional",
  "pasta": "ex-tarifario",
  "tipo": "Laudos e pareceres",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-06-03",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-06-03",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.2",
    "data": "2026-03-24",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2025-08-15",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m019",
  "nome": "Declaração de investimento",
  "pasta": "ex-tarifario",
  "tipo": "Declarações e termos",
  "versao": "v2.2",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-05-11",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-05-11",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.1",
    "data": "2026-04-17",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.0",
    "data": "2025-04-18",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m020",
  "nome": "Termo de responsabilidade técnica",
  "pasta": "ex-tarifario",
  "tipo": "Declarações e termos",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-11-12",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-11-12",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v3.1",
    "data": "2026-03-05",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.0",
    "data": "2025-05-18",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m021",
  "nome": "Quadro de especificações técnicas",
  "pasta": "ex-tarifario",
  "tipo": "Planilhas e quadros",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-02-08",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-02-08",
    "mudanca": "Cabeçalho padronizado"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m022",
  "nome": "Planilha de valor e NCM",
  "pasta": "ex-tarifario",
  "tipo": "Planilhas e quadros",
  "versao": "v3.3",
  "status": "obsoleto",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-11-14",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-11-14",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v3.2",
    "data": "2026-02-05",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-06-09",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ],
  "substituto": "m021"
 },
 {
  "id": "m023",
  "nome": "Checklist do pleito",
  "pasta": "ex-tarifario",
  "tipo": "Checklists",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-08-19",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-08-19",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2026-10-22",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-09-27",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m024",
  "nome": "Ofício de resposta a exigência",
  "pasta": "ex-tarifario",
  "tipo": "Cartas e ofícios",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-06-27",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-06-27",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v3.2",
    "data": "2026-10-27",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.0",
    "data": "2025-03-12",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m025",
  "nome": "Pedido de financiamento FINAME",
  "pasta": "finame",
  "tipo": "Propostas e planos",
  "versao": "v1.2",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-10-19",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.2",
    "data": "2026-10-19",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.1",
    "data": "2026-04-05",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m026",
  "nome": "Plano de aquisição de máquinas",
  "pasta": "finame",
  "tipo": "Propostas e planos",
  "versao": "v2.3",
  "status": "revisao",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-06-25",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-06-25",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.2",
    "data": "2026-01-26",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-05-10",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m027",
  "nome": "Declaração de conteúdo local",
  "pasta": "finame",
  "tipo": "Declarações e termos",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-08-25",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-08-25",
    "mudanca": "Revisão jurídica incorporada"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m028",
  "nome": "Declaração de credenciamento do fornecedor",
  "pasta": "finame",
  "tipo": "Declarações e termos",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-07-03",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-07-03",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v3.2",
    "data": "2026-03-22",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-12-05",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m029",
  "nome": "Cálculo do índice de nacionalização",
  "pasta": "finame",
  "tipo": "Planilhas e quadros",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-07-12",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-07-12",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-10-04",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m030",
  "nome": "Quadro de itens financiados",
  "pasta": "finame",
  "tipo": "Planilhas e quadros",
  "versao": "v1.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-07-11",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-07-11",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2026-09-07",
    "mudanca": "Campos reorganizados"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m031",
  "nome": "Planilha de cotações",
  "pasta": "finame",
  "tipo": "Planilhas e quadros",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-02-13",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-02-13",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-09-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m032",
  "nome": "Checklist de contratação FINAME",
  "pasta": "finame",
  "tipo": "Checklists",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-05-16",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-05-16",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.2",
    "data": "2026-07-02",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v1.0",
    "data": "2025-08-09",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m033",
  "nome": "Carta de solicitação de credenciamento",
  "pasta": "finame",
  "tipo": "Cartas e ofícios",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-03-22",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-03-22",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2025-07-15",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m034",
  "nome": "Relatório de enquadramento do bem",
  "pasta": "finame",
  "tipo": "Relatórios",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-06-20",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-06-20",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v3.0",
    "data": "2026-05-20",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-03-24",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m035",
  "nome": "Prestação de contas",
  "pasta": "financiamentos",
  "tipo": "Prestações de contas",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": true,
  "pagina": "prestacao.html",
  "atualizado": "2026-12-10",
  "mudanca": "Finep e BNDES, subvenção e reembolsável, a partir dos documentos de apoio",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-12-10",
    "mudanca": "Finep e BNDES, subvenção e reembolsável, a partir dos documentos de apoio"
   }
  ],
  "campos": [
   "Contrato",
   "Período",
   "Despesas por rubrica"
  ]
 },
 {
  "id": "m036",
  "nome": "Cronograma técnico",
  "pasta": "financiamentos",
  "tipo": "Planilhas e quadros",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": true,
  "pagina": "cronograma.html",
  "atualizado": "2026-12-10",
  "mudanca": "Preenchimento por formulário, planilha no layout do modelo",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-12-10",
    "mudanca": "Preenchimento por formulário, planilha no layout do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m037",
  "nome": "Cronograma de desembolso",
  "pasta": "financiamentos",
  "tipo": "Planilhas e quadros",
  "versao": "v1.2",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-03-03",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.2",
    "data": "2026-03-03",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.1",
    "data": "2026-03-27",
    "mudanca": "Novo layout de tabela"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m038",
  "nome": "Demonstrativo de fontes e usos",
  "pasta": "financiamentos",
  "tipo": "Planilhas e quadros",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-04-12",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-04-12",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2026-06-09",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.0",
    "data": "2025-04-24",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m039",
  "nome": "Planilha de capacidade de pagamento",
  "pasta": "financiamentos",
  "tipo": "Planilhas e quadros",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-10-02",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-10-02",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2026-02-02",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v1.0",
    "data": "2025-11-22",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m040",
  "nome": "Orçamento detalhado",
  "pasta": "financiamentos",
  "tipo": "Planilhas e quadros",
  "versao": "v1.1",
  "status": "obsoleto",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-09-01",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-09-01",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2026-10-20",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ],
  "substituto": "m036"
 },
 {
  "id": "m041",
  "nome": "Proposta de crédito para inovação",
  "pasta": "financiamentos",
  "tipo": "Propostas e planos",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-11-10",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-11-10",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2026-10-09",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2025-12-25",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m042",
  "nome": "Plano de investimento financiado",
  "pasta": "financiamentos",
  "tipo": "Propostas e planos",
  "versao": "v2.2",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-03-08",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-03-08",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.1",
    "data": "2026-08-05",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-03-13",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m043",
  "nome": "Plano de trabalho",
  "pasta": "financiamentos",
  "tipo": "Propostas e planos",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-07-07",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-07-07",
    "mudanca": "Revisão jurídica incorporada"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m044",
  "nome": "Carta-consulta",
  "pasta": "financiamentos",
  "tipo": "Propostas e planos",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-11-14",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-11-14",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v1.0",
    "data": "2025-06-10",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m045",
  "nome": "Proposta de subvenção",
  "pasta": "financiamentos",
  "tipo": "Propostas e planos",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-03-16",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-03-16",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2026-08-26",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.0",
    "data": "2025-10-18",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m046",
  "nome": "Relatório técnico-financeiro parcial",
  "pasta": "financiamentos",
  "tipo": "Relatórios",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-05-18",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-05-18",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.0",
    "data": "2025-10-26",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m047",
  "nome": "Relatório técnico-financeiro final",
  "pasta": "financiamentos",
  "tipo": "Relatórios",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-02-08",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-02-08",
    "mudanca": "Novo layout de tabela"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m048",
  "nome": "Relatório de acompanhamento técnico",
  "pasta": "financiamentos",
  "tipo": "Relatórios",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-11-11",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-11-11",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.0",
    "data": "2026-01-04",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-11-12",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m049",
  "nome": "Memorial econômico-financeiro",
  "pasta": "financiamentos",
  "tipo": "Relatórios",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-09-08",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-09-08",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.0",
    "data": "2025-03-26",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m050",
  "nome": "Declaração de garantias",
  "pasta": "financiamentos",
  "tipo": "Declarações e termos",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-11-08",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-11-08",
    "mudanca": "Correção de cálculo de totais"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m051",
  "nome": "Declaração de não duplicidade de recursos",
  "pasta": "financiamentos",
  "tipo": "Declarações e termos",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-07-05",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-07-05",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.0",
    "data": "2026-03-03",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2025-07-08",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m052",
  "nome": "Termo de contrapartida",
  "pasta": "financiamentos",
  "tipo": "Declarações e termos",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-02-19",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-02-19",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.2",
    "data": "2026-09-21",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-04-24",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m053",
  "nome": "Termo de aditamento de crédito",
  "pasta": "financiamentos",
  "tipo": "Declarações e termos",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-11-11",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-11-11",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.0",
    "data": "2025-08-27",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m054",
  "nome": "Carta de solicitação de crédito",
  "pasta": "financiamentos",
  "tipo": "Cartas e ofícios",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-11-21",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-11-21",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v3.2",
    "data": "2026-08-14",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-08-20",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m055",
  "nome": "Checklist de contratação",
  "pasta": "financiamentos",
  "tipo": "Checklists",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-09-22",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-09-22",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v3.0",
    "data": "2026-10-24",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-12-06",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m056",
  "nome": "Checklist de prestação de contas",
  "pasta": "financiamentos",
  "tipo": "Checklists",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Financiamento",
  "fluxo": false,
  "atualizado": "2026-07-04",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-07-04",
    "mudanca": "Atualização de referências normativas"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m057",
  "nome": "Plano de importação para pesquisa",
  "pasta": "importacao-inovacao",
  "tipo": "Propostas e planos",
  "versao": "v2.2",
  "status": "revisao",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-09-17",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-09-17",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.1",
    "data": "2026-02-17",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-11-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m058",
  "nome": "Declaração de uso exclusivo em P&D",
  "pasta": "importacao-inovacao",
  "tipo": "Declarações e termos",
  "versao": "v3.3",
  "status": "revisao",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-03-03",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-03-03",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.2",
    "data": "2026-02-13",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-06-10",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m059",
  "nome": "Termo de responsabilidade do importador",
  "pasta": "importacao-inovacao",
  "tipo": "Declarações e termos",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-05-17",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-05-17",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.0",
    "data": "2025-11-08",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m060",
  "nome": "Laudo técnico de bem importado",
  "pasta": "importacao-inovacao",
  "tipo": "Laudos e pareceres",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-05-22",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-05-22",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v3.1",
    "data": "2026-07-15",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.0",
    "data": "2025-05-08",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m061",
  "nome": "Parecer de classificação fiscal",
  "pasta": "importacao-inovacao",
  "tipo": "Laudos e pareceres",
  "versao": "v3.0",
  "status": "revisao",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-10-18",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-10-18",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-11-21",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m062",
  "nome": "Quadro de itens importados",
  "pasta": "importacao-inovacao",
  "tipo": "Planilhas e quadros",
  "versao": "v2.2",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-10-18",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-10-18",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.1",
    "data": "2026-06-20",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2025-11-01",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m063",
  "nome": "Controle de licenças",
  "pasta": "importacao-inovacao",
  "tipo": "Planilhas e quadros",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-06-27",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-06-27",
    "mudanca": "Cabeçalho padronizado"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m064",
  "nome": "Ofício à instituição de pesquisa",
  "pasta": "importacao-inovacao",
  "tipo": "Cartas e ofícios",
  "versao": "v2.3",
  "status": "revisao",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-10-18",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-10-18",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.2",
    "data": "2026-10-05",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.0",
    "data": "2025-09-13",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m065",
  "nome": "Carta de anuência da ICT",
  "pasta": "importacao-inovacao",
  "tipo": "Cartas e ofícios",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-09-20",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-09-20",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.2",
    "data": "2026-08-08",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m066",
  "nome": "Checklist de importação",
  "pasta": "importacao-inovacao",
  "tipo": "Checklists",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-10-16",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-10-16",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m067",
  "nome": "Relatório de utilização dos bens importados",
  "pasta": "importacao-inovacao",
  "tipo": "Relatórios",
  "versao": "v2.0",
  "status": "revisao",
  "responsavel": "Equipe de Comércio Exterior",
  "fluxo": false,
  "atualizado": "2026-11-25",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-11-25",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.0",
    "data": "2025-10-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m068",
  "nome": "Levantamento de projetos de inovação",
  "pasta": "insumos-inovacao",
  "tipo": "Planilhas e quadros",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-08-03",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-08-03",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2025-09-18",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m069",
  "nome": "Planilha de dispêndios por projeto",
  "pasta": "insumos-inovacao",
  "tipo": "Planilhas e quadros",
  "versao": "v3.2",
  "status": "revisao",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-02-12",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-02-12",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v3.1",
    "data": "2026-08-13",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2025-04-11",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m070",
  "nome": "Matriz de elegibilidade",
  "pasta": "insumos-inovacao",
  "tipo": "Planilhas e quadros",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-06-23",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-06-23",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2026-05-25",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-04-24",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m071",
  "nome": "Quadro de recursos humanos",
  "pasta": "insumos-inovacao",
  "tipo": "Planilhas e quadros",
  "versao": "v1.3",
  "status": "obsoleto",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-11-16",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-11-16",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.2",
    "data": "2026-09-06",
    "mudanca": "Correção de cálculo de totais"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ],
  "substituto": "m068"
 },
 {
  "id": "m072",
  "nome": "Checklist de documentos do cliente",
  "pasta": "insumos-inovacao",
  "tipo": "Checklists",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-08-16",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-08-16",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.0",
    "data": "2026-08-17",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2025-11-09",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m073",
  "nome": "Checklist de elegibilidade",
  "pasta": "insumos-inovacao",
  "tipo": "Checklists",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-07-12",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-07-12",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.2",
    "data": "2026-04-20",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-07-19",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m074",
  "nome": "Dossiê do cliente",
  "pasta": "insumos-inovacao",
  "tipo": "Dossiês",
  "versao": "v1.1",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-08-17",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-08-17",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.0",
    "data": "2026-10-22",
    "mudanca": "Revisão jurídica incorporada"
   }
  ],
  "campos": [
   "Cliente",
   "Período",
   "Documentos incluídos"
  ]
 },
 {
  "id": "m075",
  "nome": "Capa e índice de dossiê",
  "pasta": "insumos-inovacao",
  "tipo": "Dossiês",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-08-10",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-08-10",
    "mudanca": "Atualização de referências normativas"
   }
  ],
  "campos": [
   "Cliente",
   "Período",
   "Documentos incluídos"
  ]
 },
 {
  "id": "m076",
  "nome": "Resumo de incentivos utilizados",
  "pasta": "insumos-inovacao",
  "tipo": "Dossiês",
  "versao": "v1.2",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-08-16",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.2",
    "data": "2026-08-16",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.1",
    "data": "2026-04-25",
    "mudanca": "Campos reorganizados"
   }
  ],
  "campos": [
   "Cliente",
   "Período",
   "Documentos incluídos"
  ]
 },
 {
  "id": "m077",
  "nome": "Ficha cadastral do cliente",
  "pasta": "insumos-inovacao",
  "tipo": "Dossiês",
  "versao": "v1.1",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-03-22",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-03-22",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2026-10-12",
    "mudanca": "Novo layout de tabela"
   }
  ],
  "campos": [
   "Cliente",
   "Período",
   "Documentos incluídos"
  ]
 },
 {
  "id": "m078",
  "nome": "Ofício de solicitação de documentos",
  "pasta": "insumos-inovacao",
  "tipo": "Cartas e ofícios",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-07-27",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-07-27",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-10-11",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m079",
  "nome": "Carta de cobrança de pendências",
  "pasta": "insumos-inovacao",
  "tipo": "Cartas e ofícios",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-06-26",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-06-26",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.2",
    "data": "2026-06-16",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-03-02",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m080",
  "nome": "Carta de procuração",
  "pasta": "insumos-inovacao",
  "tipo": "Cartas e ofícios",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-02-22",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-02-22",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.0",
    "data": "2025-09-22",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m081",
  "nome": "Ata de reunião",
  "pasta": "insumos-inovacao",
  "tipo": "Gestão de projetos",
  "versao": "v1.0",
  "status": "revisao",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-05-24",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-05-24",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Projeto",
   "Datas",
   "Responsáveis"
  ]
 },
 {
  "id": "m082",
  "nome": "Briefing de cliente",
  "pasta": "insumos-inovacao",
  "tipo": "Gestão de projetos",
  "versao": "v3.2",
  "status": "revisao",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-04-01",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-04-01",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v3.1",
    "data": "2026-10-04",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-06-10",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Projeto",
   "Datas",
   "Responsáveis"
  ]
 },
 {
  "id": "m083",
  "nome": "Termo de abertura de projeto",
  "pasta": "insumos-inovacao",
  "tipo": "Gestão de projetos",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-02-25",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-02-25",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.2",
    "data": "2026-07-19",
    "mudanca": "Novo layout de tabela"
   }
  ],
  "campos": [
   "Projeto",
   "Datas",
   "Responsáveis"
  ]
 },
 {
  "id": "m084",
  "nome": "Matriz de riscos",
  "pasta": "insumos-inovacao",
  "tipo": "Gestão de projetos",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-02-17",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-02-17",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-04-06",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Projeto",
   "Datas",
   "Responsáveis"
  ]
 },
 {
  "id": "m085",
  "nome": "Relatório mensal de acompanhamento",
  "pasta": "insumos-inovacao",
  "tipo": "Gestão de projetos",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Operações de Consultoria",
  "fluxo": false,
  "atualizado": "2026-04-15",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-04-15",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.0",
    "data": "2025-12-09",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Projeto",
   "Datas",
   "Responsáveis"
  ]
 },
 {
  "id": "m086",
  "nome": "Relatório demonstrativo anual",
  "pasta": "lei-de-informatica",
  "tipo": "Relatórios",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-05-20",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-05-20",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.2",
    "data": "2026-04-12",
    "mudanca": "Atualização de referências normativas"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m087",
  "nome": "Relatório de investimentos em P&D",
  "pasta": "lei-de-informatica",
  "tipo": "Relatórios",
  "versao": "v1.1",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-06-19",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-06-19",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2026-02-08",
    "mudanca": "Campos reorganizados"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m088",
  "nome": "Relatório de produtos incentivados",
  "pasta": "lei-de-informatica",
  "tipo": "Relatórios",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-09-09",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-09-09",
    "mudanca": "Atualização de referências normativas"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m089",
  "nome": "Plano de aplicação em P&D",
  "pasta": "lei-de-informatica",
  "tipo": "Propostas e planos",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-08-24",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-08-24",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v3.0",
    "data": "2026-08-11",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.0",
    "data": "2025-10-08",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m090",
  "nome": "Projeto de P&D",
  "pasta": "lei-de-informatica",
  "tipo": "Propostas e planos",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-09-08",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-09-08",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.2",
    "data": "2026-10-12",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-07-25",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m091",
  "nome": "Quadro de investimentos obrigatórios",
  "pasta": "lei-de-informatica",
  "tipo": "Planilhas e quadros",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-03-17",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-03-17",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m092",
  "nome": "Planilha de faturamento incentivado",
  "pasta": "lei-de-informatica",
  "tipo": "Planilhas e quadros",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-04-22",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-04-22",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v3.1",
    "data": "2026-02-10",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-07-25",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m093",
  "nome": "Demonstrativo do processo produtivo básico",
  "pasta": "lei-de-informatica",
  "tipo": "Planilhas e quadros",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-07-02",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-07-02",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.2",
    "data": "2026-10-06",
    "mudanca": "Correção de cálculo de totais"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m094",
  "nome": "Declaração de produtos incentivados",
  "pasta": "lei-de-informatica",
  "tipo": "Declarações e termos",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-05-25",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-05-25",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v3.1",
    "data": "2026-02-13",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-05-27",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m095",
  "nome": "Termo de convênio com instituição de pesquisa",
  "pasta": "lei-de-informatica",
  "tipo": "Declarações e termos",
  "versao": "v3.0",
  "status": "revisao",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-11-06",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-11-06",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2025-04-14",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m096",
  "nome": "Checklist de entrega anual",
  "pasta": "lei-de-informatica",
  "tipo": "Checklists",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-04-17",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-04-17",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.0",
    "data": "2026-06-03",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.0",
    "data": "2025-04-25",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m097",
  "nome": "Parecer de auditoria independente",
  "pasta": "lei-de-informatica",
  "tipo": "Laudos e pareceres",
  "versao": "v2.2",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-07-10",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-07-10",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.1",
    "data": "2026-02-24",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2025-09-13",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m098",
  "nome": "Ofício de resposta a exigência da SUFRAMA",
  "pasta": "lei-de-informatica",
  "tipo": "Cartas e ofícios",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-08-21",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-08-21",
    "mudanca": "Campos reorganizados"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m099",
  "nome": "Relatório demonstrativo anual",
  "pasta": "lei-de-tics",
  "tipo": "Relatórios",
  "versao": "v2.2",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-03-16",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-03-16",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.1",
    "data": "2026-09-14",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2025-06-22",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m100",
  "nome": "Relatório de dispêndios em P&D",
  "pasta": "lei-de-tics",
  "tipo": "Relatórios",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-08-26",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-08-26",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.0",
    "data": "2026-01-23",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-11-02",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m101",
  "nome": "Relatório de produtos habilitados",
  "pasta": "lei-de-tics",
  "tipo": "Relatórios",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-10-10",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-10-10",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v3.0",
    "data": "2026-10-21",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-11-08",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m102",
  "nome": "Plano de aplicação em P&D",
  "pasta": "lei-de-tics",
  "tipo": "Propostas e planos",
  "versao": "v3.2",
  "status": "obsoleto",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-08-21",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-08-21",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v3.1",
    "data": "2026-06-09",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2025-11-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ],
  "substituto": "m103"
 },
 {
  "id": "m103",
  "nome": "Projeto de P&D",
  "pasta": "lei-de-tics",
  "tipo": "Propostas e planos",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-09-20",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-09-20",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v3.1",
    "data": "2026-04-18",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-12-17",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m104",
  "nome": "Quadro de dispêndios",
  "pasta": "lei-de-tics",
  "tipo": "Planilhas e quadros",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-05-06",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-05-06",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2025-11-03",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m105",
  "nome": "Planilha de faturamento incentivado",
  "pasta": "lei-de-tics",
  "tipo": "Planilhas e quadros",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-08-23",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-08-23",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.2",
    "data": "2026-09-12",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.0",
    "data": "2025-08-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m106",
  "nome": "Declaração de produtos habilitados",
  "pasta": "lei-de-tics",
  "tipo": "Declarações e termos",
  "versao": "v2.0",
  "status": "revisao",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-05-07",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-05-07",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-03-09",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m107",
  "nome": "Termo de convênio com instituição de pesquisa",
  "pasta": "lei-de-tics",
  "tipo": "Declarações e termos",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-06-11",
  "mudanca": "Campos reorganizados",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-06-11",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2026-01-15",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-04-26",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m108",
  "nome": "Checklist de entrega anual",
  "pasta": "lei-de-tics",
  "tipo": "Checklists",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-06-24",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-06-24",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2025-05-20",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m109",
  "nome": "Parecer de auditoria independente",
  "pasta": "lei-de-tics",
  "tipo": "Laudos e pareceres",
  "versao": "v2.2",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-06-07",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-06-07",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v2.1",
    "data": "2026-04-22",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.0",
    "data": "2025-07-03",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m110",
  "nome": "Ofício de resposta a exigência do MCTI",
  "pasta": "lei-de-tics",
  "tipo": "Cartas e ofícios",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe Lei de Informática",
  "fluxo": false,
  "atualizado": "2026-10-06",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-10-06",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v1.2",
    "data": "2026-06-16",
    "mudanca": "Atualização de referências normativas"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m111",
  "nome": "Contestação",
  "pasta": "lei-do-bem",
  "tipo": "Contestações",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": true,
  "pagina": "contestacao.html",
  "atualizado": "2026-12-02",
  "mudanca": "Tabela de dispêndios no layout oficial; logo na capa",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-12-02",
    "mudanca": "Tabela de dispêndios no layout oficial; logo na capa"
   },
   {
    "versao": "v2.2",
    "data": "2026-11-20",
    "mudanca": "Geração sem bookmarks"
   },
   {
    "versao": "v2.0",
    "data": "2026-09-10",
    "mudanca": "Modelo reorganizado por projeto"
   }
  ],
  "arquivo": "model/modelo_contestacao.docx",
  "campos": [
   "Projetos contestados",
   "Valores glosados",
   "Prazo do parecer"
  ]
 },
 {
  "id": "m112",
  "nome": "Relatório anual de P&D",
  "pasta": "lei-do-bem",
  "tipo": "Relatórios",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-04-10",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-04-10",
    "mudanca": "Cabeçalho padronizado"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m113",
  "nome": "Relatório de glosas",
  "pasta": "lei-do-bem",
  "tipo": "Relatórios",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-02-13",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-02-13",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v3.2",
    "data": "2026-05-21",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-11-22",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m114",
  "nome": "Resumo executivo Lei do Bem",
  "pasta": "lei-do-bem",
  "tipo": "Relatórios",
  "versao": "v2.0",
  "status": "obsoleto",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-11-15",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-11-15",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-10-08",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ],
  "substituto": "m112"
 },
 {
  "id": "m115",
  "nome": "Justificativa técnica por projeto",
  "pasta": "lei-do-bem",
  "tipo": "Relatórios",
  "versao": "v2.2",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-11-02",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.2",
    "data": "2026-11-02",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.1",
    "data": "2026-03-14",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v1.0",
    "data": "2025-08-27",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m116",
  "nome": "Declaração de enquadramento",
  "pasta": "lei-do-bem",
  "tipo": "Declarações e termos",
  "versao": "v3.0",
  "status": "obsoleto",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-03-10",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-03-10",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2025-09-21",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ],
  "substituto": "m119"
 },
 {
  "id": "m117",
  "nome": "Declaração de dedicação de RH",
  "pasta": "lei-do-bem",
  "tipo": "Declarações e termos",
  "versao": "v1.1",
  "status": "revisao",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-08-02",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-08-02",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2026-07-24",
    "mudanca": "Cabeçalho padronizado"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m118",
  "nome": "Termo de confidencialidade de projeto",
  "pasta": "lei-do-bem",
  "tipo": "Declarações e termos",
  "versao": "v3.1",
  "status": "revisao",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-09-13",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-09-13",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.0",
    "data": "2026-01-05",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-09-26",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m119",
  "nome": "Anexo de terceiros contratados",
  "pasta": "lei-do-bem",
  "tipo": "Declarações e termos",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-05-24",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-05-24",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.2",
    "data": "2026-01-21",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2025-05-17",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m120",
  "nome": "Quadro de dispêndios",
  "pasta": "lei-do-bem",
  "tipo": "Planilhas e quadros",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-08-24",
  "mudanca": "Revisão jurídica incorporada",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-08-24",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v3.1",
    "data": "2026-04-25",
    "mudanca": "Revisão jurídica incorporada"
   },
   {
    "versao": "v2.0",
    "data": "2025-08-16",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m121",
  "nome": "Ficha de profissional de RH",
  "pasta": "lei-do-bem",
  "tipo": "Planilhas e quadros",
  "versao": "v1.0",
  "status": "revisao",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-09-16",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-09-16",
    "mudanca": "Novo layout de tabela"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m122",
  "nome": "Plano de contestação por projeto",
  "pasta": "lei-do-bem",
  "tipo": "Planilhas e quadros",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-03-19",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-03-19",
    "mudanca": "Cabeçalho padronizado"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m123",
  "nome": "Parecer interno de elegibilidade",
  "pasta": "lei-do-bem",
  "tipo": "Laudos e pareceres",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-10-26",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-10-26",
    "mudanca": "Novo layout de tabela"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m124",
  "nome": "Memorial descritivo de projeto",
  "pasta": "lei-do-bem",
  "tipo": "Laudos e pareceres",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-06-22",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-06-22",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.2",
    "data": "2026-06-11",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2025-04-12",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Objeto avaliado",
   "Valor apurado",
   "Data do documento"
  ]
 },
 {
  "id": "m125",
  "nome": "Carta de encaminhamento ao MCTI",
  "pasta": "lei-do-bem",
  "tipo": "Cartas e ofícios",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-10-10",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-10-10",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v2.0",
    "data": "2026-06-02",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v1.0",
    "data": "2025-03-22",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m126",
  "nome": "Ofício de resposta a exigência",
  "pasta": "lei-do-bem",
  "tipo": "Cartas e ofícios",
  "versao": "v1.3",
  "status": "revisao",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-08-26",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-08-26",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.2",
    "data": "2026-03-02",
    "mudanca": "Atualização de referências normativas"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m127",
  "nome": "Checklist de documentos Lei do Bem",
  "pasta": "lei-do-bem",
  "tipo": "Checklists",
  "versao": "v3.3",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-07-08",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v3.3",
    "data": "2026-07-08",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v3.2",
    "data": "2026-06-18",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2025-05-12",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 },
 {
  "id": "m128",
  "nome": "Dossiê de contestação",
  "pasta": "lei-do-bem",
  "tipo": "Dossiês",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-09-14",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-09-14",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v2.0",
    "data": "2026-01-12",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v1.0",
    "data": "2025-09-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Período",
   "Documentos incluídos"
  ]
 },
 {
  "id": "m129",
  "nome": "Dossiê de projeto de P&D",
  "pasta": "lei-do-bem",
  "tipo": "Dossiês",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe Lei do Bem",
  "fluxo": false,
  "atualizado": "2026-11-25",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-11-25",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Cliente",
   "Período",
   "Documentos incluídos"
  ]
 },
 {
  "id": "m130",
  "nome": "Relatório anual MOVER",
  "pasta": "mover",
  "tipo": "Relatórios",
  "versao": "v3.1",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": true,
  "pagina": "mover.html",
  "atualizado": "2026-12-10",
  "mudanca": "Preenchimento por formulário, template oficial v3.1",
  "historico": [
   {
    "versao": "v3.1",
    "data": "2026-12-10",
    "mudanca": "Preenchimento por formulário, template oficial v3.1"
   }
  ],
  "arquivo": "model/mover_relatorio_template_v3.xlsx",
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m131",
  "nome": "Relatório de comprovação de investimentos",
  "pasta": "mover",
  "tipo": "Relatórios",
  "versao": "v1.1",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-05-05",
  "mudanca": "Correção de cálculo de totais",
  "historico": [
   {
    "versao": "v1.1",
    "data": "2026-05-05",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2026-02-08",
    "mudanca": "Correção de cálculo de totais"
   }
  ],
  "campos": [
   "Período",
   "Valores por rubrica",
   "Datas dos marcos"
  ]
 },
 {
  "id": "m132",
  "nome": "Plano de investimento MOVER",
  "pasta": "mover",
  "tipo": "Propostas e planos",
  "versao": "v3.0",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-04-27",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v3.0",
    "data": "2026-04-27",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.0",
    "data": "2025-09-25",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m133",
  "nome": "Memorial de projeto de mobilidade",
  "pasta": "mover",
  "tipo": "Propostas e planos",
  "versao": "v1.0",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-07-18",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.0",
    "data": "2026-07-18",
    "mudanca": "Ajuste de redação"
   }
  ],
  "campos": [
   "Valor solicitado",
   "Prazo de execução",
   "Contrapartida"
  ]
 },
 {
  "id": "m134",
  "nome": "Quadro de dispêndios MOVER",
  "pasta": "mover",
  "tipo": "Planilhas e quadros",
  "versao": "v2.0",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-09-12",
  "mudanca": "Novo layout de tabela",
  "historico": [
   {
    "versao": "v2.0",
    "data": "2026-09-12",
    "mudanca": "Novo layout de tabela"
   },
   {
    "versao": "v1.0",
    "data": "2025-07-13",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Período",
   "Valores",
   "Quantidades"
  ]
 },
 {
  "id": "m135",
  "nome": "Declaração de habilitação",
  "pasta": "mover",
  "tipo": "Declarações e termos",
  "versao": "v2.3",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-09-15",
  "mudanca": "Atualização de referências normativas",
  "historico": [
   {
    "versao": "v2.3",
    "data": "2026-09-15",
    "mudanca": "Atualização de referências normativas"
   },
   {
    "versao": "v2.2",
    "data": "2026-05-26",
    "mudanca": "Correção de cálculo de totais"
   },
   {
    "versao": "v1.0",
    "data": "2025-06-23",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m136",
  "nome": "Termo de compromisso de P&D automotivo",
  "pasta": "mover",
  "tipo": "Declarações e termos",
  "versao": "v2.1",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-11-07",
  "mudanca": "Cabeçalho padronizado",
  "historico": [
   {
    "versao": "v2.1",
    "data": "2026-11-07",
    "mudanca": "Cabeçalho padronizado"
   },
   {
    "versao": "v2.0",
    "data": "2026-10-03",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v1.0",
    "data": "2025-03-15",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Razão social e CNPJ",
   "Data",
   "Valor declarado"
  ]
 },
 {
  "id": "m137",
  "nome": "Carta de encaminhamento MOVER",
  "pasta": "mover",
  "tipo": "Cartas e ofícios",
  "versao": "v1.3",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-07-03",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v1.3",
    "data": "2026-07-03",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v1.2",
    "data": "2026-06-16",
    "mudanca": "Campos reorganizados"
   }
  ],
  "campos": [
   "Destinatário",
   "Data",
   "Assunto"
  ]
 },
 {
  "id": "m138",
  "nome": "Checklist de documentos MOVER",
  "pasta": "mover",
  "tipo": "Checklists",
  "versao": "v3.2",
  "status": "vigente",
  "responsavel": "Equipe MOVER",
  "fluxo": false,
  "atualizado": "2026-07-13",
  "mudanca": "Ajuste de redação",
  "historico": [
   {
    "versao": "v3.2",
    "data": "2026-07-13",
    "mudanca": "Ajuste de redação"
   },
   {
    "versao": "v3.1",
    "data": "2026-03-16",
    "mudanca": "Campos reorganizados"
   },
   {
    "versao": "v2.0",
    "data": "2025-03-14",
    "mudanca": "Versão anterior do modelo"
   }
  ],
  "campos": [
   "Cliente",
   "Prazo de entrega"
  ]
 }
];
