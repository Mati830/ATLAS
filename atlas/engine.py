
"""Motor de simulación diaria. Mismos aportes y fechas para todas las estrategias.

Orden de cada día d:
  1) Se valora la cartera a la apertura, antes del aporte.
  2) Llega el aporte correspondiente.
  3) La estrategia decide con velas hasta d-1 y ejecuta a la apertura.
  4) Se valora la cartera al cierre.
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
    open_equity_before_deposit: pd.Series
    open_equity_after_deposit: pd.Series


def run(df, strategy, cfg, start_idx, end_idx=None) -> Result:
    end_idx = len(df) if end_idx is None else end_idx
    pf = Portfolio(cfg.costs)

    opens = df["open"].to_numpy()
    closes = df["close"].to_numpy()
    dates = df.index

    eq, dep, expo = [], [], []
    open_before, open_after = [], []

    for d in range(start_idx, end_idx):
        # Valor de la cartera antes de recibir el aporte.
        before = pf.equity(opens[d])

        deposit = 0.0
        if d == start_idx:
            deposit = cfg.initial_capital
        elif dates[d].month != dates[d - 1].month:
            deposit = cfg.monthly_contribution

        pf.deposit(deposit)

        # Valor de la cartera después del aporte y antes de operar.
        after = pf.equity(opens[d])

        state = State(
            pf.cash,
            pf.units,
            pf.exposure(opens[d]),
            deposit,
            d == start_idx
        )

        pf.execute(strategy.act(df.iloc[:d], state), opens[d])

        eq.append(pf.equity(closes[d]))
        dep.append(deposit)
        expo.append(pf.exposure(closes[d]))
        open_before.append(before)
        open_after.append(after)

    idx = dates[start_idx:end_idx]

    return Result(
        name=strategy.name,
        equity=pd.Series(eq, index=idx),
        deposits=pd.Series(dep, index=idx),
        cost_paid=pf.cost_paid,
        trades=pf.trades,
        exposure=pd.Series(expo, index=idx),
        open_equity_before_deposit=pd.Series(open_before, index=idx),
        open_equity_after_deposit=pd.Series(open_after, index=idx),
    )
