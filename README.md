# NEXUS SCOUT

Robô de pesquisa comercial para identificar **leads de produtos** e avaliar oportunidades de revenda com capital inicial de até R$ 1.000.

> Importante: menções, tendências e notícias são apenas sinais de interesse. O sistema não deve afirmar volume de vendas, preço de fornecedor ou margem sem evidência verificável.

## Estado inicial

Esta é a base do projeto integrada ao GitHub. A primeira etapa prepara execução automatizada, armazenamento de resultados em JSON e validações. As fontes comerciais serão habilitadas individualmente após validação de acesso e regras de uso.

## Requisitos

- Python 3.11+
- GitHub Actions (execução agendada e manual)

## Executar localmente (Windows)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m nexus_scout.cli
```

## Saídas

- `data/opportunities.json`: oportunidades confirmadas ou leads em pesquisa.
- `data/run_status.json`: horário, fontes consultadas e erros.

O diretório `data/` é versionado apenas por arquivos de exemplo; os resultados reais são publicados como artefato do GitHub Actions para evitar commits automáticos a cada varredura.

## Agendamento

O workflow está configurado para execução a cada 30 minutos e também pode ser iniciado manualmente em **Actions → NEXUS SCOUT - Pesquisa**. O GitHub pode atrasar execuções agendadas; não é um relógio de tempo real.

## Princípios de qualidade

1. Não inventar produto, fornecedor, preço, vendas ou margem.
2. Distinguir sinal de tendência, oferta observada e oportunidade validada.
3. Registrar URL, fonte e data/hora de cada evidência.
4. Calcular lucro somente quando os custos necessários forem conhecidos; caso contrário, exibir "dados insuficientes".
5. Respeitar limites de acesso, autenticação, termos e rate limits de cada fonte.

## Próximas integrações

- Mercado Livre: API oficial e autorização, após confirmar os endpoints e permissões disponíveis.
- Amazon: integração autorizada, quando houver elegibilidade e credenciais.
- Shopee: etapa posterior, conforme solicitado; não exige cadastro nesta fase.
- Alertas: WhatsApp/e-mail somente após configuração explícita de credenciais.

## Segurança

Nunca coloque tokens, senhas ou arquivos `.env` no repositório. Use GitHub Secrets para credenciais futuras.
