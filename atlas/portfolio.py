"""Cartera spot simulada: una cripto + dólares. Sin apalancamiento ni cortos."""
from collections import namedtuple
from .config import Costs

Order = namedtuple("Order", ["kind", "value"])  # kind: "buy_cash" | "target"


class Portfolio:
    def __init__(self, costs: Costs):
        self.costs = costs
        self.cash = 0.0
        self.units = 0.0
        self.cost_paid = 0.0   # comisión + spread + deslizamiento, en USD
        self.trades = 0

    def deposit(self, amount: float):
        self.cash += amount

    def equity(self, price: float) -> float:
        return self.cash + self.units * price

    def exposure(self, price: float) -> float:
        eq = self.equity(price)
        return 0.0 if eq <= 0 else self.units * price / eq

    def _buy(self, spend: float, open_px: float):
        c = self.costs
        spend = min(spend, self.cash)
        if spend < c.min_order:
            return
        gross = spend / (1 + c.fee_rate)
        px = open_px * (1 + c.spread / 2 + c.slippage)
        units = gross / px
        self.cash -= spend
        self.units += units
        self.cost_paid += (spend - gross) + units * (px - open_px)
        self.trades += 1

    def _sell(self, value: float, open_px: float):
        c = self.costs
        value = min(value, self.units * open_px)
        if value < c.min_order:
            return
        units = value / open_px
        px = open_px * (1 - c.spread / 2 - c.slippage)
        gross = units * px
        fee = gross * c.fee_rate
        self.units -= units
        self.cash += gross - fee
        self.cost_paid += fee + units * (open_px - px)
        self.trades += 1

    def execute(self, order, open_px: float):
        if order is None:
            return
        if order.kind == "buy_cash":
            self._buy(order.value, open_px)
        elif order.kind == "target":
            eq = self.equity(open_px)
            diff = eq * order.value - self.units * open_px
            if diff > 0:
                self._buy(diff, open_px)
            else:
                self._sell(-diff, open_px)
        else:
            raise ValueError(order.kind)
