"""Abuse.ch URLhaus - 恶意 URL 分发站点"""
import httpx
from backend.services.crawler.base import BaseCrawler


class URLhausCrawler(BaseCrawler):
    source_name = "urlhaus"
    display_name = "Abuse.ch URLhaus"
    source_reliability = "B"

    def fetch(self) -> list[dict]:
        url = "https://urlhaus.abuse.ch/downloads/csv_recent/"
        with httpx.Client(timeout=15) as client:
            resp = client.get(url)
            resp.raise_for_status()

        items = []
        count = 0
        for line in resp.text.split('\n'):
            if line.startswith('#') or not line.strip():
                continue
            parts = line.split(',')
            if len(parts) < 6:
                continue
            # CSV format: id,dateadded,url,url_status,threat,tags,urlhaus_link,reporter
            url_val = parts[2].strip().strip('"')
            threat_type = parts[4].strip().strip('"') if len(parts) > 4 else 'malware_download'

            if not url_val or url_val.lower() in ('url', ''):
                continue
            if not url_val.startswith('http'):
                continue
            if len(url_val) > 500:
                continue

            risk = '高危' if threat_type.lower() in ('malware_download', 'emotet', 'dridex', 'cobaltstrike') else '中危'
            items.append({
                "ioc_type": "url",
                "ioc_value": url_val,
                "event_type": f"恶意URL ({threat_type})",
                "risk_level": risk,
                "threat_score": 85 if risk == '高危' else 65,
                "description": f"URLhaus标记: {threat_type}",
                "tags": ["malware", "urlhaus", threat_type],
            })

            count += 1
            if count >= 50:
                break

        return items
