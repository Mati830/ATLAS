"""Criterio de éxito codificado ANTES de ver resultados (ver SUCCESS_CRITERIA.md)."""
import pandas as pd
from .engine import run
from .metrics import summarize
from .strategies import default_set


def run_all(df, cfg, start_idx, end_idx, strategies=None):
    strategies = strategies or default_set()
    return {s.name: summarize(run(df, s, cfg, start_idx, end_idx)) for s in strategies}


def atlas_wins(m) -> bool:
    """Gana contra DCA: mejor Sharpe neto de costos y caída máxima no peor."""
    a, d = m["ATLAS"], m["DCA"]
    return a["sharpe"] > d["sharpe"] and a["mdd"] >= d["mdd"]


def regime_label(df, i0, i1, cfg) -> str:
    ret = df["close"].iloc[i1 - 1] / df["open"].iloc[i0] - 1
    if ret > cfg.bull_threshold:
        return "alcista"
    if ret < cfg.bear_threshold:
        return "bajista"
    return "lateral"


def window_table(df, cfg, seg_start, seg_end, strategies=None):
    rows = []
    i = seg_start
    while i + cfg.window_days <= seg_end:
        j = i + cfg.window_days
        m = run_all(df, cfg, i, j, strategies)
        rows.append({"start": df.index[i].date(), "end": df.index[j - 1].date(),
                     "regime": regime_label(df, i, j, cfg), "atlas_wins": atlas_wins(m),
                     "atlas_sharpe": m["ATLAS"]["sharpe"], "dca_sharpe": m["DCA"]["sharpe"],
                     "atlas_mdd": m["ATLAS"]["mdd"], "dca_mdd": m["DCA"]["mdd"]})
        i += cfg.window_step
    return pd.DataFrame(rows)


def verdict(full_metrics, windows, cfg) -> dict:
    won_regimes = set(windows.loc[windows["atlas_wins"], "regime"]) if len(windows) else set()
    ok_full = atlas_wins(full_metrics)
    ok_regimes = len(won_regimes) >= cfg.min_regimes_won
    return {"gana_en_tramo_completo": ok_full, "regimenes_ganados": sorted(won_regimes),
            "gana_en_varios_regimenes": ok_regimes, "PASA": ok_full and ok_regimes}
