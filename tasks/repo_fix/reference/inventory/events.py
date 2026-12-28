"""Tiny synchronous event bus."""


class EventBus:
    def __init__(self):
        self._subs = {}

    def on(self, name, fn):
        self._subs.setdefault(name, []).append(fn)
        return lambda: self._subs[name].remove(fn)

    def emit(self, name, **data):
        for fn in list(self._subs.get(name, [])):  # a handler may unsubscribe
            fn(**data)
