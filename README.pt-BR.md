# graham-screener

[English](README.md) · **Português (BR)**

Dá uma nota de 0 a 10 a cada ação da Bovespa com base em 8 critérios no estilo de
Benjamin Graham, usando a tabela do [Fundamentus](https://www.fundamentus.com.br/resultado.php).
Uma única requisição, sem banco de dados, saída em CSV e HTML. Sucessor do
repositório arquivado `bovespaStockRatings`.

## Como rodar

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python graham_screener.py            # gera scores-AAAA-MM-DD.csv e .html
.venv/bin/python graham_screener.py --min-liquidity 1000000 -o saida.csv
.venv/bin/python -m pytest -q
```

## Relatório

Cada execução também gera `scores-AAAA-MM-DD.html`, uma página autocontida (com os
dados embutidos, sem servidor) montada a partir de `report_template.html`. Abra no
navegador para buscar, ordenar e filtrar por nota e liquidez. Células verdes atendem
ao critério.

## Critérios (cada um vale 1,25 ponto)

| Critério | Regra |
| --- | --- |
| Patrimônio líquido | > R$ 2 bi |
| Liquidez corrente | > 1,5 |
| ROE | > 20% |
| Dívida líquida / patrimônio | < 0,5; caixa líquido conta, exatamente 0 é tratado como ausente |
| Crescimento da receita em 5 anos | > 5% |
| P/VP | entre 0 e 2 |
| P/L | entre 0 e 15 |
| Dividend yield | > 2,5% |

Valores ausentes (`-` no site) não atendem ao critério. Ativos sem volume negociado
nos últimos 2 meses são descartados.

## Observações

- As colunas são lidas pelo nome do cabeçalho, e a execução falha de forma explícita
  se alguma estiver faltando, então uma mudança de layout no Fundamentus não desloca
  valores para os campos errados sem aviso.
- O Fundamentus agora publica dívida líquida / patrimônio; o crawler antigo usava
  dívida bruta.
- Próximo passo possível: checagens de histórico de 10 anos (sem prejuízo, crescimento
  do LPA, dividendos sem interrupção) com os dados abertos da CVM em dados.cvm.gov.br.
