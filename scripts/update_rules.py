import ipaddress, json, os, sys
from pathlib import Path

def convert(data):
    prefixes = data.get("prefixes")
    if not isinstance(prefixes, list) or not prefixes:
        raise ValueError("Missing or empty prefixes")
    networks = set()
    for entry in prefixes:
        keys = [k for k in ("ipv4Prefix", "ipv6Prefix") if k in entry]
        if len(keys) != 1:
            raise ValueError("Expected one prefix per entry")
        key = keys[0]
        value = entry[key]
        if not isinstance(value, str) or "/" not in value:
            raise ValueError("Expected CIDR")
        net = ipaddress.ip_network(value, strict=True)
        if net.version != (4 if key == "ipv4Prefix" else 6) or not net.is_global or net.prefixlen == 0:
            raise ValueError("Invalid public network")
        networks.add(net)
    return "".join(f"{net}\n" for net in sorted(networks, key=lambda n: (n.version, int(n.network_address), n.prefixlen)))

if __name__ == "__main__":
    content = convert(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))).encode("ascii")
    dest = Path(sys.argv[2])
    if not dest.exists() or dest.read_bytes() != content:
        temp = dest.with_name(dest.name + ".tmp")
        temp.write_bytes(content)
        os.replace(temp, dest)
