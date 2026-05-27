"""IP/域名 丰富化与威胁画像 API"""
import httpx
from fastapi import APIRouter, Depends, HTTPException
from backend.middleware.auth import verify_token

router = APIRouter(prefix="/api/enrichment", tags=["威胁丰富化"])


@router.get("/ip/{ip}")
async def ip_profile(ip: str, user: dict = Depends(verify_token)):
    """IP 地理定位与威胁画像"""
    clean_ip = ip.strip().strip('"').strip("'")
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"http://ip-api.com/json/{clean_ip}?lang=zh-CN",
                timeout=5.0
            )
            data = resp.json()

            if data.get('status') == 'success':
                return {
                    "success": True,
                    "data": {
                        "ip": clean_ip,
                        "country": data.get('country', '未知'),
                        "region": data.get('regionName', '未知'),
                        "city": data.get('city', '未知'),
                        "isp": data.get('isp', '未知'),
                        "org": data.get('org', '未知'),
                        "lat": data.get('lat', 0),
                        "lon": data.get('lon', 0),
                        "timezone": data.get('timezone', ''),
                        "as_info": data.get('as', ''),
                    }
                }
            err = data.get('message', '')
            if err in ['private range', 'reserved range']:
                return {"success": False, "message": "该IP属于内网或保留地址"}
            return {"success": False, "message": f"无法解析: {err}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.get("/domain/{domain}")
async def domain_lookup(domain: str, user: dict = Depends(verify_token)):
    """域名基础信息查询"""
    clean_domain = domain.strip().strip('"').strip("'")
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"https://dns.google/resolve?name={clean_domain}&type=A",
                timeout=5.0
            )
            data = resp.json()
            return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")
