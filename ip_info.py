"""IP geolocation and network intelligence."""

import requests

FIELDS = ("status,message,query,country,countryCode,regionName,city,isp,org,as,"
          "lat,lon,timezone,proxy,hosting,mobile")


def get_ip_info(ip=""):
    ip = (ip or "").strip()
    try:
        url = f"http://ip-api.com/json/{ip}?fields={FIELDS}"
        data = requests.get(url, timeout=8).json()
    except Exception as exc:
        return {"Error": str(exc)}

    if data.get("status") != "success":
        return {"Error": data.get("message", "Lookup failed.")}

    flags = []
    if data.get("proxy"):
        flags.append("proxy/VPN")
    if data.get("hosting"):
        flags.append("hosting/datacenter")
    if data.get("mobile"):
        flags.append("mobile network")

    return {
        "IP": data.get("query"),
        "Location": f"{data.get('city', '?')}, {data.get('regionName', '?')}, {data.get('country', '?')}",
        "ISP": data.get("isp"),
        "Organisation": data.get("org"),
        "ASN": data.get("as"),
        "Coordinates": f"{data.get('lat')}, {data.get('lon')}",
        "Timezone": data.get("timezone"),
        "Network type": ", ".join(flags) if flags else "residential/unknown",
    }
