"""Abuse.ch ThreatFox - 多类型 IOC 聚合"""
import httpx
from backend.services.crawler.base import BaseCrawler

IOC_TYPE_MAP = {
    'ip:port': 'ipv4',
    'domain': 'domain',
    'url': 'url',
}


class ThreatFoxCrawler(BaseCrawler):
    source_name = "threatfox"
    display_name = "Abuse.ch ThreatFox"
    source_reliability = "B"

    def fetch(self) -> list[dict]:
        url = "https://threatfox.abuse.ch/export/json/recent/"
        with httpx.Client(timeout=15) as client:
            resp = client.post(url)
            resp.raise_for_status()
            data = resp.json()

        items = []
        # data 格式: {id: [{ioc_value, ioc_type, threat_type, malware_printable, ...}], ...}
        for ioc_id, entries in data.items():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                ioc_val = entry.get('ioc_value', '')
                ioc_type_raw = entry.get('ioc_type', 'domain')
                ioc_type = IOC_TYPE_MAP.get(ioc_type_raw, 'domain')
                threat_type = entry.get('threat_type', 'unknown')
                malware = entry.get('malware_printable',
                           entry.get('malware', '未知'))

                if not ioc_val:
                    continue
                # ip:port 类型只取 IP 部分
                if ioc_type_raw == 'ip:port' and ':' in str(ioc_val):
                    ioc_val = str(ioc_val).split(':')[0]

                items.append({
                    "ioc_type": ioc_type,
                    "ioc_value": str(ioc_val).strip(),
                    "event_type": f"恶意软件 ({malware})",
                    "risk_level": "高危" if threat_type in ('botnet_cc', 'payload') else "中危",
                    "threat_score": 85 if threat_type == 'botnet_cc' else 70,
                    "description": f"ThreatFox: {malware} - {threat_type}",
                    "tags": [malware, threat_type, "threatfox"],
                })
        return items
