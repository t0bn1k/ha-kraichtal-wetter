from homeassistant.util import dt as dt_util

DOMAIN = "kraichtal_wetter"

# The API states its times in Europe/Berlin, whatever the Home Assistant
# instance is set to (see docs/API.md), so its labels and clock times are read
# in that zone rather than the local one.
API_TIME_ZONE = dt_util.get_time_zone("Europe/Berlin")

CONF_API_URL = "api_url"
CONF_API_KEY = "key"
CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 300

# The API caches its response for five minutes server-side, so a shorter
# interval cannot return anything new — it only costs the operator requests.
# Enforced in both flows and again at setup, since the schema does not reach a
# value already stored in an existing entry.
MIN_SCAN_INTERVAL = 300
PLATFORMS = ["sensor", "weather"]

# Default Kraichtal Wetter URL (hardcoded per request)
DEFAULT_API_URL = "https://kraichtal-wetter.de/dashboard/api.php"

# The "Visit" link on the device page. Deliberately not the API URL: that
# only answers 401 in a browser, and an entry from before 0.4.4 still stores
# the key in its URL, which would end up in the link and the device registry.
WEBSITE_URL = "https://kraichtal-wetter.de"

# Where users request their own API key. Passed into the config flow as a
# description placeholder rather than written into the translations: hassfest
# rejects a literal URL in any translated string.
APPLY_URL = "https://kraichtal-wetter.de/dashboard/apply.php"
