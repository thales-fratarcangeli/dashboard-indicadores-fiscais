import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dashboard import Indicadores, gerar_relatorio_html, gerar_relatorio_terminal, ler_dados, variacao_percentual

CSV_EXEMPLO = Path(__file__).resolve().parent.parent / "exemplos" / "dados_mensais.csv"


def _item(mes: str, faturamento: float, despesas: float, impostos: float) -> Indicadores:
    return Indicadores(mes=mes, faturamento=faturamento, despesas=despesas, impostos=impostos)


def test_le_a_serie_completa_do_csv():
    serie = ler_dados(str(CSV_EXEMPLO))

    assert len(serie) == 5
    assert serie[0].mes == "2026-01"
    assert serie[0].faturamento == pytest.approx(42_000.00)


def test_lucro_liquido_e_faturamento_menos_despesas_e_impostos():
    item = _item("2026-01", faturamento=10_000.00, despesas=6_000.00, impostos=1_000.00)

    assert item.lucro_liquido == pytest.approx(3_000.00)


def test_margem_liquida_e_lucro_sobre_faturamento():
    item = _item("2026-01", faturamento=10_000.00, despesas=6_000.00, impostos=1_000.00)

    assert item.margem_liquida == pytest.approx(0.30)


def test_carga_tributaria_e_impostos_sobre_faturamento():
    item = _item("2026-01", faturamento=10_000.00, despesas=6_000.00, impostos=1_500.00)

    assert item.carga_tributaria == pytest.approx(0.15)


def test_indicadores_com_faturamento_zero_nao_geram_divisao_por_zero():
    item = _item("2026-01", faturamento=0.00, despesas=500.00, impostos=0.00)

    assert item.margem_liquida == 0.0
    assert item.carga_tributaria == 0.0


def test_variacao_percentual_calcula_crescimento_e_queda():
    assert variacao_percentual(atual=110.0, anterior=100.0) == pytest.approx(0.10)
    assert variacao_percentual(atual=90.0, anterior=100.0) == pytest.approx(-0.10)


def test_variacao_percentual_retorna_none_sem_valor_anterior():
    assert variacao_percentual(atual=100.0, anterior=0.0) is None


def test_relatorio_terminal_contem_cada_mes_e_resumo_final():
    serie = ler_dados(str(CSV_EXEMPLO))
    relatorio = gerar_relatorio_terminal(serie)

    for item in serie:
        assert item.mes in relatorio
    assert "Margem líquida média do período" in relatorio
    assert "Carga tributária média do período" in relatorio


def test_relatorio_html_contem_svg_e_tabela_com_todos_os_meses():
    serie = ler_dados(str(CSV_EXEMPLO))
    html = gerar_relatorio_html(serie)

    assert "<svg" in html
    assert html.count("<rect") == len(serie)
    for item in serie:
        assert f"<td>{item.mes}</td>" in html
