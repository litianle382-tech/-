"""Abuse.ch Feodo Tracker - C&C 僵尸网络 IP"""
import httpx
from backend.services.crawler.base import BaseCrawler


class FeodoCrawler(BaseCrawler):
    source_name = "feodo"
    display_name = "Abuse.ch Feodo Tracker"
    source_reliability = "B"

    def fetch(self) -> list[dict]:
        url = "https://feodotracker.abuse.ch/downloads/ipblocklist.csv"
        with httpx.Client(timeout=15) as client:
            resp = client.get(url)
            resp.raise_for_status()

        items = []
        for line in resp.text.split('\n'):
            if line.startswith('#') or not line.strip():
                continue
            parts = line.split(',')
            if len(parts) >= 3:
                ip = parts[1].strip().strip('"')
                if ip.lower() in ('dst_ip', 'ip', 'destination'):
                    continue
                items.append({
                    "ioc_type": "ipv4",
                    "ioc_value": ip,
                    "event_type": "C&C 僵尸网络节点",
                    "risk_level": "高危",
                    "threat_score": 85,
                    "description": f"Feodo Tracker 标记的 C&C 服务器 IP: {ip}",
                    "tags": ["botnet", "c2", "feodo", "dridex", "emotet"],
                })
        return items
