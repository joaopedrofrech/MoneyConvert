from __future__ import annotations

import json
import ssl
from datetime import date, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import certifi

from moneyconvert.config.settings import API_BASE_URL, FALLBACK_RATES_TO_BRL, MAX_API_RESPONSE_BYTES


class ExchangeAPIError(RuntimeError):
    """Raised when online exchange data cannot be loaded."""


class ExchangeRateClient:
    # consulta taxas atuais e históricas na api
    def __init__(self, timeout: int = 8) -> None:
        self.timeout = timeout
        self.base_url = API_BASE_URL
        self.ssl_context = self._create_ssl_context()

    def get_rate(self, source: str, target: str) -> tuple[float, bool]:
        if source == target:
            return 1.0, True

        # usa a taxa local quando a consulta online falha
        try:
            payload = self._get_json(f"{self.base_url}/rate/{source}/{target}")
            return float(payload["rate"]), True
        except (KeyError, TypeError, ValueError, ExchangeAPIError):
            return self.get_fallback_rate(source, target), False

    def get_history(self, source: str, target: str, days: int) -> tuple[list[tuple[date, float]], bool]:
        end = date.today()
        start = end - timedelta(days=max(days - 1, 1))

        try:
            payload = self._get_json(
                f"{self.base_url}/rates?base={source}&quotes={target}&from={start.isoformat()}&to={end.isoformat()}"
            )
            points = [
                (date.fromisoformat(item["date"]), float(item["rate"]))
                for item in payload
                if item.get("quote") == target
            ]
            if points:
                return points, True
        except (KeyError, TypeError, ValueError, ExchangeAPIError):
            pass

        return self.get_fallback_history(source, target, days), False

    def _get_json(self, url: str) -> dict:
        # limita o tamanho da resposta recebida por segurança
        try:
            request = Request(url, headers={"User-Agent": "MoneyConvert/0.1"})
            with urlopen(request, timeout=self.timeout, context=self.ssl_context) as response:
                raw_body = response.read(MAX_API_RESPONSE_BYTES + 1)
                if len(raw_body) > MAX_API_RESPONSE_BYTES:
                    raise ExchangeAPIError("API response is too large.")
                return json.loads(raw_body.decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ExchangeAPIError(str(exc)) from exc

    @staticmethod
    def get_fallback_rate(source: str, target: str) -> float:
        if source not in FALLBACK_RATES_TO_BRL or target not in FALLBACK_RATES_TO_BRL:
            raise ExchangeAPIError("Fallback rate unavailable for selected pair.")
        source_brl = FALLBACK_RATES_TO_BRL[source]
        target_brl = FALLBACK_RATES_TO_BRL[target]
        return source_brl / target_brl

    def get_fallback_history(self, source: str, target: str, days: int) -> list[tuple[date, float]]:
        base = self.get_fallback_rate(source, target)
        total_days = max(days, 2)
        start = date.today() - timedelta(days=total_days - 1)
        movement = [0.0, -0.006, 0.004, -0.011, 0.008, 0.002, -0.004, 0.013, -0.007, 0.005]
        points = []
        for index in range(total_days):
            drift = (index / max(total_days - 1, 1)) * 0.006
            variation = movement[index % len(movement)] + drift
            points.append((start + timedelta(days=index), round(base * (1 + variation), 6)))
        return points

    @staticmethod
    def _create_ssl_context() -> ssl.SSLContext:
        # prioriza o pacote de certificados instalado pelo requirements
        candidates = [
            Path(certifi.where()),
            Path("/etc/ssl/cert.pem"),
            Path("/opt/homebrew/etc/openssl@3/cert.pem"),
        ]
        for cafile in candidates:
            if cafile.exists():
                return ssl.create_default_context(cafile=str(cafile))
        return ssl.create_default_context()
