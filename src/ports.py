import os
import random
import socket

# ProxyRack endpoints
STICKY_HOST = "unmetered.residential.proxyrack.net"
STICKY_PORTS = list(range(10000, 11000))  # 1000 ports
RANDOM_PORTS = list(range(9000, 9051))  # 51 ports

def repo_hash_offset(repo_name):
    """Unique offset per repo to avoid port conflicts"""
    h = 0
    for c in repo_name:
        h = (h * 31 + ord(c)) & 0xFFFFFFFF
    return h % len(STICKY_PORTS)

def free_port_scan(start_offset=0):
    """Find first free sticky port from offset"""
    for i in range(len(STICKY_PORTS)):
        port = STICKY_PORTS[(start_offset + i) % len(STICKY_PORTS)]
        if port_is_free(port):
            return port
    return STICKY_PORTS[start_offset % len(STICKY_PORTS)]

def port_is_free(port):
    """Check if port is available (not in use)"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        result = s.connect_ex(("127.0.0.1", port))
        return result != 0  # 0 = connected (in use), non-0 = free

def proxy_url(port, username, key, country=None, refresh=None):
    """Build proxy URL with optional country and refresh"""
    user = username
    if country:
        user += f";country={country}"
    if refresh:
        user += f";refreshMinutes={refresh}"
    return f"http://{user}:{key}@{STICKY_HOST}:{port}"

def unique_port(base_offset, index):
    """Deterministic port unique per job index (parallel runners never collide)"""
    return STICKY_PORTS[(base_offset + index) % len(STICKY_PORTS)]

def random_port():
    """Pick a random port from the random pool"""
    return random.choice(RANDOM_PORTS)