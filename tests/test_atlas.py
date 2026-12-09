"""Pruebas de integridad. Correr: python -m pytest -q   (o: python tests/test_atlas.py)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from atlas.config import Config, Costs
from atlas.data import synthetic
from atlas.engine import run
from atlas.strategies import AtlasSwing, DCA, BuyHold, HoldCash, default_set

CFG = Config()


def test_no_lookahead():
    """Cambiar el futuro no puede alterar el pasado de la simulación."""
    df = synthetic("x", 800, seed=5)
    cut = 600
    df2 = df.copy()
    rng = np.random.default_rng(1)
    for col in ["open", "high", "low", "close"]:
        df2.iloc[cut:, df2.columns.get_loc(col)] *= rng.uniform(0.5, 2.0, len(df2) - cut)
    a = run(df, AtlasSwing(), CFG, 150, 800).equity
    b = run(df2, AtlasSwing(), CFG, 150, 800).equity
    assert np.allclose(a.iloc[: cut - 150].to_numpy(), b.iloc[: cut - 150].to_numpy())


def test_same_deposits_for_all_strategies():
    df = synthetic("x", 600, seed=2)
    deps = [run(df, s, CFG, 130).deposits.sum() for s in default_set()]
    assert max(deps) == min(deps)


def test_costs_reduce_value():
    df = synthetic("x", 800, seed=3)
    free = Config(costs=Costs(0, 0, 0, 5.0))
    a = run(df, AtlasSwing(), free, 150).equity.iloc[-1]
    b = run(df, AtlasSwing(), CFG, 150).equity.iloc[-1]
    assert b <= a + 1e-9


def test_cash_strategy_equals_contributions():
    df = synthetic("x", 400, seed=4)
    r = run(df, HoldCash(), CFG, 130)
    assert abs(r.equity.iloc[-1] - r.deposits.sum()) < 1e-9


def test_no_leverage():
    df = synthetic("x", 800, seed=6)
    r = run(df, AtlasSwing(), CFG, 150)
    assert (r.exposure <= 1.0 + 1e-9).all() and (r.equity > 0).all()



def test_twr_neutralizes_deposits_and_captures_market_returns():
    """El TWR captura el rendimiento del mercado sin atribuir
    al aporte nuevo los movimientos ocurridos antes de su ingreso.
    """
    from types import SimpleNamespace
    import pandas as pd
    from atlas.metrics import twr_returns

    idx = pd.date_range("2026-01-01", periods=2, freq="D")

    result = SimpleNamespace(
        equity=pd.Series([110.0, 242.0], index=idx),
        deposits=pd.Series([100.0, 110.0], index=idx),
        open_equity_before_deposit=pd.Series([0.0, 220.0], index=idx),
        open_equity_after_deposit=pd.Series([100.0, 330.0], index=idx),
    )

    returns = twr_returns(result)

    assert np.isclose(returns.iloc[0], 0.10)
    assert np.isclose(returns.iloc[1], 0.4666666667)


def test_monthly_deposits_enter_once_when_month_changes():
    import pandas as pd

    dates = pd.to_datetime([
        "2026-01-29",
        "2026-01-30",
        "2026-02-02",
        "2026-02-03",
        "2026-03-02",
    ])

    df = pd.DataFrame({
        "open": [100.0] * 5,
        "high": [100.0] * 5,
        "low": [100.0] * 5,
        "close": [100.0] * 5,
    }, index=dates)

    cfg = Config(
        initial_capital=100.0,
        monthly_contribution=20.0,
        costs=Costs(0, 0, 0, 0),
    )

    result = run(df, HoldCash(), cfg, 0)

    expected = np.array([100.0, 0.0, 20.0, 0.0, 20.0])

    assert np.allclose(result.deposits.to_numpy(), expected)
    assert np.isclose(result.deposits.sum(), 140.0)
    assert np.isclose(result.equity.iloc[-1], 140.0)

def test_load_csv_rejects_missing_prices(tmp_path):
    from atlas.data import load_csv
    import pytest

    csv = tmp_path / "precios.csv"
    csv.write_text(
        "date,open,high,low,close,volume\n"
        "2026-01-01,100,110,90,,500\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_csv(csv)


def test_load_csv_rejects_future_dates(tmp_path):
    from atlas.data import load_csv
    import pandas as pd
    import pytest

    future_date = (
        pd.Timestamp.now().normalize() + pd.Timedelta(days=1)
    ).strftime("%Y-%m-%d")

    csv = tmp_path / "fechas_futuras.csv"
    csv.write_text(
        "date,open,high,low,close\n"
        f"{future_date},100,110,90,105\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_csv(csv)


def test_load_csv_rejects_invalid_ohlc_relationships(tmp_path):
    from atlas.data import load_csv
    import pytest

    csv = tmp_path / "precios_invalidos.csv"
    csv.write_text(
        "date,open,high,low,close\n"
        "2026-01-01,100,95,90,105\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_csv(csv)


def test_load_csv_rejects_negative_volume(tmp_path):
    from atlas.data import load_csv
    import pytest

    csv = tmp_path / "volumen_invalido.csv"
    csv.write_text(
        "date,open,high,low,close,volume\n"
        "2026-01-01,100,110,90,105,-500\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_csv(csv)


def test_load_csv_rejects_invalid_dates(tmp_path):
    from atlas.data import load_csv
    import pytest

    csv = tmp_path / "fechas_invalidas.csv"
    csv.write_text(
        "date,open,high,low,close\n"
        "fecha_invalida,100,110,90,105\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_csv(csv)


def test_load_csv_rejects_missing_days(tmp_path):
    from atlas.data import load_csv
    import pytest

    csv = tmp_path / "dias_faltantes.csv"
    csv.write_text(
        "date,open,high,low,close\n"
        "2026-01-01,100,110,90,105\n"
        "2026-01-03,105,115,100,110\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_csv(csv)

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)