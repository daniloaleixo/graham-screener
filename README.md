<div align="center">

# 📈 graham-screener

**Nota de 0 a 10 para cada ação da Bovespa, com critérios no estilo de Benjamin Graham.**

[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Fonte: Fundamentus](https://img.shields.io/badge/dados-Fundamentus-0a7d3b)](https://www.fundamentus.com.br/resultado.php)
[![Testes: pytest](https://img.shields.io/badge/testes-pytest-0A9EDC?logo=pytest&logoColor=white)](tests/)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-apoie-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/daniloaleixo)

**Português (BR)** · [English](README.en.md)

</div>

---

O `graham-screener` baixa a tabela de ações do
[Fundamentus](https://www.fundamentus.com.br/resultado.php), aplica 8 critérios
inspirados em *O Investidor Inteligente* e gera um ranking em **CSV** e um
**relatório HTML interativo**. É uma única requisição, sem banco de dados e sem
servidor.

É o sucessor do repositório arquivado
[`bovespaStockRatings`](https://github.com/daniloaleixo/bovespaStockRatings).

> [!WARNING]
> Este projeto é uma ferramenta de estudo, **não é recomendação de investimento**.
> Os dados vêm de uma fonte pública e podem conter erros ou atrasos. Faça sua
> própria análise antes de investir.

## ✨ Destaques

- 🎯 **Nota de 0 a 10** para cada ação, com 8 critérios de 1,25 ponto cada.
- 📊 **Relatório HTML autocontido**, com busca, ordenação e filtros por nota e liquidez.
- 🛡️ **Leitura robusta**: as colunas são encontradas pelo nome do cabeçalho. Se o
  Fundamentus mudar o layout, a execução falha com um erro claro, em vez de gravar
  valores nos campos errados.
- 💧 **Filtro de liquidez** para ignorar ações pouco negociadas.
- 🧪 **Testado** com pytest, usando uma cópia salva da página como fixture.

## 🚀 Como rodar

Pré-requisito: Python 3.10 ou mais recente.

```bash
git clone https://github.com/daniloaleixo/graham-screener.git
cd graham-screener
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python graham_screener.py
```

A execução grava dois arquivos com a data do dia e mostra o top 10 no terminal:

```text
Wrote 400 stocks to scores-2026-12-06.csv
Wrote report to scores-2026-12-06.html
DIRR3     10.0
...
```

### Opções

| Opção | Padrão | O que faz |
| --- | --- | --- |
| `-o`, `--output` | `scores-AAAA-MM-DD.csv` | Caminho do CSV de saída |
| `--html` | `scores-AAAA-MM-DD.html` | Caminho do relatório HTML; passe `""` para não gerar |
| `--min-liquidity` | `0` | Descarta ações com volume médio diário (R$, últimos 2 meses) igual ou abaixo deste valor |
| `--from-file` | | Lê um `resultado.php` salvo, em vez de baixar do site |

Exemplos:

```bash
# Só ações com mais de R$ 1 milhão negociado por dia
.venv/bin/python graham_screener.py --min-liquidity 1000000 -o liquidas.csv

# Apenas o CSV, sem relatório HTML
.venv/bin/python graham_screener.py --html ""

# Rodar offline, a partir de uma página salva
.venv/bin/python graham_screener.py --from-file resultado.php
```

## 📊 Relatório

Cada execução gera `scores-AAAA-MM-DD.html`, uma página autocontida (dados
embutidos, sem servidor) montada a partir de `report_template.html`. Abra no
navegador para:

- buscar por ticker;
- ordenar por qualquer coluna;
- filtrar por nota mínima e liquidez;
- ver, em verde, as células que atendem a cada critério.

## 📐 Critérios

Cada critério vale **1,25 ponto**. A nota final vai de 0 a 10.

| # | Critério | Regra |
| --- | --- | --- |
| 1 | Patrimônio líquido | > R$ 2 bi |
| 2 | Liquidez corrente | > 1,5 |
| 3 | ROE | > 20% |
| 4 | Dívida líquida / patrimônio | < 0,5 (caixa líquido conta; exatamente 0 é tratado como ausente) |
| 5 | Crescimento da receita em 5 anos | > 5% |
| 6 | P/VP | entre 0 e 2 |
| 7 | P/L | entre 0 e 15 |
| 8 | Dividend yield | > 2,5% |

Valores ausentes (`-` no site) não atendem ao critério. Ativos sem volume
negociado nos últimos 2 meses são descartados.

## 🗂️ Estrutura

```text
graham-screener/
├── graham_screener.py      # download, parsing, nota e geração do CSV/HTML
├── report_template.html    # modelo do relatório interativo
├── tests/
│   ├── test_screener.py
│   └── fixtures/resultado_sample.html
├── requirements.txt        # lxml
└── requirements-dev.txt    # pytest
```

## 🧪 Testes

```bash
.venv/bin/python -m pytest -q
```

## 📝 Observações

- O Fundamentus publica **dívida líquida** / patrimônio; o crawler antigo usava
  dívida bruta.
- Os critérios são uma adaptação simplificada de Graham. Os critérios originais
  também olham o histórico de longo prazo, o que ainda não está implementado.

## 🛣️ Próximos passos

- [ ] Checagens de histórico de 10 anos com os
  [dados abertos da CVM](https://dados.cvm.gov.br): sem prejuízo, crescimento do LPA
  e dividendos sem interrupção.

## ☕ Apoie o projeto

Se este projeto te ajudou, considere me pagar um café. Isso ajuda a manter
o projeto vivo e atualizado.

<a href="https://buymeacoffee.com/daniloaleixo" target="_blank">
  <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50">
</a>
