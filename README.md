# NEXUS SCOUT

Robô de pesquisa comercial para identificar **leads de produtos** e avaliar oportunidades de revenda com capital inicial de até **R$ 1.000**.

## Versão 0.3.0 — sinais de tendência + referências de concorrência

- Coleta sinais de interesse do feed público do Google Trends Brasil.
- Consulta anúncios do Mercado Livre Brasil pela API, quando o token OAuth está configurado.
- Registra título, preço anunciado, link, vendedor, condição e horário da consulta.
- Mantém leads separados de oportunidades validadas.
- Calcula lucro líquido e margem somente quando todos os custos são conhecidos.
- Testes automatizados para normalização e regras de evidência.
- GitHub Actions a cada 30 minutos, com execução manual e relatório como artefato.

> **Importante:** preço anunciado no Mercado Livre é referência de concorrência, não custo de fornecedor. Quantidade disponível não é volume de vendas. Esta versão ainda não confirma vendas realizadas nem encontra automaticamente fornecedores. Não recomenda compra sem custo de aquisição, frete, taxas e preço de venda verificáveis.

## Configurar API do Mercado Livre

A integração usa OAuth e requer um Access Token válido. A documentação oficial explica a autorização e o envio do token no cabeçalho Bearer:
- [Autenticação e autorização](https://developers.mercadolivre.com.br/pt_br/autenticacao-e-autorizacao)
- [Busca de itens](https://developers.mercadolivre.com.br/pt_br/itens-e-buscas)

1. Crie uma aplicação no portal de desenvolvedores do Mercado Livre e conclua o fluxo OAuth.
2. Guarde o Access Token como GitHub Actions Secret com o nome `MERCADOLIVRE_ACCESS_TOKEN`.
3. Nunca coloque o token no código, no README ou em arquivos versionados.
4. Execute **Actions → NEXUS SCOUT - Pesquisa → Run workflow** para validar.

Sem o segredo, o robô registra `needs_configuration` e continua gerando o relatório de tendências. Se a API responder 401/403, o relatório registra o erro; não considera a coleta bem-sucedida.

## Executar localmente (Windows)

Defina a variável de ambiente `MERCADOLIVRE_ACCESS_TOKEN` na sessão e execute:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m nexus_scout.cli
```

Testes: `pip install pytest` e `pytest -q`.

## Relatórios

- `data/run_status.json`: estado das fontes, horário e erros.
- `data/opportunities.json`: leads, anúncios concorrentes e oportunidades validadas (vazio até haver evidências comerciais suficientes).

Os relatórios na nuvem ficam em **Actions → execução → Artifacts** por 14 dias.

## Frequência

O workflow usa cron de 30 minutos. O GitHub pode atrasar execuções agendadas; não é um relógio em tempo real.

## Próximas etapas

1. Validar acesso à API do Mercado Livre com OAuth no ambiente do usuário.
2. Integrar fontes autorizadas de fornecedores com preço e disponibilidade.
3. Comparar custos, frete, taxas e concorrentes para calcular lucro líquido.
4. Shopee posteriormente, conforme combinado.
5. Alertas WhatsApp/e-mail após configuração segura das credenciais.

## Segurança e qualidade

- Não colocar tokens, senhas ou arquivos `.env` no repositório.
- Usar GitHub Secrets para credenciais futuras.
- Não contornar autenticação, bloqueios ou limites de acesso.
- Registrar fonte, URL e horário de cada evidência.
- Exibir "dados insuficientes" quando faltar preço, frete, taxas ou fornecedor.
