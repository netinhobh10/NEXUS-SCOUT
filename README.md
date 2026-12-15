# NEXUS SCOUT

Robô de pesquisa comercial para identificar **leads de produtos** e avaliar oportunidades de revenda com capital inicial de até **R$ 1.000**.

## Versão 0.2.0 — primeira coleta automatizada

A base já está integrada ao GitHub e possui:

- Coletor do feed público do Google Trends Brasil (sinais de interesse).
- Classificação de leads separados de oportunidades validadas.
- Cálculo de lucro líquido e margem quando todos os custos são conhecidos.
- Testes automatizados para os cálculos e regras de evidência.
- GitHub Actions agendado a cada 30 minutos, com execução manual e relatório como artefato.

> **Limitação importante:** tendências não são vendas. Esta versão ainda não coleta preços de fornecedores, preços de venda ou volume real de vendas. Portanto, não recomenda compra nem apresenta margem estimada sem dados verificáveis.

## Executar localmente (Windows)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m nexus_scout.cli
```

Para executar os testes: `pip install pytest` e depois `pytest -q`.

## Relatórios

- `data/run_status.json`: fontes consultadas, horário e erros.
- `data/opportunities.json`: leads para pesquisa e oportunidades validadas (vazio até haver evidências comerciais suficientes).

Os relatórios das execuções na nuvem ficam disponíveis em **Actions → NEXUS SCOUT - Pesquisa → execução → Artifacts** por 14 dias.

## Frequência

O workflow usa cron de 30 minutos. O GitHub pode atrasar execuções agendadas; não é um relógio em tempo real. A execução manual está disponível em **Actions → NEXUS SCOUT - Pesquisa → Run workflow**.

## Próximas integrações

1. Fontes autorizadas de ofertas e catálogo com links diretos de compra.
2. APIs oficiais de marketplace, após validação de permissões e autenticação.
3. Comparação de fornecedor, concorrência, taxas, frete e lucro líquido.
4. Shopee posteriormente, conforme combinado.
5. Alertas WhatsApp/e-mail após configuração segura das credenciais.

## Segurança e qualidade

- Não colocar tokens, senhas ou arquivos `.env` no repositório.
- Usar GitHub Secrets para credenciais futuras.
- Não contornar autenticação, bloqueios ou limites de acesso.
- Registrar fonte, URL e horário de cada evidência.
- Exibir "dados insuficientes" quando faltar preço, frete, taxas ou fornecedor.
