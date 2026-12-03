import time
from typing import Callable
from django.http import HttpRequest, HttpResponse


class IPThrottlingMiddleware:
    """Ограничивает частоту запросов с одного IP-адреса."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response
        self.last_request_time: dict[str, float] = {}
        self.min_delay_seconds: float = 1.0

    def _get_client_ip(self, request: HttpRequest) -> str:
        forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "unknown")

    def __call__(self, request: HttpRequest) -> HttpResponse:
        client_ip = self._get_client_ip(request)
        now = time.monotonic()
        previous_time = self.last_request_time.get(client_ip)

        if previous_time is not None and (now - previous_time) < self.min_delay_seconds:
            return HttpResponse(
                "Слишком много запросов. Повторите попытку чуть позже.",
                status=429,
            )

        self.last_request_time[client_ip] = now
        return self.get_response(request)