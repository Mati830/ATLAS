"""Motor de simulación diaria. Mismos aportes y fechas para todas las estrategias.

Orden de cada día d:
  1) apertura de d: llegan aportes (inicial en el primer día, mensual al cambiar de mes)
  2) la estrategia decide con velas hasta d-1 (cierre) y ejecuta al precio de apertura de d
  3) se valora la cartera al cierre de d
"""
from dataclasses import dataclass
import pandas as pd
from .portfolio import Portfolio
from .strategies import State


@dataclass
class Result:
    name: str
    equity: pd.Series
    deposits: pd.Series
    cost_paid: float
    trades: int
    exposure: pd.Series


def run(df, strategy, cfg, start_idx, end_idx=None) -> Result:
    end_idx = len(df) if end_idx is None else end_idx
    pf = Portfolio(cfg.costs)
    opens, closes, dates = df["open"].to_numpy(), df["close"].to_numpy(), df.index
    eq, dep, expo = [], [], []
    for d in range(start_idx, end_idx):
        deposit = 0.0
        if d == start_idx:
            deposit = cfg.initial_capital
        elif dates[d].month != dates[d - 1].month:
            deposit = cfg.monthly_contribution
        pf.deposit(deposit)
        state = State(pf.cash, pf.units, pf.exposure(opens[d]), deposit, d == start_idx)
        pf.execute(strategy.act(df.iloc[:d], state), opens[d])
        eq.append(pf.equity(closes[d]))
        dep.append(deposit)
        expo.append(pf.exposure(closes[d]))
    idx = dates[start_idx:end_idx]
    return Result(strategy.name, pd.Series(eq, idx), pd.Series(dep, idx),
                  pf.cost_paid, pf.trades, pd.Series(expo, idx))
