from collections import OrderedDict


class TTLCache:
    def __init__(self, capacity, ttl, clock):
        self._capacity = capacity
        self._ttl = ttl
        self._clock = clock
        self._entries = OrderedDict()  # key -> (value, expiry), least recently used first
        self._stats = {"hits": 0, "misses": 0, "evictions": 0, "expirations": 0}

    def get(self, key, default=None):
        if key in self._entries:
            value, expiry = self._entries[key]
            if self._clock() < expiry:
                self._entries.move_to_end(key)
                self._stats["hits"] += 1
                return value
            self._expire(key)
        self._stats["misses"] += 1
        return default

    def put(self, key, value, ttl=None):
        now = self._clock()
        if key not in self._entries and len(self._entries) >= self._capacity:
            self._make_room(now)
        self._entries[key] = (value, now + (self._ttl if ttl is None else ttl))
        self._entries.move_to_end(key)

    def __len__(self):
        now = self._clock()
        return sum(now < expiry for _, expiry in self._entries.values())

    def stats(self):
        return dict(self._stats)

    def _make_room(self, now):
        for key in [key for key, (_, expiry) in self._entries.items() if now >= expiry]:
            self._expire(key)
        if len(self._entries) >= self._capacity:
            self._entries.popitem(last=False)
            self._stats["evictions"] += 1

    def _expire(self, key):
        del self._entries[key]
        self._stats["expirations"] += 1
