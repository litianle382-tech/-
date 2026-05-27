"""STIX 2.1 格式转换器

将系统内的告警/IOC 转换为 STIX 2.1 Indicator + Sighting 对象
支持导入导出 STIX Bundle JSON
"""
import uuid
from datetime import datetime, timezone
from typing import Optional
from backend.models.alert import Alert


# 固定系统 Identity ID，确保导出的 STIX Bundle 引用一致性
TIX_IDENTITY_ID = "identity--11111111-1111-4111-8111-111111111111"


def _make_stix_id(obj_type: str, value: str = None) -> str:
    """生成 STIX 格式 ID, identity 使用固定值"""
    if obj_type == "identity":
        return TIX_IDENTITY_ID
    uid = str(uuid.uuid4())
    return f"{obj_type}--{uid}"


def alert_to_stix_indicator(alert: Alert) -> dict:
    """将告警转换为 STIX 2.1 Indicator 对象"""
    pattern_map = {
        'ipv4': f"[ipv4-addr:value = '{alert.ioc_value}']",
        'domain': f"[domain-name:value = '{alert.ioc_value}']",
        'url': f"[url:value = '{alert.ioc_value}']",
        'hash_md5': f"[file:hashes.MD5 = '{alert.ioc_value}']",
        'hash_sha1': f"[file:hashes.SHA-1 = '{alert.ioc_value}']",
        'hash_sha256': f"[file:hashes.SHA-256 = '{alert.ioc_value}']",
        'email': f"[email-addr:value = '{alert.ioc_value}']",
    }

    stix_id = _make_stix_id("indicator")
    indicator = {
        "type": "indicator",
        "spec_version": "2.1",
        "id": stix_id,
        "created": (alert.created_at.isoformat() if alert.created_at
                    else datetime.now(timezone.utc).isoformat()),
        "modified": (alert.updated_at.isoformat() if alert.updated_at
                     else datetime.now(timezone.utc).isoformat()),
        "name": f"{alert.event_type}: {alert.ioc_value}",
        "description": alert.description or "",
        "indicator_types": ["malicious-activity"],
        "pattern": pattern_map.get(alert.ioc_type, f"[ipv4-addr:value = '{alert.ioc_value}']"),
        "pattern_type": "stix",
        "valid_from": (alert.first_seen.isoformat() if alert.first_seen
                       else datetime.now(timezone.utc).isoformat()),
        "labels": alert.tags or [],
        "confidence": alert.threat_score,
        "created_by_ref": _make_stix_id("identity", "tix-platform"),
        "object_marking_refs": ["marking-definition--613f2e26-407d-48c7-9eca-b8e91df99dc9"],
    }
    return indicator


def alert_to_stix_sighting(alert: Alert) -> Optional[dict]:
    """生成 STIX Sighting（观测记录）"""
    if not alert.stix_id:
        return None
    return {
        "type": "sighting",
        "spec_version": "2.1",
        "id": _make_stix_id("sighting"),
        "created": datetime.now(timezone.utc).isoformat(),
        "modified": datetime.now(timezone.utc).isoformat(),
        "first_seen": (alert.first_seen.isoformat() if alert.first_seen
                       else datetime.now(timezone.utc).isoformat()),
        "last_seen": (alert.last_seen.isoformat() if alert.last_seen
                      else datetime.now(timezone.utc).isoformat()),
        "count": 1,
        "sighting_of_ref": alert.stix_id,
        "where_sighted_refs": [_make_stix_id("identity", "tix-platform")],
    }


def build_stix_bundle(alerts: list[Alert]) -> dict:
    """构建 STIX 2.1 Bundle"""
    identity = {
        "type": "identity",
        "spec_version": "2.1",
        "id": _make_stix_id("identity", "tix-platform"),
        "created": datetime.now(timezone.utc).isoformat(),
        "modified": datetime.now(timezone.utc).isoformat(),
        "name": "TIX Threat Intelligence Platform",
        "identity_class": "organization",
    }
    marking = {
        "type": "marking-definition",
        "spec_version": "2.1",
        "id": "marking-definition--613f2e26-407d-48c7-9eca-b8e91df99dc9",
        "created": "2024-01-01T00:00:00Z",
        "definition_type": "statement",
        "definition": {"statement": "TLP:AMBER"},
    }

    indicators = []
    sightings = []
    for alert in alerts:
        indicator = alert_to_stix_indicator(alert)
        alert.stix_id = indicator["id"]  # 回写 stix_id
        indicators.append(indicator)

        sighting = alert_to_stix_sighting(alert)
        if sighting:
            sightings.append(sighting)

    return {
        "type": "bundle",
        "id": f"bundle--{uuid.uuid4()}",
        "objects": [identity, marking] + indicators + sightings,
    }


def parse_stix_bundle(bundle: dict) -> list[dict]:
    """解析 STIX Bundle，提取 Indicator，返回标准化的 IOC 列表"""
    items = []
    pattern_type_map = {
        'ipv4-addr:value': ('ipv4', 'value'),
        'domain-name:value': ('domain', 'value'),
        'url:value': ('url', 'value'),
        "file:hashes.MD5": ('hash_md5', 'MD5'),
        "file:hashes.SHA-1": ('hash_sha1', 'SHA-1'),
        "file:hashes.SHA-256": ('hash_sha256', 'SHA-256'),
        'email-addr:value': ('email', 'value'),
    }

    for obj in bundle.get('objects', []):
        if obj.get('type') != 'indicator':
            continue

        pattern = obj.get('pattern', '')
        ioc_type = 'ipv4'
        ioc_value = ''

        for pat_key, (ioc_t, val_key) in pattern_type_map.items():
            if pat_key in pattern:
                ioc_type = ioc_t
                import re
                match = re.search(r"=\s*'([^']+)'", pattern)
                if match:
                    ioc_value = match.group(1)
                break

        if not ioc_value:
            continue

        items.append({
            "ioc_type": ioc_type,
            "ioc_value": ioc_value,
            "event_type": obj.get('name', 'STIX Import'),
            "risk_level": '高危' if obj.get('confidence', 50) >= 70 else '中危',
            "threat_score": obj.get('confidence', 50),
            "source": 'stix_import',
            "description": obj.get('description', ''),
            "tags": obj.get('labels', []),
            "stix_id": obj.get('id', ''),
        })

    return items
