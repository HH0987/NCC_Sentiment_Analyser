"""Two polite requests to see which SEC hosts answer from this machine. Declared user agent, no retries."""
import os
import requests
ua = {"User-Agent": f"NCC research project {os.environ.get('SEC_CONTACT', '').strip()}", "Accept-Encoding": "gzip, deflate"}
for url in ("https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json", "https://www.sec.gov/files/company_tickers.json",
            "https://data.sec.gov/submissions/CIK0000320193.json"):
    try:
        r = requests.get(url, headers=ua, timeout=30)
        print(r.status_code, len(r.content), url, "|", r.text[:120].replace("\n", " ") if r.status_code != 200 else "ok")
    except Exception as e:  # noqa: BLE001
        print("error", url, e)
