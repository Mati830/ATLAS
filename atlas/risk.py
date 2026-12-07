"""Gestión de riesgo: tamaño de posición según volatilidad."""
import numpy as np
import pandas as pd


def realized_vol(close: pd.Series, window: int = 30) -> float:
    """Volatilidad anualizada (365 días) de retornos logarítmicos diarios."""
    r = np.log(close.tail(window + 1)).diff().dropna()
    return float(r.std() * np.sqrt(365)) if len(r) > 2 else float("nan")


def vol_scaled_exposure(vol: float, vol_target: float, max_exposure: float = 1.0) -> float:
    """Exposición = objetivo de volatilidad / volatilidad actual, con tope. Sin apalancamiento."""
    if not np.isfinite(vol) or vol <= 0:
        return 0.0
    return float(min(max_exposure, vol_target / vol))
