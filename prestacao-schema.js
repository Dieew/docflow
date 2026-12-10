/* Modalidades de prestação de contas. São pontos de partida editáveis na própria tela:
   rubricas, limites e anexos devem ser conferidos com o contrato e com os modelos oficiais do financiador. */
const PRC = {
  docTipos: ['Nota fiscal (NF-e)', 'Nota fiscal de serviço (NFS-e)', 'Recibo', 'RPA', 'Fatura', 'Folha de pagamento', 'Guia (GPS, FGTS, DARF)', 'Bilhete de passagem', 'Outro'],
  grupos: { custeio: 'Custeio', capital: 'Capital', opadm: 'Operacional e administrativa' },
  tipos: ['Parcial', 'Final'],
  mods: {
    'finep-sub': {
      nome: 'Finep, subvenção econômica', curto: 'Finep, subvenção', financiador: 'Finep', reemb: false,
      tip: 'Rubricas de custeio e capital da subvenção. Despesas de capital limitadas a 20% do valor Finep; comprovação de 80% do valor liberado para a parcela seguinte. Ajuste ao contrato.',
      limites: { capital_pct: 20, opadm_pct: '', comprov_min_pct: 80, contra_min_pct: '' },
      rubricas: [
        ['Pessoal (vencimentos, vantagens fixas e obrigações patronais)', 'custeio'], ['Serviços de terceiros, pessoa física', 'custeio'], ['Serviços de terceiros, pessoa jurídica', 'custeio'],
        ['Material de consumo', 'custeio'], ['Diárias', 'custeio'], ['Passagens e despesas com locomoção', 'custeio'],
        ['Obras e instalações', 'capital'], ['Equipamentos e material permanente', 'capital'],
      ],
      anexos: ['Demonstrativo de Despesas Realizadas (DDR)', 'Formulário de prestação de contas, recursos Finep', 'Formulário de prestação de contas, contrapartida', 'Relatório técnico do projeto',
        'Extrato da conta exclusiva do projeto', 'Extrato da aplicação financeira', 'Certidão negativa de débitos previdenciários', 'Notas fiscais e comprovantes de pagamento (ordens bancárias)',
        'Comprovante de devolução de saldo, se houver', 'Pedido de remanejamento ou inclusão de itens, se houver'],
    },
    'finep-reemb': {
      nome: 'Finep, reembolsável', curto: 'Finep, reembolsável', financiador: 'Finep', reemb: true,
      tip: 'Rubricas de partida para financiamento reembolsável. Substitua pelas rubricas do orçamento aprovado no contrato e informe os limites aplicáveis.',
      limites: { capital_pct: '', opadm_pct: '', comprov_min_pct: '', contra_min_pct: '' },
      rubricas: [
        ['Pessoal próprio', 'custeio'], ['Serviços de terceiros', 'custeio'], ['Material de consumo', 'custeio'], ['Viagens e diárias', 'custeio'],
        ['Equipamentos e software', 'capital'], ['Obras e instalações', 'capital'], ['Outras despesas', 'custeio'],
      ],
      anexos: ['Demonstrativo de despesas realizadas', 'Relatório técnico de acompanhamento', 'Extrato da conta do projeto', 'Notas fiscais e comprovantes de pagamento',
        'Certidão negativa de débitos previdenciários', 'Certidões de regularidade fiscal', 'Comprovação da contrapartida'],
    },
    'bndes-nr': {
      nome: 'BNDES, não reembolsável', curto: 'BNDES, não reembolsável', financiador: 'BNDES', reemb: false,
      tip: 'Despesas operacionais e administrativas limitadas a 5% dos itens apoiáveis. Equipamento nacional precisa de credenciamento no BNDES (FINAME). Ajuste ao contrato.',
      limites: { capital_pct: '', opadm_pct: 5, comprov_min_pct: '', contra_min_pct: '' },
      rubricas: [
        ['Recursos humanos', 'custeio'], ['Serviços técnicos de terceiros', 'custeio'], ['Material de consumo', 'custeio'], ['Viagens e diárias', 'custeio'],
        ['Equipamentos e material permanente', 'capital'], ['Obras e instalações', 'capital'], ['Despesas operacionais e administrativas', 'opadm'],
      ],
      anexos: ['Relatório de execução técnica do projeto', 'Relação de pagamentos (demonstrativo de despesas)', 'Notas fiscais e comprovantes de pagamento', 'Extrato da conta vinculada ao projeto',
        'Comprovação de equipamento nacional credenciado (FINAME), se houver', 'Certidões de regularidade fiscal', 'Comprovação da contrapartida'],
    },
    'bndes-reemb': {
      nome: 'BNDES, reembolsável', curto: 'BNDES, reembolsável', financiador: 'BNDES', reemb: true,
      tip: 'Itens financiáveis de partida. Substitua pelos itens do contrato de financiamento e informe os limites de participação aplicáveis.',
      limites: { capital_pct: '', opadm_pct: '', comprov_min_pct: '', contra_min_pct: '' },
      rubricas: [
        ['Obras civis e instalações', 'capital'], ['Máquinas e equipamentos nacionais (FINAME)', 'capital'], ['Equipamentos importados', 'capital'], ['Software e licenças', 'capital'],
        ['Serviços técnicos especializados', 'custeio'], ['Pesquisa e desenvolvimento (pessoal e terceiros)', 'custeio'], ['Capital de giro associado', 'custeio'], ['Outros itens financiáveis', 'custeio'],
      ],
      anexos: ['Relação dos itens financiados e comprovantes', 'Notas fiscais e comprovantes de pagamento', 'Comprovação de equipamento nacional credenciado (FINAME), se houver',
        'Relatório de acompanhamento da execução', 'Certidões de regularidade fiscal', 'Comprovação dos recursos próprios'],
    },
  },
  ajuda: {
    contrato: 'Número do contrato ou convênio com o financiador.',
    titulo: 'Título do projeto como consta no contrato.',
    tipo: 'Parcial acompanha cada liberação. Final encerra o projeto e exige atividades concluídas e saldo devolvido.',
    numero: 'Número da prestação de contas dentro do contrato (1, 2, 3).',
    inicio: 'Primeiro dia do período coberto por esta prestação.',
    fim: 'Último dia do período coberto por esta prestação.',
    valor_total: 'Valor total do projeto: recursos do financiador mais contrapartida.',
    valor_fin: 'Valor aprovado em contrato para o financiador. Serve de base para os limites percentuais.',
    valor_cp: 'Contrapartida aprovada em contrato.',
    liberado: 'Soma de tudo que o financiador já liberou até o fim do período.',
    comprovado_ant: 'Valor já aprovado em prestações de contas anteriores, sem contar este período.',
    rend: 'Rendimentos da aplicação financeira dos recursos liberados, acumulados até o fim do período.',
    rend_usado: 'Parte dos rendimentos usada em despesas do projeto, conforme inclusão de itens aprovada.',
    devolvido: 'Valor já devolvido ao financiador, por exemplo por GRU.',
    devolucao_data: 'Data do comprovante de devolução.',
    saldo_conta: 'Saldo da conta exclusiva na data fim do período.',
  },
};
