"""A few polite requests to see why the SEC answers 403. Truthfully declared user agents only; no retries."""
import os
import re
import time
import requests
c = os.environ.get("SEC_CONTACT", "").strip()
print("contact set:", bool(c), "| length", len(c), "| has @:", "@" in c, "| printable:", c.isprintable(), "| spaces inside:", " " in c)
url = "https://data.sec.gov/submissions/CIK0000320193.json"
for label, ua in (("project + email", f"NCC research project {c}"), ("name + email", f"Harry Holt {c}")):
    r = requests.get(url, headers={"User-Agent": ua, "Accept-Encoding": "gzip, deflate"}, timeout=30)
    title = re.search(r"<title>(.*?)</title>", r.text, re.S)
    body = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[:600] if r.status_code != 200 else "ok"
    print(f"\n[{label}] status {r.status_code}, bytes {len(r.content)}\n  title: {title.group(1).strip() if title else None}\n  text: {body}")
    time.sleep(2)
