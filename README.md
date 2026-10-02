# Dashboard de Indicadores Fiscais e Financeiros

[![Testes](https://github.com/thales-fratarcangeli/dashboard-indicadores-fiscais/actions/workflows/testes.yml/badge.svg)](https://github.com/thales-fratarcangeli/dashboard-indicadores-fiscais/actions/workflows/testes.yml) ![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)

Ferramenta em Python que lê uma série mensal de faturamento, despesas e
impostos (CSV) e gera um **dashboard de indicadores** — tanto em formato
texto/ASCII no terminal quanto em um relatório **HTML autocontido** (com
gráfico em SVG gerado sem nenhuma biblioteca externa).

A proposta é mostrar como transformar números soltos de um fechamento mensal
em indicadores que realmente orientam decisão: lucro líquido, margem líquida
e carga tributária — métricas que aparecem o tempo todo na rotina contábil e
de gestão financeira.

## Indicadores calculados

Para cada mês da série:

- **Lucro líquido aproximado** = faturamento − despesas − impostos
- **Margem líquida** = lucro líquido / faturamento
- **Carga tributária** = impostos / faturamento
- **Variação do faturamento** em relação ao mês anterior

E, ao final, as médias de margem líquida e carga tributária do período —
úteis para comparar a evolução do negócio mês a mês.

## Como rodar

Requer apenas Python 3.10+ (sem dependências externas — o gráfico é gerado
como SVG via *string template* da própria biblioteca padrão).

```bash
# Relatório no terminal
python dashboard.py exemplos/dados_mensais.csv

# Relatório no terminal + relatório HTML com gráfico (abra o arquivo no navegador)
python dashboard.py exemplos/dados_mensais.csv --html relatorio.html
```

### Exemplo de saída (terminal)

```
=== Dashboard de indicadores fiscais ===

Faturamento mensal:
  2026-01 | R$  42,000.00 | █████████████████████████████          | —
  2026-02 | R$  39,500.00 | ███████████████████████████            | -6.0% vs. mês anterior
  2026-03 | R$  47,800.00 | █████████████████████████████████      | +21.0% vs. mês anterior
  2026-04 | R$  51,200.00 | ████████████████████████████████████   | +7.1% vs. mês anterior
  2026-05 | R$  48,650.00 | ██████████████████████████████████     | -5.0% vs. mês anterior

Resultado e indicadores:
  mês      |   lucro líquido |  margem líquida |  carga tributária
  2026-01  | R$   11,200.00  |          26.7%  |             13.8%
  2026-02  | R$    9,850.00  |          24.9%  |             13.8%
  ...

Margem líquida média do período:   25.7%
Carga tributária média do período: 14.0%
```

O relatório HTML (`--html`) gera um gráfico de barras em SVG do faturamento
mensal e uma tabela com todos os indicadores — pronto para abrir no navegador
ou anexar a um e-mail de fechamento.

## Estrutura do projeto

```
dashboard-indicadores-fiscais/
├── dashboard.py            # leitura dos dados, cálculo dos indicadores e geração dos relatórios
├── exemplos/
│   └── dados_mensais.csv   # série de exemplo (5 meses)
└── tests/
    └── test_dashboard.py   # testes das fórmulas e da geração dos relatórios
```

## Testes

```bash
pip install pytest
pytest tests/
```

Cobrem: leitura do CSV, fórmulas de lucro líquido / margem líquida / carga
tributária (incluindo o caso de faturamento zero, para evitar divisão por
zero), cálculo de variação percentual entre meses, e a geração dos relatórios
em texto e HTML (presença de todos os meses, gráfico SVG com uma barra por mês).

## Possíveis evoluções

- Ler os dados diretamente de um banco (ex.: o SQLite gerado pelo projeto
  [`apuracao-fiscal-simplificada`](../apuracao-fiscal-simplificada)), em vez de CSV.
- Adicionar metas mensais e indicar visualmente se o mês ficou acima/abaixo da meta.
- Migrar a visualização para uma interface web interativa (ex.: Flask + Chart.js).

## Stack

`Python` · `csv`/`SVG via template` (biblioteca padrão) · `pytest`
