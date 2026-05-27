"""MITRE ATT&CK 映射引擎

根据威胁类型/标签自动关联 ATT&CK 技战术
内置 ATT&CK Enterprise v16 核心映射规则
"""

# 威胁类型 -> ATT&CK 技术映射规则
THREAT_TO_ATTACK = {
    "botnet": ("T1583", "T1584", "T1587"),
    "c2": ("T1071", "T1105", "T1571", "T1573"),
    "phishing": ("T1566", "T1204"),
    "malware": ("T1204", "T1059", "T1547"),
    "ransomware": ("T1486", "T1490"),
    "exploit": ("T1190", "T1210", "T1068"),
    "ddos": ("T1498", "T1499"),
    "scan": ("T1046", "T1595"),
    "credential": ("T1003", "T1110", "T1552"),
    "trojan": ("T1059", "T1204", "T1105"),
    "dridex": ("T1566", "T1204", "T1071"),
    "emotet": ("T1566", "T1204", "T1071", "T1105"),
    "cobalt_strike": ("T1059", "T1105", "T1071", "T1027"),
}

# 默认映射（未知威胁类型）
DEFAULT_TECHNIQUES = ("T1071", "T1105")


def map_threat_to_techniques(event_type: str, tags: list = None) -> list[str]:
    """根据威胁类型和标签映射 ATT&CK 技术ID"""
    technique_ids = set()

    search_text = event_type.lower()
    if tags:
        search_text += ' ' + ' '.join(str(t).lower() for t in tags)

    for keyword, techniques in THREAT_TO_ATTACK.items():
        if keyword in search_text:
            technique_ids.update(techniques)

    if not technique_ids:
        technique_ids.update(DEFAULT_TECHNIQUES)

    return sorted(technique_ids)
