"""MITRE ATT&CK 数据初始化脚本

将 ATT&CK Enterprise 核心技术数据写入 attack_patterns 表
运行: python -m backend.seed_attack
"""
from backend.models import SessionLocal
from backend.models.attack_pattern import AttackPattern

ATTACK_TECHNIQUES = [
    # 侦察 TA0043
    ("T1595", "Active Scanning", "TA0043", "主动扫描目标网络以获取信息", "监控异常扫描流量"),
    ("T1592", "Gather Victim Host Information", "TA0043", "收集目标主机配置信息", "限制公开信息暴露"),
    ("T1590", "Gather Victim Network Information", "TA0043", "收集目标网络拓扑信息", "网络边界防护"),
    # 资源开发 TA0042
    ("T1583", "Acquire Infrastructure", "TA0042", "获取/租用攻击基础设施", "威胁情报监控已知恶意基础设施"),
    ("T1584", "Compromise Infrastructure", "TA0042", "攻陷第三方基础设施", "监控异常DNS解析"),
    ("T1587", "Develop Capabilities", "TA0042", "开发恶意软件/工具", "恶意软件样本分析"),
    # 初始访问 TA0001
    ("T1566", "Phishing", "TA0001", "通过钓鱼邮件获取初始访问", "邮件安全网关检测可疑附件/链接"),
    ("T1190", "Exploit Public-Facing Application", "TA0001", "利用面向公网的应用漏洞", "及时修补漏洞/WAF防护"),
    ("T1078", "Valid Accounts", "TA0001", "使用合法凭据登录", "MFA + 异常登录检测"),
    ("T1189", "Drive-by Compromise", "TA0001", "通过网站挂马入侵", "Web过滤+终端防护"),
    # 执行 TA0002
    ("T1059", "Command and Scripting Interpreter", "TA0002", "利用命令行/脚本执行恶意代码", "PowerShell日志监控"),
    ("T1204", "User Execution", "TA0002", "诱导用户执行恶意文件", "禁用宏/附件扫描"),
    ("T1203", "Exploitation for Client Execution", "TA0002", "利用客户端漏洞执行", "及时更新客户端软件"),
    ("T1569", "System Services", "TA0002", "利用系统服务执行", "服务创建监控"),
    # 持久化 TA0003
    ("T1547", "Boot or Logon Autostart Execution", "TA0003", "利用启动项/登录脚本维持", "启动项变更审计"),
    ("T1543", "Create or Modify System Process", "TA0003", "修改系统服务进程", "系统服务变更监控"),
    ("T1053", "Scheduled Task/Job", "TA0003", "利用计划任务维持持久化", "计划任务变更审计"),
    # 提权 TA0004
    ("T1068", "Exploitation for Privilege Escalation", "TA0004", "利用漏洞提权", "补丁管理"),
    ("T1548", "Abuse Elevation Control Mechanism", "TA0004", "滥用权限提升机制", "UAC配置监控"),
    # 防御规避 TA0005
    ("T1027", "Obfuscated Files or Information", "TA0005", "混淆文件/代码以规避检测", "静态+动态分析"),
    ("T1562", "Impair Defenses", "TA0005", "破坏/禁用防御机制", "安全产品防篡改"),
    ("T1070", "Indicator Removal", "TA0005", "清除入侵痕迹", "日志完整性保护"),
    ("T1036", "Masquerading", "TA0005", "伪装合法文件/进程", "文件签名验证"),
    # 凭据访问 TA0006
    ("T1003", "OS Credential Dumping", "TA0006", "操作系统凭据转储", "LSASS进程保护"),
    ("T1110", "Brute Force", "TA0006", "暴力破解", "账户锁定策略+MFA"),
    ("T1552", "Unsecured Credentials", "TA0006", "获取未安全存储的凭据", "凭据安全存储"),
    ("T1555", "Credentials from Password Stores", "TA0006", "从密码存储中窃取凭据", "加密密码存储"),
    # 发现 TA0007
    ("T1046", "Network Service Discovery", "TA0007", "网络服务扫描发现", "异常端口扫描检测"),
    ("T1082", "System Information Discovery", "TA0007", "系统信息收集", "异常系统命令监控"),
    ("T1018", "Remote System Discovery", "TA0007", "远程系统探测", "网络流量基线分析"),
    # 横向移动 TA0008
    ("T1210", "Exploitation of Remote Services", "TA0008", "利用远程服务漏洞横向移动", "网络分段+补丁管理"),
    ("T1021", "Remote Services", "TA0008", "通过远程服务连接", "RDP/SSH访问控制"),
    ("T1550", "Use Alternate Authentication Material", "TA0008", "使用替代认证材料", "异常认证检测"),
    # 收集 TA0009
    ("T1560", "Archive Collected Data", "TA0009", "打包收集到的数据", "异常文件压缩行为"),
    ("T1005", "Data from Local System", "TA0009", "从本地系统收集数据", "DLP方案"),
    ("T1074", "Data Staged", "TA0009", "数据暂存", "异常文件目录监控"),
    # 命令与控制 TA0011
    ("T1071", "Application Layer Protocol", "TA0011", "利用应用层协议通信", "DNS/HTTP流量分析"),
    ("T1105", "Ingress Tool Transfer", "TA0011", "传输攻击工具", "异常文件下载检测"),
    ("T1571", "Non-Standard Port", "TA0011", "非标准端口通信", "端口白名单策略"),
    ("T1573", "Encrypted Channel", "TA0011", "加密信道通信", "TLS解密+流量分析"),
    ("T1090", "Proxy", "TA0011", "使用代理中转", "已知代理节点黑名单"),
    # 数据渗出 TA0010
    ("T1041", "Exfiltration Over C2 Channel", "TA0010", "通过C2信道渗出数据", "出站流量监控"),
    ("T1567", "Exfiltration Over Web Service", "TA0010", "通过Web服务渗出", "云存储访问控制"),
    # 影响 TA0040
    ("T1486", "Data Encrypted for Impact", "TA0040", "加密数据 (勒索)", "备份+行为检测"),
    ("T1490", "Inhibit System Recovery", "TA0040", "破坏系统恢复能力", "备份保护+卷影副本"),
    ("T1498", "Network Denial of Service", "TA0040", "网络拒绝服务", "DDoS防护+流量清洗"),
    ("T1499", "Endpoint Denial of Service", "TA0040", "端点拒绝服务", "资源限制+监控"),
    ("T1485", "Data Destruction", "TA0040", "数据破坏", "备份+完整性监控"),
]


def seed():
    db = SessionLocal()
    try:
        for tech_id, name, tactic, desc, detection in ATTACK_TECHNIQUES:
            existing = db.query(AttackPattern).filter(
                AttackPattern.technique_id == tech_id).first()
            if not existing:
                db.add(AttackPattern(
                    technique_id=tech_id,
                    name=name,
                    tactic=tactic,
                    description=desc,
                    detection_hints=detection,
                    platforms=["Windows", "Linux", "macOS"],
                    data_sources=["Network Traffic", "Process Monitoring", "File Monitoring"],
                ))
        db.commit()
        print(f"ATT&CK 初始化完成: {len(ATTACK_TECHNIQUES)} 条技术")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
