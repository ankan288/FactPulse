"""Bound expensive POST traffic per peer in a single ASGI worker."""
from collections import OrderedDict, deque
from time import monotonic

from starlette.responses import JSONResponse


class RequestLimit:
    def __init__(self, app, limit=20, window=60, capacity=4096):
        self.app = app
        self.limit, self.window, self.capacity = limit, window, capacity
        self.peers = OrderedDict()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["method"] == "POST":
            peer = (scope.get("client") or ("unknown",))[0]
            now = monotonic()
            hits = self.peers.setdefault(peer, deque())
            self.peers.move_to_end(peer)
            if len(self.peers) > self.capacity:
                self.peers.popitem(last=False)
            while hits and now - hits[0] >= self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                retry = max(1, int(self.window - (now - hits[0]) + 0.999))
                response = JSONResponse({"detail": "Too many requests"}, 429,
                                        headers={"Retry-After": str(retry)})
                return await response(scope, receive, send)
            hits.append(now)
        await self.app(scope, receive, send)
