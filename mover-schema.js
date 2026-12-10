const MVS = {
 "campos": {
  "cnpj": {
   "rotulo": "CNPJ",
   "tipo": "cnpj",
   "grupo": "Identificação",
   "ajuda": "Informe o CNPJ no formato: ##.###.###/####-##"
  },
  "razao": {
   "rotulo": "Razão social",
   "tipo": "text",
   "grupo": "Identificação",
   "ajuda": "Informe a Razão Social da empresa"
  },
  "ano": {
   "rotulo": "Ano-base do relatório",
   "tipo": "ano",
   "grupo": "Identificação",
   "ajuda": "Selecione o ano de referência das informações"
  },
  "cred_pd": {
   "rotulo": "Crédito autorizado, P&D (R$)",
   "tipo": "money",
   "grupo": "Créditos Mover",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "cred_np": {
   "rotulo": "Crédito autorizado, Novo Produto (R$)",
   "tipo": "money",
   "grupo": "Créditos Mover",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "cred_rel": {
   "rotulo": "Crédito autorizado, Relocalização (R$)",
   "tipo": "money",
   "grupo": "Créditos Mover",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "cred_apur": {
   "rotulo": "Crédito apurado no período (R$)",
   "tipo": "money",
   "grupo": "Créditos Mover",
   "ajuda": "Insira valor maior ou igual a R$ 0,00.\nCrédito apurado refere-se ao valor de crédito gerado pela empresa, com base nos fatos geradores (art. 25 da Portaria 68/2026) e eventuais adicionais."
  },
  "cred_util": {
   "rotulo": "Crédito utilizado no período (R$)",
   "tipo": "money",
   "grupo": "Créditos Mover",
   "ajuda": "Insira valor maior ou igual a R$ 0,00.\nCrédito utilizado refere-se ao valor ressarcido ou usufruído para compensação de tributos federais no ano de referência."
  },
  "pd_t1": {
   "rotulo": "Dispêndio em P&D, 1º trimestre (R$)",
   "tipo": "money",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "pd_t2": {
   "rotulo": "Dispêndio em P&D, 2º trimestre (R$)",
   "tipo": "money",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "pd_t3": {
   "rotulo": "Dispêndio em P&D, 3º trimestre (R$)",
   "tipo": "money",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "pd_t4": {
   "rotulo": "Dispêndio em P&D, 4º trimestre (R$)",
   "tipo": "money",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "pi_inpi": {
   "rotulo": "Patentes depositadas no INPI (quantidade)",
   "tipo": "int",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a zero.\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "pi_inpi_area": {
   "rotulo": "Patentes depositadas no INPI (área tecnológica)",
   "tipo": "free",
   "grupo": "P&D",
   "ajuda": "Em caso de mais de 1, separar por vírgulas.\nExemplos: Powertrain / Eletrificação / Eficiência Energética / Emissões / Segurança (ADAS) / Materiais / Processos de Fabricação\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "pi_int": {
   "rotulo": "Patentes depositadas internacionalmente (quantidade)",
   "tipo": "int",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a zero.\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "pi_int_area": {
   "rotulo": "Patentes depositadas internacionalmente (área tecnológica)",
   "tipo": "free",
   "grupo": "P&D",
   "ajuda": "Em caso de mais de 1, separar por vírgulas.\nExemplos: Powertrain / Eletrificação / Eficiência Energética / Emissões / Segurança (ADAS) / Materiais / Processos de Fabricação\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "pi_sw": {
   "rotulo": "Registro de software (quantidade)",
   "tipo": "int",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a zero.\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "pi_sw_area": {
   "rotulo": "Registro de software (área tecnológica)",
   "tipo": "free",
   "grupo": "P&D",
   "ajuda": "Em caso de mais de 1, separar por vírgulas.\nExemplos: Powertrain / Eletrificação / Eficiência Energética / Emissões / Segurança (ADAS) / Materiais / Processos de Fabricação\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "pi_di": {
   "rotulo": "Registro de desenho industrial (quantidade)",
   "tipo": "int",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a zero.\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "pi_di_area": {
   "rotulo": "Registro de desenho industrial (área tecnológica)",
   "tipo": "free",
   "grupo": "P&D",
   "ajuda": "Em caso de mais de 1, separar por vírgulas.\nExemplos: Powertrain / Eletrificação / Eficiência Energética / Emissões / Segurança (ADAS) / Materiais / Processos de Fabricação\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "ict_aut_n": {
   "rotulo": "Projetos com ICTs autônomos (nº)",
   "tipo": "int",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a zero.\nInformação referente apenas aos projetos do Programa MOVER.\nICTs públicos ou privados, não vinculados a Universidades (ex. Institutos SENAI, IPT, Instituto Eldorado)."
  },
  "ict_aut_v": {
   "rotulo": "Montante repassado a ICTs autônomos (R$)",
   "tipo": "money",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "univ_n": {
   "rotulo": "Projetos com universidades, fundações e ICTs vinculados (nº)",
   "tipo": "int",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a zero.\nInformação referente apenas aos projetos do Programa MOVER."
  },
  "univ_v": {
   "rotulo": "Montante repassado a universidades, fundações e ICTs vinculados (R$)",
   "tipo": "money",
   "grupo": "P&D",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "af1_v": {
   "rotulo": "Máquinas e equipamento para produção (R$)",
   "tipo": "money",
   "grupo": "Ativos fixos",
   "ajuda": "Insira valor maior ou igual a R$ 0,00\nInformação referente a todos os investimentos da empresa em ativos fixos (Capex). Não restrito àqueles relacionados ao Programa MOVER."
  },
  "af2_v": {
   "rotulo": "Ferramentaria e moldes (R$)",
   "tipo": "money",
   "grupo": "Ativos fixos",
   "ajuda": "Insira valor maior ou igual a R$ 0,00\nInformação referente a todos os investimentos da empresa em ativos fixos (Capex). Não restrito àqueles relacionados ao Programa MOVER."
  },
  "af3_v": {
   "rotulo": "Obras civis e expansão de capacidade (R$)",
   "tipo": "money",
   "grupo": "Ativos fixos",
   "ajuda": "Insira valor maior ou igual a R$ 0,00\nInformação referente a todos os investimentos da empresa em ativos fixos (Capex). Não restrito àqueles relacionados ao Programa MOVER."
  },
  "af4_v": {
   "rotulo": "Digitalização e Indústria 4.0 (R$)",
   "tipo": "money",
   "grupo": "Ativos fixos",
   "ajuda": "Insira valor maior ou igual a R$ 0,00\nInformação referente a todos os investimentos da empresa em ativos fixos (Capex). Não restrito àqueles relacionados ao Programa MOVER."
  },
  "af5_v": {
   "rotulo": "Infraestrutura de P&D (R$)",
   "tipo": "money",
   "grupo": "Ativos fixos",
   "ajuda": "Insira valor maior ou igual a R$ 0,00\nInformação referente a todos os investimentos da empresa em ativos fixos (Capex). Não restrito àqueles relacionados ao Programa MOVER."
  },
  "af6_v": {
   "rotulo": "Logística interna (R$)",
   "tipo": "money",
   "grupo": "Ativos fixos",
   "ajuda": "Insira valor maior ou igual a R$ 0,00\nInformação referente a todos os investimentos da empresa em ativos fixos (Capex). Não restrito àqueles relacionados ao Programa MOVER."
  },
  "af1_uf": {
   "rotulo": "Máquinas e equipamento para produção (UF)",
   "tipo": "uf",
   "grupo": "Ativos fixos",
   "ajuda": "Indicar apenas a sigla da UF do investimento.\nEm caso de mais de uma UF, separar por vírgulas."
  },
  "af2_uf": {
   "rotulo": "Ferramentaria e moldes (UF)",
   "tipo": "uf",
   "grupo": "Ativos fixos",
   "ajuda": "Indicar apenas a sigla da UF do investimento.\nEm caso de mais de uma UF, separar por vírgulas."
  },
  "af3_uf": {
   "rotulo": "Obras civis e expansão de capacidade (UF)",
   "tipo": "uf",
   "grupo": "Ativos fixos",
   "ajuda": "Indicar apenas a sigla da UF do investimento.\nEm caso de mais de uma UF, separar por vírgulas."
  },
  "af4_uf": {
   "rotulo": "Digitalização e Indústria 4.0 (UF)",
   "tipo": "uf",
   "grupo": "Ativos fixos",
   "ajuda": "Indicar apenas a sigla da UF do investimento.\nEm caso de mais de uma UF, separar por vírgulas."
  },
  "af5_uf": {
   "rotulo": "Infraestrutura de P&D (UF)",
   "tipo": "uf",
   "grupo": "Ativos fixos",
   "ajuda": "Indicar apenas a sigla da UF do investimento.\nEm caso de mais de uma UF, separar por vírgulas."
  },
  "af6_uf": {
   "rotulo": "Logística interna (UF)",
   "tipo": "uf",
   "grupo": "Ativos fixos",
   "ajuda": "Indicar apenas a sigla da UF do investimento.\nEm caso de mais de uma UF, separar por vírgulas."
  },
  "rol": {
   "rotulo": "Receita operacional líquida (R$)",
   "tipo": "money",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a R$ 0,00.\nReceita operacional líquida = Receita bruta total da venda de bens e serviços (de produtos automotivos), excluídos os impostos e as contribuições incidentes sobre a venda."
  },
  "exp_sul": {
   "rotulo": "Exportações, América do Sul e Central (R$)",
   "tipo": "money",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "exp_norte": {
   "rotulo": "Exportações, América do Norte (R$)",
   "tipo": "money",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "exp_eur": {
   "rotulo": "Exportações, Europa (R$)",
   "tipo": "money",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "exp_afr": {
   "rotulo": "Exportações, África (R$)",
   "tipo": "money",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "exp_asia": {
   "rotulo": "Exportações, Ásia e Oceania (R$)",
   "tipo": "money",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a R$ 0,00."
  },
  "mercados": {
   "rotulo": "Número de mercados qualificados atendidos",
   "tipo": "int",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a zero.\nConforme Anexo III da Portaria MDIC nº 68/2026."
  },
  "idm1": {
   "rotulo": "IDM apurado, 1º trimestre (0 a 10)",
   "tipo": "dec10",
   "grupo": "Desempenho",
   "ajuda": "Informe valor de IDM apurado, conforme Anexo III da Portaria MDIC nº 68/2026."
  },
  "idm2": {
   "rotulo": "IDM apurado, 2º trimestre (0 a 10)",
   "tipo": "dec10",
   "grupo": "Desempenho",
   "ajuda": "Informe valor de IDM apurado, conforme Anexo III da Portaria MDIC nº 68/2026."
  },
  "idm3": {
   "rotulo": "IDM apurado, 3º trimestre (0 a 10)",
   "tipo": "dec10",
   "grupo": "Desempenho",
   "ajuda": "Informe valor de IDM apurado, conforme Anexo III da Portaria MDIC nº 68/2026."
  },
  "idm4": {
   "rotulo": "IDM apurado, 4º trimestre (0 a 10)",
   "tipo": "dec10",
   "grupo": "Desempenho",
   "ajuda": "Informe valor de IDM apurado, conforme Anexo III da Portaria MDIC nº 68/2026."
  },
  "massa": {
   "rotulo": "Massa salarial (R$)",
   "tipo": "money",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a R$ 0,00.\nDeve corresponder ao valor pago de salários a todos os funcionários da empresa como um todo."
  },
  "emp_prod": {
   "rotulo": "Empregados em produção",
   "tipo": "int",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a zero.\nFuncionário de produção são aqueles relacionados a operação de máquinas, montagem, controle de qualidade direto na linha e logística interna."
  },
  "emp_pd": {
   "rotulo": "Empregados em P&D",
   "tipo": "int",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a zero.\nFuncionário de P&D compreendem engenheiros, pesquisadores, tecnólogos e técnicos especializados focados de forma direta nas atividades de P&D."
  },
  "emp_adm": {
   "rotulo": "Empregados administrativos",
   "tipo": "int",
   "grupo": "Desempenho",
   "ajuda": "Insira valor maior ou igual a zero.\nFuncionários administrativos são aqueles relacionados a RH, compras, financeiro, jurídico, contabilidade, TI e demais atividades de suporte."
  },
  "taxa": {
   "rotulo": "Taxa de utilização da capacidade instalada (0 a 100)",
   "tipo": "pct",
   "grupo": "Desempenho",
   "ajuda": "(Produção Realizada / Capacidade Instalada) x 100\nInformar o valor médio anual, não o pico ou o mês de maior produção."
  },
  "iafie": {
   "rotulo": "IAFIE1 ou IAFIE2 apurado",
   "tipo": "iafie",
   "grupo": "Desempenho",
   "ajuda": "Selecione valor de IAFIE, conforme Anexo II da Portaria MDIC nº 68/2026."
  },
  "itpa": {
   "rotulo": "ITPA apurado (0 a 250)",
   "tipo": "dec250",
   "grupo": "Desempenho",
   "ajuda": "Insira valor entre 0 e 250.\nValor do ITPA calculado conforme Anexo IV da Portaria MDIC nº 68/2026.\nInforme o maior valor de ITPA, considerando todas as tecnologias fabricadas pela empresa no ano de referência."
  },
  "tec": {
   "rotulo": "ITPA, tecnologia",
   "tipo": "tec",
   "grupo": "Desempenho",
   "ajuda": "Selecione a tecnologia utilizada para cálculo do ITPA.\nCaso não tenha ITPA, preencher \"Não se aplica\"."
  },
  "mtm": {
   "rotulo": "ITPA, maturidade tecnológica da manufatura",
   "tipo": "mtm",
   "grupo": "Desempenho",
   "ajuda": "Selecione o MTM utilizado para cálculo do ITPA.\nCaso não tenha ITPA, preencher \"Não se aplica\"."
  }
 },
 "listas": {
  "anos": [
   2024,
   2025,
   2026,
   2027,
   2028
  ],
  "atividades": [
   "Automóveis e/ou comerciais leves",
   "Caminhões",
   "ônibus e/ou chassis com motor",
   "Máquinas autopropulsadas",
   "Implementos rodoviários",
   "Autopeças e/ou sistemas/soluções estratégicas para a mob. e log.",
   "Centro de P&D",
   "Unidade de Reciclagem Veicular"
  ],
  "iafie": [
   "Não se Aplica",
   "1",
   "2",
   "3",
   "4",
   "5",
   "6",
   "7",
   "8",
   "9",
   "10"
  ],
  "tec": [
   "Não se aplica",
   "Bateria para veículos com propulsão elétrica ou híbrida",
   "Célula de combustível de hidrogênio",
   "Reformador de etanol para produção de hidrogênio",
   "Motores a combustão interna a hidrogênio",
   "Motores a combustão interna a diesel capazes de operar com biodiesel B100",
   "Motores a combustão interna a etanol ou biometano, para aplicação em máquinas autopropulsadas",
   "Motores elétricos para propulsão automotiva",
   "Inversores e conversores para veículos com propulsão elétrica ou híbrida",
   "Controladores eletrônicos aplicados a veículos com tecnologias de propulsão avançadas e sustentáveis",
   "Sistemas de proteção e segurança em sistemas elétricos para veículos com propulsão elétrica ou híbrida",
   "Veículo com propulsão híbrida, não suscetível a recarga por fonte externa de energia elétrica, com motor à combustão exclusivamente à gasolina",
   "Veículo com propulsão híbrida, não suscetível a recarga por fonte externa de energia elétrica, com motor à combustão flex-fuel",
   "Veículo com propulsão híbrida, suscetível a recarga por fonte externa de energia elétrica, com motor à combustão exclusivamente à gasolina",
   "Veículo com propulsão híbrida, suscetível a recarga por fonte externa de energia elétrica, com motor à combustão flex-fuel",
   "Veículo com propulsão exclusivamente elétrica, com energia proveniente de baterias recarregadas por fonte externa de energia elétrica",
   "Veículo com propulsão exclusivamente elétrica, com energia proveniente de célula de combustível de hidrogênio",
   "Veículo com propulsão a combustão a hidrogênio",
   "Veículo com propulsão a combustão que utilize alternativamente diesel/biodiesel e gás natural/biometano",
   "Equipamento de recarga de veículos com tecnologias de propulsão avançadas e sustentáveis, externo ou on board",
   "Estação de abastecimento de hidrogênio",
   "Sistema de frenagem automático de emergência",
   "Controle de cruzeiro adaptativo",
   "Assistente de permanência em faixa de rodagem",
   "Assistente de estacionamento",
   "Sistemas destinados à condução autônoma de veículos e máquinas autopropulsadas, abrangendo tecnologias de sensoriamento, navegação, comunicação, segurança cibernética e monitoramento remoto"
  ],
  "mtm": [
   "Não se aplica",
   "Importação de produto acabado para estudos de mercado e adequação às especificidades locais",
   "Capacidade de montagem a partir da importação de subconjuntos, conjuntos e sistemas semidesmontados, podendo ou não ter a integração de componentes produzidos nacionalmente, e realização de testes funcionais",
   "Capacidade de montagem a partir da importação de subconjuntos, conjuntos e sistemas completamente desmontados, podendo ou não ter a integração de componentes produzidos nacionalmente, e realização de testes funcionais",
   "Realização de processos de transformação, tais como fundição, estampagem, formação a vácuo, usinagem, injeção, soldagem, pintura, entre outros",
   "Desenvolvimento de ferramentais, moldes e modelos para moldes, matrizes e dispositivos utilizados no processo produtivo"
  ]
 },
 "checks": [
  [
   "CNPJ",
   [
    "cnpj"
   ]
  ],
  [
   "Razão social",
   [
    "razao"
   ]
  ],
  [
   "Ano-base",
   [
    "ano"
   ]
  ],
  [
   "Crédito financeiro autorizado",
   [
    "cred_pd",
    "cred_np",
    "cred_rel"
   ]
  ],
  [
   "Crédito apurado",
   [
    "cred_apur"
   ]
  ],
  [
   "Crédito utilizado",
   [
    "cred_util"
   ]
  ],
  [
   "Dispêndio em P&D",
   [
    "pd_t1",
    "pd_t2",
    "pd_t3",
    "pd_t4"
   ]
  ],
  [
   "Propriedade intelectual",
   [
    "pi_inpi",
    "pi_int",
    "pi_sw",
    "pi_di"
   ]
  ],
  [
   "Projetos com ICT",
   [
    "ict_aut_n",
    "univ_n"
   ]
  ],
  [
   "Investimentos em ativo fixo",
   [
    "af1_v",
    "af2_v",
    "af3_v",
    "af4_v",
    "af5_v",
    "af6_v"
   ]
  ],
  [
   "Receita operacional líquida",
   [
    "rol"
   ]
  ],
  [
   "Exportações por macrorregião",
   [
    "exp_sul",
    "exp_norte",
    "exp_eur",
    "exp_afr",
    "exp_asia"
   ]
  ],
  [
   "Mercados qualificados",
   [
    "mercados"
   ]
  ],
  [
   "IDM por trimestre",
   [
    "idm1",
    "idm2",
    "idm3",
    "idm4"
   ]
  ],
  [
   "Massa salarial",
   [
    "massa"
   ]
  ],
  [
   "Número de empregados",
   [
    "emp_prod",
    "emp_pd",
    "emp_adm"
   ]
  ],
  [
   "Taxa de utilização da capacidade",
   [
    "taxa"
   ]
  ],
  [
   "IAFIE",
   [
    "iafie"
   ]
  ],
  [
   "ITPA, tecnologia e maturidade",
   [
    "itpa",
    "tec",
    "mtm"
   ]
  ]
 ],
 "ufs": [
  "AC",
  "AL",
  "AP",
  "AM",
  "BA",
  "CE",
  "DF",
  "ES",
  "GO",
  "MA",
  "MT",
  "MS",
  "MG",
  "PA",
  "PB",
  "PR",
  "PE",
  "PI",
  "RJ",
  "RN",
  "RS",
  "RO",
  "RR",
  "SC",
  "SP",
  "SE",
  "TO"
 ],
 "cats_af": [
  "Máquinas e equipamento para produção",
  "Ferramentaria e moldes",
  "Obras civis e expansão de capacidade",
  "Digitalização e Indústria 4.0",
  "Infraestrutura de P&D",
  "Logística interna"
 ],
 "maxUnidades": 16,
 "unidades": {
  "loc": "Informe a localização (Município/UF) de cada estabelecimento produtivo e centros de P&D.\nCentros de distribuição e logística não devem ser informados.",
  "atv": "Selecione a atividade principal de fabricação ou atuação de cada unidade operacional."
 }
};
