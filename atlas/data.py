"""Carga de datos. Columnas esperadas: date, open, high, low, close, volume."""
from pathlib import Path
import numpy as np
import pandas as pd

REQUIRED = ["open", "high", "low", "close"]


def load_csv(path) -> pd.DataFrame:
   df = pd.read_csv(path)
   if "date" not in df.columns:
      raise ValueError(f"{path}: falta la columna date")

   df["date"] = pd.to_datetime(df["date"], errors="coerce")

   if df["date"].isna().any():
     raise ValueError(f"{path}: fechas inválidas o faltantes")
   
   if (df["date"] > pd.Timestamp.now().normalize()).any():
    raise ValueError(f"{path}: contiene fechas futuras")

   df = df.sort_values("date").set_index("date")
   missing = [c for c in REQUIRED if c not in df.columns]
   if missing:
        raise ValueError(f"{path}: faltan columnas {missing}")
   if df.index.has_duplicates:
        raise ValueError(f"{path}: fechas duplicadas")
   expected_dates = pd.date_range(
    start=df.index.min(),
    end=df.index.max(),
    freq="D",
  )

   if not df.index.equals(expected_dates):
    raise ValueError(f"{path}: faltan días en los datos históricos")
   if not np.isfinite(df[REQUIRED].to_numpy(dtype=float)).all():
        raise ValueError(f"{path}: precios faltantes o no finitos")
   if (df[REQUIRED] <= 0).any().any():
        raise ValueError(f"{path}: precios <= 0")
   if (
    (df["high"] < df[["open", "close"]].max(axis=1)).any()
    or (df["low"] > df[["open", "close"]].min(axis=1)).any()
    ):
        raise ValueError(f"{path}: relaciones OHLC inconsistentes")
   if "volume" in df.columns:
        volume = df["volume"].to_numpy(dtype=float)
        if not np.isfinite(volume).all() or (volume < 0).any():
            raise ValueError(f"{path}: volumen negativo o no finito")
   return df[REQUIRED + (["volume"] if "volume" in df.columns else [])]


def load_dir(data_dir) -> dict:
    files = sorted(Path(data_dir).glob("*.csv"))
    return {f.stem: load_csv(f) for f in files}


def synthetic(name: str, n_days: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Precios sintéticos con regímenes alcista/bajista/lateral.
    SOLO sirve para probar que el código funciona. No es evidencia de nada."""
    rng = np.random.default_rng(seed)
    regimes = {"bull": (0.0015, 0.035), "bear": (-0.0017, 0.040), "side": (0.0, 0.025)}
    keys = list(regimes)
    reg = rng.choice(keys)
    price = 100.0
    rows = []
    for _ in range(n_days):
        if rng.random() < 1 / 90:
            reg = rng.choice(keys)
        mu, sd = regimes[reg]
        o = price * (1 + rng.normal(0, 0.003))
        c = o * np.exp(rng.normal(mu, sd))
        hi = max(o, c) * (1 + abs(rng.normal(0, sd / 3)))
        lo = min(o, c) * (1 - abs(rng.normal(0, sd / 3)))
        rows.append((o, hi, lo, c))
        price = c
    idx = pd.date_range("2019-01-01", periods=n_days, freq="D")
    return pd.DataFrame(rows, index=idx, columns=["open", "high", "low", "close"])



def synthetic_set() -> dict:
    return {f"SYN{i}": synthetic(f"SYN{i}", seed=i) for i in (1, 2, 3)}


