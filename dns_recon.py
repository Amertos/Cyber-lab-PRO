"""DNS reconnaissance with a small built-in DNS client (no extra dependencies)."""

import random
import socket
import struct

RECORD_TYPES = {
    "A": 1, "NS": 2, "CNAME": 5, "SOA": 6,
    "MX": 15, "TXT": 16, "AAAA": 28, "SRV": 33, "CAA": 257,
}

TYPE_NAMES = {v: k for k, v in RECORD_TYPES.items()}
RESOLVERS = ["8.8.8.8", "1.1.1.1", "9.9.9.9"]

MAIL_PROVIDERS = {
    "google": "Google Workspace / Gmail",
    "outlook": "Microsoft 365 / Outlook",
    "protection.outlook": "Microsoft 365 / Outlook",
    "yahoodns": "Yahoo Mail",
    "zoho": "Zoho Mail",
    "protonmail": "Proton Mail",
    "proton": "Proton Mail",
    "icloud": "Apple iCloud Mail",
    "yandex": "Yandex Mail",
    "mail.ru": "Mail.ru",
    "mimecast": "Mimecast gateway",
    "pphosted": "Proofpoint gateway",
    "barracudanetworks": "Barracuda gateway",
}


class DNSError(Exception):
    pass


def _encode_name(domain):
    out = b""
    for label in domain.strip(".").split("."):
        if not label:
            continue
        raw = label.encode("idna") if any(ord(c) > 127 for c in label) else label.encode()
        out += bytes([len(raw)]) + raw
    return out + b"\x00"


def _read_name(data, offset):
    labels = []
    jumped = False
    end = None
    seen = 0
    while offset < len(data) and seen < 128:
        seen += 1
        length = data[offset]
        if length == 0:
            offset += 1
            break
        if length & 0xC0 == 0xC0:
            pointer = ((length & 0x3F) << 8) | data[offset + 1]
            if end is None:
                end = offset + 2
            offset = pointer
            jumped = True
            continue
        offset += 1
        labels.append(data[offset:offset + length].decode("utf-8", "replace"))
        offset += length
    return ".".join(labels), (end if jumped else offset)


def _parse_rdata(rtype, data, offset, rdlength):
    end = offset + rdlength
    if rtype == 1 and rdlength == 4:
        return ".".join(str(b) for b in data[offset:end])
    if rtype == 28 and rdlength == 16:
        parts = [format(x, "x") for x in struct.unpack("!8H", data[offset:end])]
        return ":".join(parts)
    if rtype in (2, 5):
        return _read_name(data, offset)[0]
    if rtype == 15:
        pref = struct.unpack("!H", data[offset:offset + 2])[0]
        return f"{pref} {_read_name(data, offset + 2)[0]}"
    if rtype == 16:
        strings = []
        cursor = offset
        while cursor < end:
            size = data[cursor]
            cursor += 1
            strings.append(data[cursor:cursor + size].decode("utf-8", "replace"))
            cursor += size
        return " ".join(strings)
    if rtype == 6:
        mname, pos = _read_name(data, offset)
        rname, pos = _read_name(data, pos)
        serial = struct.unpack("!I", data[pos:pos + 4])[0]
        return f"{mname} {rname} serial={serial}"
    if rtype == 33:
        prio, weight, port = struct.unpack("!HHH", data[offset:offset + 6])
        return f"{prio} {weight} {port} {_read_name(data, offset + 6)[0]}"
    if rtype == 257:
        flags = data[offset]
        taglen = data[offset + 1]
        tag = data[offset + 2:offset + 2 + taglen].decode("ascii", "replace")
        value = data[offset + 2 + taglen:end].decode("utf-8", "replace")
        return f"{flags} {tag}=\"{value}\""
    return data[offset:end].hex()


def _query_server(name, rtype, server, timeout):
    qid = random.randint(0, 65535)
    packet = struct.pack("!HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    packet += _encode_name(name) + struct.pack("!HH", rtype, 1)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(packet, (server, 53))
        data, _ = sock.recvfrom(4096)
    except socket.timeout:
        raise DNSError(f"{server} timed out")
    except OSError as exc:
        raise DNSError(str(exc))
    finally:
        sock.close()

    if len(data) < 12:
        raise DNSError("short DNS reply")
    rid, flags, qdcount, ancount = struct.unpack("!HHHH", data[:8])
    if rid != qid:
        raise DNSError("DNS id mismatch")
    if flags & 0x000F:
        code = flags & 0x000F
        if code == 3:
            return []  # NXDOMAIN: useful answer, not an error
        raise DNSError(f"DNS error code {code}")

    offset = 12
    for _ in range(qdcount):
        _, offset = _read_name(data, offset)
        offset += 4

    records = []
    for _ in range(ancount):
        _, offset = _read_name(data, offset)
        if offset + 10 > len(data):
            break
        rtype, rclass, ttl, rdlength = struct.unpack("!HHIH", data[offset:offset + 10])
        offset += 10
        try:
            value = _parse_rdata(rtype, data, offset, rdlength)
            records.append({
                "type": TYPE_NAMES.get(rtype, str(rtype)),
                "value": value,
                "ttl": ttl,
            })
        except Exception:
            pass
        offset += rdlength
    return records


def query(name, rtype):
    last = None
    for server in RESOLVERS:
        try:
            return _query_server(name, rtype, server, 3.0)
        except DNSError as exc:
            last = exc
    raise DNSError(str(last) if last else "all resolvers failed")


def mail_provider(mx_records):
    for rec in mx_records:
        host = rec.split()[-1].lower()
        for needle, label in MAIL_PROVIDERS.items():
            if needle in host:
                return label
    return "Unknown / self-hosted"


def reverse_lookup(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except Exception:
        return None


def resolve_domain(domain, types=None):
    domain = (domain or "").strip().lower()
    for prefix in ("http://", "https://"):
        if domain.startswith(prefix):
            domain = domain[len(prefix):]
    domain = domain.split("/")[0].strip(".")
    if not domain:
        return {"error": "Enter a domain name."}

    types = types or ["A", "AAAA", "MX", "NS", "TXT", "CNAME"]
    result = {"domain": domain, "records": {}, "errors": {}}

    for rtype in types:
        try:
            recs = query(domain, RECORD_TYPES[rtype])
            result["records"][rtype] = recs
        except DNSError as exc:
            result["errors"][rtype] = str(exc)
            result["records"][rtype] = []

    ips = [r["value"] for r in result["records"].get("A", [])]
    if ips:
        result["reverse"] = reverse_lookup(ips[0])
    mx = [r["value"] for r in result["records"].get("MX", [])]
    if mx:
        result["mail_provider"] = mail_provider(mx)
    return result
