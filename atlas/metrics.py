
"""Metricas. TWR con aportes incorporados al inicio de cada jornada."""
import numpy as np
import pandas as pd


def twr_returns(res) -> pd.Series:
    """Calcula retornos diarios neutralizando aportes realizados a la apertura."""

    # Patrimonio al cierre del día anterior.
    previous_close = res.equity.shift(1)

    # Rendimiento nocturno del capital que ya estaba invertido.
    overnight_factor = pd.Series(1.0, index=res.equity.index)
    valid_previous = previous_close.notna() & (previous_close > 0)

    overnight_factor.loc[valid_previous] = (
        res.open_equity_before_deposit.loc[valid_previous]
        / previous_close.loc[valid_previous]
    )

    # Rendimiento desde la apertura hasta el cierre.
    intraday_factor = (
        res.equity / res.open_equity_after_deposit
    )

    # Encadenamiento de ambos rendimientos.
    returns = overnight_factor * intraday_factor - 1.0

    return returns.replace([np.inf, -np.inf], 0.0).fillna(0.0)


def summarize(res) -> dict:
    r = twr_returns(res)

    curve = (1 + r).cumprod()

    if len(curve):
        mdd = float((curve / curve.cummax() - 1).min())
        twr = float(curve.iloc[-1] - 1)
        ann = float(curve.iloc[-1] ** (365 / len(r)) - 1)
    else:
        mdd = twr = ann = 0.0

    daily_vol = float(r.std()) if len(r) > 1 else 0.0
    down = r[r < 0]
    downside_vol = float(down.std()) if len(down) > 1 else 0.0

    contributed = float(res.deposits.sum())
    final = float(res.equity.iloc[-1]) if len(res.equity) else 0.0

    sharpe = (
        float(r.mean() / daily_vol * np.sqrt(365))
        if daily_vol > 0 else 0.0
    )

    sortino = (
        float(r.mean() / downside_vol * np.sqrt(365))
        if downside_vol > 0 else 0.0
    )

    return {
        "name": res.name,
        "contributed": contributed,
        "final": final,
        "profit": final - contributed,
        "twr": twr,
        "ann_return": ann,
        "vol": daily_vol * np.sqrt(365),
        "mdd": mdd,
        "sharpe": sharpe,
        "sortino": sortino,
        "trades": res.trades,
        "costs": res.cost_paid,
        "time_invested": float((res.exposure > 0.05).mean())
        if len(res.exposure) else 0.0,
    }
