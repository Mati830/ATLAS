"""Toda la configuración en un solo lugar. Congelar antes del paper trading."""
from dataclasses import dataclass, field

STRATEGY_VERSION = "0.1.0"


@dataclass(frozen=True)
class Costs:
    fee_rate: float = 0.001      # comisión del exchange por operación (0,10%)
    spread: float = 0.0005       # spread completo; se paga la mitad por lado
    slippage: float = 0.0005     # deslizamiento por lado
    min_order: float = 5.0       # USD; no se opera por debajo de esto


@dataclass(frozen=True)
class Config:
    initial_capital: float = 100.0
    monthly_contribution: float = 20.0
    costs: Costs = field(default_factory=Costs)
    # Cortes cronológicos de los datos
    dev_frac: float = 0.50       # desarrollo: aquí SÍ se ajusta
    val_frac: float = 0.25       # validación: no se ajusta, solo se mide
    # el resto es hold-out final: se mira una sola vez
    warmup_days: int = 120       # historia previa mínima para indicadores
    # Criterio de éxito (ver SUCCESS_CRITERIA.md)
    window_days: int = 180
    window_step: int = 90
    bull_threshold: float = 0.20
    bear_threshold: float = -0.20
    min_regimes_won: int = 2
