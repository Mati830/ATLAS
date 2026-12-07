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


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
