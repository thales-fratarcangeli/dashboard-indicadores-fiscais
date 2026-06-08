"""Dashboard de indicadores fiscais e financeiros — terminal e HTML.

Lê uma série de dados mensais (faturamento, despesas e impostos) de um CSV e
calcula indicadores que costumam aparecer no fechamento mensal de uma empresa:

  - lucro líquido aproximado (faturamento − despesas − impostos)
  - margem líquida (lucro líquido / faturamento)
  - carga tributária (impostos / faturamento)
  - variação do faturamento em relação ao mês anterior

Gera um relatório no terminal com gráficos de barra em ASCII e,
opcionalmente, um relatório HTML autocontido (sem dependências externas,
usando SVG gerado por template) para visualização no navegador.

Uso:
    python dashboard.py exemplos/dados_mensais.csv
    python dashboard.py exemplos/dados_mensais.csv --html relatorio.html
"""
from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass

LARGURA_MAXIMA_BARRA = 40


@dataclass(frozen=True)
class Indicadores:
    mes: str
    faturamento: float
    despesas: float
    impostos: float

    @property
    def lucro_liquido(self) -> float:
        return self.faturamento - self.despesas - self.impostos

    @property
    def margem_liquida(self) -> float:
        return self.lucro_liquido / self.faturamento if self.faturamento else 0.0

    @property
    def carga_tributaria(self) -> float:
        return self.impostos / self.faturamento if self.faturamento else 0.0


def ler_dados(caminho_csv: str) -> list[Indicadores]:
    with open(caminho_csv, newline="", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        return [
            Indicadores(
                mes=linha["mes"].strip(),
                faturamento=float(linha["faturamento"]),
                despesas=float(linha["despesas"]),
                impostos=float(linha["impostos"]),
            )
            for linha in leitor
        ]


def variacao_percentual(atual: float, anterior: float) -> float | None:
    """Retorna a variação percentual entre dois valores, ou None se não houver
    valor anterior para comparar (primeiro mês da série)."""
    if anterior == 0:
        return None
    return (atual - anterior) / anterior


def _barra_ascii(valor: float, valor_maximo: float, largura: int = LARGURA_MAXIMA_BARRA) -> str:
    if valor_maximo <= 0:
        return ""
    quantidade_de_blocos = round((valor / valor_maximo) * largura)
    return "█" * max(quantidade_de_blocos, 0)


def gerar_relatorio_terminal(serie: list[Indicadores]) -> str:
    linhas = ["=== Dashboard de indicadores fiscais ===", ""]

    faturamento_maximo = max((item.faturamento for item in serie), default=0.0)

    linhas.append("Faturamento mensal:")
    for indice, item in enumerate(serie):
        anterior = serie[indice - 1].faturamento if indice > 0 else 0.0
        variacao = variacao_percentual(item.faturamento, anterior)
        texto_variacao = f"{variacao:+.1%} vs. mês anterior" if variacao is not None else "—"
        barra = _barra_ascii(item.faturamento, faturamento_maximo)
        linhas.append(f"  {item.mes} | R$ {item.faturamento:>10,.2f} | {barra:<{LARGURA_MAXIMA_BARRA}s} | {texto_variacao}")

    linhas.append("")
    linhas.append("Resultado e indicadores:")
    linhas.append(
        f"  {'mês':8s} | {'lucro líquido':>15s} | {'margem líquida':>15s} | {'carga tributária':>17s}"
    )
    for item in serie:
        linhas.append(
            f"  {item.mes:8s} | R$ {item.lucro_liquido:>11,.2f} | {item.margem_liquida:>14.1%} | {item.carga_tributaria:>16.1%}"
        )

    media_margem = sum(item.margem_liquida for item in serie) / len(serie)
    media_carga = sum(item.carga_tributaria for item in serie) / len(serie)
    linhas.append("")
    linhas.append(f"Margem líquida média do período:   {media_margem:.1%}")
    linhas.append(f"Carga tributária média do período: {media_carga:.1%}")

    return "\n".join(linhas)


_TEMPLATE_HTML = """<!DOCTYPE html>
<html lang="pt-br">
<head>
  <meta charset="utf-8">
  <title>Dashboard de indicadores fiscais</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; color: #1f2933; }}
    h1 {{ font-size: 1.4rem; }}
    table {{ border-collapse: collapse; margin-top: 1rem; width: 100%; max-width: 720px; }}
    th, td {{ border: 1px solid #d4dadf; padding: 0.4rem 0.6rem; text-align: right; font-size: 0.9rem; }}
    th {{ background: #f4f6f8; text-align: center; }}
    td:first-child, th:first-child {{ text-align: left; }}
    .grafico rect {{ fill: #2563eb; }}
    .grafico text {{ font-size: 12px; fill: #1f2933; }}
  </style>
</head>
<body>
  <h1>Dashboard de indicadores fiscais — {mes_inicial} a {mes_final}</h1>

  <h2>Faturamento mensal</h2>
  <svg class="grafico" width="{largura_svg}" height="{altura_svg}">
{barras_svg}
  </svg>

  <h2>Indicadores por mês</h2>
  <table>
    <tr><th>Mês</th><th>Faturamento</th><th>Lucro líquido</th><th>Margem líquida</th><th>Carga tributária</th></tr>
{linhas_tabela}
  </table>

  <p>Margem líquida média: <strong>{media_margem:.1%}</strong> &nbsp;|&nbsp;
     Carga tributária média: <strong>{media_carga:.1%}</strong></p>
</body>
</html>
"""


def gerar_relatorio_html(serie: list[Indicadores]) -> str:
    largura_barra = 70
    espaco_entre_barras = 20
    altura_maxima_barra = 160
    altura_svg = altura_maxima_barra + 60
    largura_svg = len(serie) * (largura_barra + espaco_entre_barras) + espaco_entre_barras

    faturamento_maximo = max((item.faturamento for item in serie), default=1.0)

    barras_svg = []
    for indice, item in enumerate(serie):
        x = espaco_entre_barras + indice * (largura_barra + espaco_entre_barras)
        altura = (item.faturamento / faturamento_maximo) * altura_maxima_barra if faturamento_maximo else 0
        y = altura_maxima_barra - altura + 20
        barras_svg.append(
            f'    <rect x="{x}" y="{y:.0f}" width="{largura_barra}" height="{altura:.0f}" />\n'
            f'    <text x="{x + largura_barra / 2:.0f}" y="{altura_maxima_barra + 40}" text-anchor="middle">{item.mes}</text>\n'
            f'    <text x="{x + largura_barra / 2:.0f}" y="{y - 6:.0f}" text-anchor="middle">R$ {item.faturamento:,.0f}</text>'
        )

    linhas_tabela = []
    for item in serie:
        linhas_tabela.append(
            "    <tr>"
            f"<td>{item.mes}</td>"
            f"<td>R$ {item.faturamento:,.2f}</td>"
            f"<td>R$ {item.lucro_liquido:,.2f}</td>"
            f"<td>{item.margem_liquida:.1%}</td>"
            f"<td>{item.carga_tributaria:.1%}</td>"
            "</tr>"
        )

    media_margem = sum(item.margem_liquida for item in serie) / len(serie)
    media_carga = sum(item.carga_tributaria for item in serie) / len(serie)

    return _TEMPLATE_HTML.format(
        mes_inicial=serie[0].mes,
        mes_final=serie[-1].mes,
        largura_svg=largura_svg,
        altura_svg=altura_svg,
        barras_svg="\n".join(barras_svg),
        linhas_tabela="\n".join(linhas_tabela),
        media_margem=media_margem,
        media_carga=media_carga,
    )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv_dados", help="CSV com a série mensal (mes;faturamento;despesas;impostos)")
    parser.add_argument("--html", metavar="ARQUIVO", help="se informado, também gera um relatório HTML neste arquivo")
    args = parser.parse_args()

    serie = ler_dados(args.csv_dados)
    if not serie:
        raise SystemExit("O arquivo de dados está vazio.")

    print(gerar_relatorio_terminal(serie))

    if args.html:
        with open(args.html, "w", encoding="utf-8") as arquivo:
            arquivo.write(gerar_relatorio_html(serie))
        print(f"\nRelatório HTML gerado em: {args.html}")


if __name__ == "__main__":
    main()
