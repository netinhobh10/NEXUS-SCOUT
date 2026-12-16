# NEXUS SCOUT 2.0 — Fundação de decisão

## Objetivo
Evoluir o coletor de sinais para uma ferramenta de pesquisa de oportunidades de revenda, sem transformar tendências ou anúncios isolados em recomendações de compra.

## Regra central
O sistema só poderá emitir `BUY` quando todos os requisitos abaixo estiverem comprovados:
- fornecedor identificado, link HTTP(S) válido e preço de compra confirmado;
- preço de venda e custos completos (frete de entrada, taxas, embalagem, envio ao cliente e outros custos);
- evidência de demanda e volume de vendas confirmados por fontes confiáveis;
- concorrência observada e preço mediano calculável;
- investimento total dentro do capital configurado (padrão R$ 1.000);
- lucro líquido positivo e margem líquida mínima de 20%.

Se faltar qualquer requisito, o status será `INVESTIGATE`, acompanhado da lista explícita de dados ausentes. O sistema não deve inventar fornecedor, preço, volume de vendas, margem ou link.

## Fundação implementada nesta branch
- Motor de avaliação isolado e aditivo em `nexus_scout/opportunity_engine_v2.py`.
- Testes unitários em `tests/test_opportunity_engine_v2.py`.
- Política de evidências documentada neste arquivo.

## Próximas etapas
1. Integrar fontes de dados permitidas e rastreáveis (APIs oficiais ou páginas cujo acesso automatizado seja autorizado).
2. Armazenar observações de preço com fonte, URL e data/hora da coleta.
3. Implementar comparação de concorrentes e histórico de preços.
4. Adicionar adaptadores de fornecedores, sem marcar preços como confirmados antes de validar a origem.
5. Integrar o motor ao pipeline e painel existentes.
6. Configurar notificações por e-mail e WhatsApp após validação das credenciais e consentimentos necessários.

## Limitações explícitas
- Google Trends indica interesse de busca, não comprova vendas.
- Um anúncio em marketplace não comprova vendas realizadas nem preço de atacado.
- Dados indisponíveis devem permanecer como desconhecidos; não devem ser estimados silenciosamente.
- Nenhum segredo, token ou credencial deve ser gravado no repositório.
