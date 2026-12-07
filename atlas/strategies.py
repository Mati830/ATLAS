"""Estrategias. Cada una ve SOLO velas cerradas antes de hoy y opera en la apertura de hoy."""
from dataclasses import dataclass
from .portfolio import Order
from . import risk


@dataclass
class State:
    cash: float
    units: float
    exposure: float
    deposit_today: float
    is_first_day: bool


class HoldCash:
    name = "Dolares"

    def act(self, hist, s):
        return None


class BuyHold:
    """Invierte los US$ iniciales de una vez. Los aportes mensuales quedan en dólares."""
    name = "Comprar y mantener"

    def act(self, hist, s):
        return Order("buy_cash", s.cash) if s.is_first_day else None


class DCA:
    """Compra con cada aporte, el día que llega."""
    name = "DCA"

    def act(self, hist, s):
        return Order("buy_cash", s.deposit_today) if s.deposit_today > 0 else None


class AtlasSwing:
    """Seguimiento de tendencia lento + tamaño por volatilidad. Puede no operar."""
    name = "ATLAS"

    def __init__(self, fast=20, slow=100, vol_window=30, vol_target=0.50,
                 band=0.10, max_exposure=1.0):
        self.fast, self.slow = fast, slow
        self.vol_window, self.vol_target = vol_window, vol_target
        self.band, self.max_exposure = band, max_exposure

    def params(self):
        return dict(fast=self.fast, slow=self.slow, vol_window=self.vol_window,
                    vol_target=self.vol_target, band=self.band, max_exposure=self.max_exposure)

    def act(self, hist, s):
        if len(hist) < self.slow + 1:
            return None
        close = hist["close"]
        last = close.iloc[-1]
        sma_f = close.tail(self.fast).mean()
        sma_s = close.tail(self.slow).mean()
        if last > sma_s and sma_f > sma_s:
            vol = risk.realized_vol(close, self.vol_window)
            target = risk.vol_scaled_exposure(vol, self.vol_target, self.max_exposure)
        else:
            target = 0.0
        if target == 0.0:
            return Order("target", 0.0) if s.exposure > 0.01 else None
        if abs(target - s.exposure) < self.band:
            return None  # "no operar": la diferencia no justifica pagar costos
        return Order("target", target)


def default_set():
    return [HoldCash(), BuyHold(), DCA(), AtlasSwing()]
