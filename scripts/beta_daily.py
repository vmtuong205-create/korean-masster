"""Generate daily reviewed lessons via a configured Lumora Beta endpoint."""
import json
import os
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

base = os.environ["LUMORA_BETA_URL"].rstrip("/")
token = os.environ["UPDATE_TOKEN"]
if not base.startswith("https://") or "beta" not in base or len(token) < 32:
    raise SystemExit("Configure the HTTPS beta URL and a separate update token.")
total = dict(words=0, grammar=0, phrases=0)
for slot in range(5):
    for attempt in range(3):
        try:
            req = Request(base + "/api/admin/daily", data=json.dumps({"slot":slot}).encode(),
                          headers={"Content-Type":"application/json","X-Update-Token":token},method="POST")
            with urlopen(req, timeout=100) as response:
                result = json.load(response)
            for key in total:
                total[key] += int(result.get(key,0))
            break
        except HTTPError as exc:
            if exc.code not in (409,429,502,503,504) or attempt == 2:
                raise SystemExit(f"Slot {slot}: HTTP {exc.code}")
        except (TimeoutError, URLError):
            if attempt == 2:
                raise SystemExit(f"Slot {slot}: connection failed")
        time.sleep(30*(attempt+1))
print(json.dumps(total))
