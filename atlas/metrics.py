"""Métricas. El retorno diario es ponderado por tiempo (neutraliza los aportes)."""
import numpy as np
import pandas as pd


def twr_returns(res) -> pd.Series:
    prev = res.equity.shift(1).fillna(0.0)
    base = prev + res.deposits
    return (res.equity / base - 1.0).replace([np.inf, -np.inf], 0.0).fillna(0.0)


def summarize(res) -> dict:
    r = twr_returns(res)
    curve = (1 + r).cumprod()
    mdd = float((curve / curve.cummax() - 1).min())
    vol = float(r.std() * np.sqrt(365))
    down = r[r < 0].std()
    contributed = float(res.deposits.sum())
    final = float(res.equity.iloc[-1])
    ann = float(curve.iloc[-1] ** (365 / max(len(r), 1)) - 1)
    return {
        "name": res.name,
        "contributed": contributed,
        "final": final,
        "profit": final - contributed,
        "twr": float(curve.iloc[-1] - 1),
        "ann_return": ann,
        "vol": vol,
        "mdd": mdd,
        "sharpe": float(r.mean() / r.std() * np.sqrt(365)) if r.std() > 0 else 0.0,
        "sortino": float(r.mean() / down * np.sqrt(365)) if down and down > 0 else 0.0,
        "trades": res.trades,
        "costs": res.cost_paid,
        "time_invested": float((res.exposure > 0.05).mean()),
    }
