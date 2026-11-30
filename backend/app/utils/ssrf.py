"""SSRF (Server-Side Request Forgery) protection.

Prevents HookRelay from being used to probe internal network addresses by blocking
requests to localhost, private IP ranges, link-local, and loopback destinations.
"""

import ipaddress
import socket
from urllib.parse import urlparse


# Private, loopback, link-local, and other non-routable ranges
_BLOCKED_NETWORKS = [
    ipaddress.ip_network("127.0.0.0/8"),    # IPv4 loopback
    ipaddress.ip_network("::1/128"),          # IPv6 loopback
    ipaddress.ip_network("10.0.0.0/8"),       # Private
    ipaddress.ip_network("172.16.0.0/12"),    # Private
    ipaddress.ip_network("192.168.0.0/16"),   # Private
    ipaddress.ip_network("169.254.0.0/16"),   # Link-local
    ipaddress.ip_network("fe80::/10"),        # IPv6 link-local
    ipaddress.ip_network("0.0.0.0/8"),        # This network
    ipaddress.ip_network("100.64.0.0/10"),    # Carrier-grade NAT
    ipaddress.ip_network("fc00::/7"),         # IPv6 unique local
]

_BLOCKED_HOSTNAMES = {"localhost", "localhost.localdomain"}


def is_safe_destination_url(url: str) -> tuple[bool, str]:
    """
    Returns (True, "") if the URL is safe, or (False, reason) if it should be blocked.
    Blocks private/loopback/link-local addresses to prevent SSRF attacks.
    """
    try:
        parsed = urlparse(url)
    except Exception:
        return False, "Invalid URL format"

    if parsed.scheme not in ("http", "https"):
        return False, "Only HTTP and HTTPS destinations are allowed"

    hostname = parsed.hostname
    if not hostname:
        return False, "URL has no hostname"

    if hostname.lower() in _BLOCKED_HOSTNAMES:
        return False, f"Destination hostname '{hostname}' is not allowed"

    # Resolve the hostname to its IP address(es) and check every one
    try:
        infos = socket.getaddrinfo(hostname, None, socket.AF_UNSPEC)
    except socket.gaierror:
        return False, f"Could not resolve hostname '{hostname}'"

    for info in infos:
        raw_ip = info[4][0]
        try:
            ip = ipaddress.ip_address(raw_ip)
        except ValueError:
            continue

        for network in _BLOCKED_NETWORKS:
            if ip in network:
                return False, (
                    f"Destination resolves to a private or reserved address ({raw_ip}). "
                    "Only publicly routable destinations are permitted."
                )

    return True, ""
