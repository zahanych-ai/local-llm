"""Stock levels with reservations."""

from .events import EventBus


class OutOfStock(Exception):
    pass


class Store:
    def __init__(self, bus=None, history=None):
        self.bus = bus or EventBus()
        self.history = [] if history is None else history
        self._on_hand = {}
        self._reserved = {}
        self._orders = {}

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
        for sku, qty in lines.items():
            self._reserved[sku] = self._reserved.get(sku, 0) + qty
        self._orders[order_id] = dict(lines)
        self.history.append(("reserve", order_id, dict(lines)))
        self.bus.emit("reserved", order_id=order_id)

    def cancel(self, order_id):
        """Release an order's reservation. Raises KeyError for an unknown order."""
        for sku, qty in self._orders.pop(order_id).items():
            self._reserved[sku] -= qty
        self.history.append(("cancel", order_id))
        self.bus.emit("cancelled", order_id=order_id)
