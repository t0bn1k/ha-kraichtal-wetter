from __future__ import annotations

import logging
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from aiohttp import ClientResponseError, ClientTimeout, ContentTypeError

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import UpdateFailed

_LOGGER = logging.getLogger(__name__)

REQUEST_TIMEOUT = ClientTimeout(total=10)

# Status codes that mean the API key is wrong or no longer valid; these must
# trigger the reauth flow instead of a plain update failure. Confirmed against
# the API: 401 = key missing, 403 = key invalid.
AUTH_ERROR_STATUSES = (401, 403)

# Query parameter names the API historically accepted for the key.
KEY_PARAM_NAMES = ("key", "api_key", "apikey")

# Sections this integration actually reads. Without a `section` parameter the
# API returns all eleven — including climate statistics, model comparisons and
# series we never touch. `meta` is always included and must not be requested.
# Extend this tuple when a new feature needs another section; see docs/API.md
# for what each one carries.
REQUESTED_SECTIONS = ("current", "days", "hours")

# Documented meanings for the status codes the API uses, so a failure says what
# went wrong instead of only carrying a number. 401/403 never reach this map —
# they are handled as an auth failure before it.
HTTP_STATUS_MEANINGS = {
    400: "malformed request",
    404: "unknown section requested",
    405: "method not allowed (the API only accepts GET)",
    500: "server-side problem at the API",
}


def _split_api_key(api_url: str) -> tuple[str, str | None]:
    """Split a key carried in the URL off into a separate value.

    The API accepts the key either as a `key` query parameter or as an
    `X-API-Key` header. We always use the header: aiohttp embeds the request
    URL in `ClientResponseError`'s string form, so a key in the query string
    can reach the log through any traceback or exception chain — which is
    exactly how it leaked before 0.4.4. Headers are not part of that output.
    """
    parsed = urlparse(api_url)
    params = parse_qs(parsed.query)

    key = next((params[name][0] for name in KEY_PARAM_NAMES if params.get(name)), None)
    for name in KEY_PARAM_NAMES:
        params.pop(name, None)

    flat = {k: v[0] for k, v in params.items()}
    return urlunparse(parsed._replace(query=urlencode(flat))), key


def _with_sections(api_url: str) -> str:
    """Pin the request to the sections we read (see REQUESTED_SECTIONS)."""
    parsed = urlparse(api_url)
    params = {k: v[0] for k, v in parse_qs(parsed.query).items()}
    params["section"] = ",".join(REQUESTED_SECTIONS)
    return urlunparse(parsed._replace(query=urlencode(params)))


class KraichtalWetterClient:
    def __init__(self, api_url: str, api_key: str | None, session) -> None:
        # Any key configured into the URL is moved to the header too, so no
        # code path can put it back into a request URL.
        stripped_url, url_key = _split_api_key(api_url)
        self._api_url = _with_sections(stripped_url)
        self._api_key = api_key or url_key
        self._session = session

    @property
    def _headers(self) -> dict[str, str]:
        return {"X-API-Key": self._api_key} if self._api_key else {}

    async def async_get_data(self) -> dict[str, Any]:
        async with self._session.get(
            self._api_url,
            headers=self._headers,
            timeout=REQUEST_TIMEOUT,
            # aiohttp drops only `Authorization` when a redirect leaves the
            # host; a custom header like ours would travel along and hand the
            # key to whoever the redirect points at.
            allow_redirects=False,
        ) as response:
            response.raise_for_status()
            # raise_for_status() lets 3xx pass. The target stays out of the
            # message: it is not ours to vouch for and may echo the request.
            if 300 <= response.status < 400:
                raise UpdateFailed(f"HTTP {response.status}: unexpected redirect")
            data = await response.json()

        if not isinstance(data, dict):
            raise UpdateFailed("API returned an unexpected payload")

        if not data.get("ok", True):
            # The API explains itself in `error` ("Unbekannte Sektion: …").
            # Passing that through is what makes the failure diagnosable in the
            # UI instead of a bare "unsuccessful response".
            reason = data.get("error")
            raise UpdateFailed(str(reason) if reason else "API returned an unsuccessful response")

        return data

    async def async_update(self) -> dict[str, Any]:
        try:
            return await self.async_get_data()
        except UpdateFailed:
            raise
        except ContentTypeError:
            # A subclass of ClientResponseError, raised by `response.json()`
            # after a 2xx — a maintenance page, say. Caught first, or it would
            # surface as a baffling "HTTP error 200".
            raise UpdateFailed("API returned no JSON") from None
        except ClientResponseError as err:
            # Never log `err` itself and never chain it via `from err`: its
            # string form carries the request URL. The key no longer rides in
            # that URL (see _split_api_key), but keep both guards so a future
            # query parameter cannot quietly become a leak again.
            if err.status in AUTH_ERROR_STATUSES:
                _LOGGER.warning(
                    "Kraichtal Wetter rejected the API key (HTTP %s), starting reauth",
                    err.status,
                )
                raise ConfigEntryAuthFailed("Invalid API key") from None

            # Debug only: the coordinator logs the UpdateFailed message itself,
            # once when the API goes down and once when it recovers. Logging at
            # error here would repeat it every scan_interval for the whole
            # outage.
            meaning = HTTP_STATUS_MEANINGS.get(err.status)
            _LOGGER.debug(
                "Kraichtal Wetter HTTP error: %s %s", err.status, meaning or err.message
            )
            raise UpdateFailed(
                f"HTTP {err.status}: {meaning}" if meaning else f"HTTP error {err.status}"
            ) from None
        except TimeoutError:
            # Usually carries no text at all, which left the API status sensor
            # at a bare "Update failed: ".
            raise UpdateFailed(f"Timeout after {REQUEST_TIMEOUT.total} s") from None
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("Kraichtal Wetter update failed: %s", err)
            raise UpdateFailed(f"Update failed: {err}") from None
