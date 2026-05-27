"""AlienVault OTX - 社区威胁情报 (需API Key)"""
import httpx
import logging
from backend.services.crawler.base import BaseCrawler
from backend.config import OTX_API_KEY

logger = logging.getLogger(__name__)


class AlienVaultCrawler(BaseCrawler):
    source_name = "alienvault_otx"
    display_name = "AlienVault OTX"
    source_reliability = "C"

    def fetch(self) -> list[dict]:
        # OTX 需要 API Key，从 .env 配置读取，无 Key 时优雅降级
        api_key = OTX_API_KEY if OTX_API_KEY else None
        headers = {'X-OTX-API-KEY': api_key} if api_key else {}

        url = "https://otx.alienvault.com/api/v1/pulses/subscribed?limit=10"
        with httpx.Client(timeout=15) as client:
            resp = client.get(url, headers=headers)
            if resp.status_code in (401, 403):
                logger.warning("OTX需要API Key，跳过采集。注册地址: https://otx.alienvault.com")
                return []
            resp.raise_for_status()
            data = resp.json()

        items = []
        for pulse in data.get('results', []):
            pulse_name = pulse.get('name', '')
            pulse_desc = pulse.get('description', '')
            tags = pulse.get('tags', [])

            for indicator in pulse.get('indicators', []):
                ioc_t = indicator.get('type', '')
                ioc_val = indicator.get('indicator', '')
                if ioc_t not in ('IPv4', 'domain', 'URL', 'FileHash-MD5',
                                 'FileHash-SHA1', 'FileHash-SHA256', 'email'):
                    continue
                type_map = {
                    'IPv4': 'ipv4', 'domain': 'domain', 'URL': 'url',
                    'FileHash-MD5': 'hash_md5', 'FileHash-SHA1': 'hash_sha1',
                    'FileHash-SHA256': 'hash_sha256', 'email': 'email'
                }
                items.append({
                    "ioc_type": type_map.get(ioc_t, 'ipv4'),
                    "ioc_value": ioc_val.strip(),
                    "event_type": f"OTX: {pulse_name[:80]}",
                    "risk_level": "中危",
                    "threat_score": 70,
                    "description": pulse_desc[:500] if pulse_desc else pulse_name,
                    "tags": tags[:10] + ["otx"],
                })
        return items
