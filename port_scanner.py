"""Multi-threaded TCP port scanner with service names and light banners."""

import argparse
import concurrent.futures
import socket

COMMON_PORTS = {
    20: "FTP-Data", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 67: "DHCP", 69: "TFTP", 80: "HTTP", 110: "POP3",
    111: "RPC", 119: "NNTP", 123: "NTP", 135: "MSRPC", 137: "NetBIOS",
    139: "NetBIOS", 143: "IMAP", 161: "SNMP", 389: "LDAP", 443: "HTTPS",
    445: "SMB", 465: "SMTPS", 514: "Syslog", 587: "SMTP-Submission",
    631: "IPP", 636: "LDAPS", 993: "IMAPS", 995: "POP3S", 1080: "SOCKS",
    1433: "MSSQL", 1521: "Oracle", 1723: "PPTP", 2049: "NFS",
    2375: "Docker", 3000: "Dev-Server", 3306: "MySQL", 3389: "RDP",
    4444: "Metasploit", 5000: "Dev-Server", 5432: "PostgreSQL",
    5601: "Kibana", 5900: "VNC", 6379: "Redis", 8000: "HTTP-Alt",
    8080: "HTTP-Proxy", 8443: "HTTPS-Alt", 8888: "HTTP-Alt",
    9000: "PHP-FPM", 9090: "Web-Admin", 9200: "Elasticsearch",
    27017: "MongoDB",
}

TOP_PORTS = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389,
             5432, 6379, 8080, 8443, 27017]


def parse_ports(spec):
    """Accept '80,443' or '1-1024' or 'top'."""
    if not spec:
        return sorted(COMMON_PORTS)
    spec = str(spec).strip().lower()
    if spec in ("top", "common", "default"):
        return TOP_PORTS
    ports = set()
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            start, end = chunk.split("-", 1)
            ports.update(range(int(start), int(end) + 1))
        else:
            ports.add(int(chunk))
    return sorted(p for p in ports if 0 < p < 65536)


def _grab_banner(sock):
    try:
        sock.settimeout(0.4)
        if 80 in (80, 8080, 8000, 8888, 3000, 5000, 9090):
            pass
        sock.sendall(b"HEAD / HTTP/1.0\r\nHost: localhost\r\n\r\n")
        data = sock.recv(200)
        text = data.decode("latin-1", "replace").splitlines()
        return text[0].strip() if text else ""
    except Exception:
        return ""


def _check_port(target, port, timeout):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        if sock.connect_ex((target, port)) == 0:
            service = COMMON_PORTS.get(port, "unknown")
            banner = _grab_banner(sock)
            return {"port": port, "service": service, "banner": banner}
    except OSError:
        pass
    finally:
        sock.close()
    return None


def scan_target(target, ports=None, threads=200, timeout=0.6, log_callback=None):
    log = log_callback or print
    try:
        ip = socket.gethostbyname(target)
    except Exception as exc:
        log(f"[!] Cannot resolve {target}: {exc}")
        return []

    port_list = ports if isinstance(ports, list) else parse_ports(ports)
    log(f"[*] Target: {target} ({ip})")
    log(f"[*] Scanning {len(port_list)} ports with {min(threads, len(port_list))} threads...")

    open_ports = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(threads, len(port_list))) as pool:
        futures = [pool.submit(_check_port, ip, p, timeout) for p in port_list]
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            if res:
                open_ports.append(res)
                label = f"{res['port']:<6} {res['service']:<14}" + (f" {res['banner']}" if res["banner"] else "")
                log(f"[+] OPEN  {label}")

    open_ports.sort(key=lambda r: r["port"])
    if open_ports:
        log(f"\n[*] Done. {len(open_ports)} open port(s): " + ", ".join(str(p["port"]) for p in open_ports))
    else:
        log("\n[*] Done. No open ports found.")
    return open_ports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cyber Lab PRO port scanner")
    parser.add_argument("target", nargs="?", default="127.0.0.1")
    parser.add_argument("-p", "--ports", default="top", help="Ports: 'top', '80,443' or '1-1024'")
    args = parser.parse_args()
    scan_target(args.target, args.ports)
