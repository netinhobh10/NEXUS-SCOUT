# Plano de integração NEXUS SCOUT + PriceBuddy

**Status:** planejamento técnico — nenhuma aplicação foi substituída ou implantada.
**Data:** 2026-12-16

## Objetivo

Usar o PriceBuddy como camada de monitoramento de páginas de produtos, histórico de preços, disponibilidade e notificações, mantendo o motor Python do NEXUS SCOUT como camada de avaliação de oportunidades de revenda.

## Decisão de arquitetura

- **PriceBuddy (aplicação separada):** painel web, cadastro de produtos/URLs, monitoramento agendado, histórico de preços e API REST.
- **NEXUS SCOUT (Python):** sinais de tendência, evidências de fornecedores e concorrentes, cálculo de custo total, margem líquida, capital necessário e classificação BUY/INVESTIGATE.
- **Integração:** serviço Python consome a API REST autenticada do PriceBuddy e transforma preços observados em evidências para o motor NEXUS. O PriceBuddy não substitui nem altera o motor Python.
- **Repositório:** manter a integração nesta branch; não alterar `main` nem mesclar sem autorização explícita.

## Fluxo proposto

1. Coletar sinais de procura/tendência por fontes permitidas e APIs oficiais.
2. Cadastrar URLs de produtos no PriceBuddy para acompanhar preço e disponibilidade.
3. Ler preços e histórico pela API REST do PriceBuddy usando token com permissões mínimas.
4. Obter separadamente preço de fornecedor, frete, taxas e evidência de vendas. Preço de anúncio concorrente não é preço de compra nem prova de volume vendido.
5. Enviar evidências verificadas ao motor Python.
6. Só classificar como BUY quando os requisitos do motor forem satisfeitos; caso contrário, INVESTIGATE com lista de dados ausentes.
7. Mostrar os resultados consolidados no painel NEXUS e emitir alertas configurados.

## Requisitos e limitações identificados

- PriceBuddy usa Laravel 12 e requer PHP ^8.4 no projeto; o caminho recomendado de execução é Docker Compose.
- O Compose upstream inclui aplicação, MySQL e serviço scraper. Deve-se revisar senhas, exposição de portas e configuração antes de qualquer implantação.
- A API REST exige token gerado na interface do PriceBuddy. O token deve ficar em segredo de ambiente, nunca no GitHub.
- A API de extração de metadados pode obter título/preço/imagem de uma URL, mas isso não comprova que o vendedor seja fornecedor confiável, que exista estoque real ou que haja volume de vendas.
- O README informa licença GPL-3.0. Manter avisos, licença e atribuição. Antes de distribuir uma versão modificada/derivada, revisar as obrigações da GPL-3.0; este documento não é aconselhamento jurídico.
- Não contornar login, CAPTCHA, bloqueios, limites ou termos dos sites. Preferir APIs oficiais e fontes autorizadas.

## Critérios para avançar da integração experimental

- Subir PriceBuddy localmente em ambiente isolado e alterar credenciais padrão.
- Criar token de API de escopo mínimo e testar leitura autenticada.
- Confirmar moeda/locale BRL e comportamento de frete/impostos com casos reais.
- Implementar cliente Python com timeout, retry limitado, logs sem segredos e testes com respostas simuladas.
- Testar que preço concorrente nunca é interpretado como custo do fornecedor ou volume de vendas.
- Validar margem líquida e limite de capital de R$ 1.000.
- Só então avaliar publicação e implantação.

## Fontes técnicas

- PriceBuddy: https://github.com/jez500/pricebuddy
- API REST: https://pricebuddy.jez.me/api
- Instalação Docker: https://pricebuddy.jez.me/installation
- CLI: https://pricebuddy.jez.me/cli
