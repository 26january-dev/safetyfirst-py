import aiohttp
import requests
import time as tm

URL = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"

# TTL or Time To Live data
TTL = 30

# Cache data and fetched time
_cached = None
_fetched_at = 0.0

# Get the BMKG API HTTP Code Status
HTTP_STATUS = {
    200: "OK",
    201: "CREATED",
    301: "REDIRECT",
    400: "BAD REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT FOUND",
    429: "RATE LIMITED",
    500: "SERVER ERROR",
    502: "BAD GATEWAY",
    503: "SERVICE UNAVAILABLE",
    504: "GATEWAY TIMEOUT",
}
response = requests.get(URL, timeout=10)
_last_status = response.status_code
api_http_code = f"{HTTP_STATUS.get(_last_status, 'UNKNOWN STATUS')} ({_last_status})"
#    if _last_status == 200:
#        api_http_code = f"HTTP OK ({_last_status})"
#    elif _last_status == 404:
#        api_http_code = f"NOT FOUND ({_last_status})"
#    elif _last_status == 420:
#        api_http_code = f"RATE LIMITED ({_last_status})"
#    elif _last_status == 500:
#        api_http_code = f"SERVER ERROR ({_last_status})"
#    else:
#        api_http_code = f"UNKNOWN "


# Cache Status
if _cached == None:
    cache_status="EMPTY"
elif tm.monotonic() - _fetched_at < TTL:
    cache_status="FRESH"
elif tm.monotonic() - _fetched_at > TTL:
    cache_status="STALE"
else:
    cache_status="INVALID OR EXPIRED"

async def get_latest_quake():
    global _cached, _fetched_at
    if _cached is not None and tm.monotonic() - _fetched_at < TTL:
        return _cached
    print("fetching from BMKG autogempa.json")
    async with aiohttp.ClientSession() as session:
        async with session.get(URL) as resp:
            data = await resp.json()
    _cached = data
    _fetched_at = tm.monotonic()
    return data