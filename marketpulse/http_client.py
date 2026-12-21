import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def fetch_json(request, timeout=20):
    retryable = {429, 500, 502, 503, 504}

    for attempt in range(3):
        delay = 2 ** (attempt + 1)

        try:
            with urlopen(request, timeout=timeout) as response:
                return json.load(response)

        except HTTPError as exc:
            exc.close()
            if exc.code not in retryable or attempt == 2:
                raise RuntimeError(
                    f"API request failed: HTTP {exc.code}"
                ) from None

            if exc.code == 429:
                retry_after = exc.headers.get("Retry-After")

                if retry_after:
                    if not retry_after.isdigit() or int(retry_after) > 30:
                        raise RuntimeError("Rate limited; try again later") from None
                    delay = max(delay, int(retry_after))
                else:
                    delay = max(delay, 5)

        except (URLError, TimeoutError):
            if attempt == 2:
                raise RuntimeError("API connection failed") from None

        time.sleep(delay)