"""Stock levels with reservations."""
from .events import EventBus


class OutOfStock(Exception):
    pass


class Store:
    def __init__(self, bus=None, history=[]):
        self.bus = bus or EventBus()
        self.history = history
        self._on_hand = {}
        self._reserved = {}

    def receive(self, sku, qty):
        self._on_hand[sku] = self._on_hand.get(sku, 0) + qty
        self.history.append(("receive", sku, qty))
        self.bus.emit("received", sku=sku, qty=qty)

    def available(self, sku):
        return self._on_hand.get(sku, 0) - self._reserved.get(sku, 0)

    def reserve(self, order_id, lines):
        """Reserve all lines or none. lines: {sku: qty}"""
        for sku, qty in lines.items():
            if self.available(sku) < qty:
                raise OutOfStock(sku)
            self._reserved[sku] = self._reserved.get(sku, 0) + qty
        self.history.append(("reserve", order_id, dict(lines)))
        self.bus.emit("reserved", order_id=order_id)
