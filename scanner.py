# scanner.py
import os
PREFIXES = ["POSTGRES", "MYSQL", "MONGO", "REMOTE"]

def scan_connections() -> list:
    connections = []
    for prefix in PREFIXES:
        if not os.getenv(f"{prefix}_HOST"):
            continue
        connections.append({
            "prefix": prefix,
            "name":      "",
            "type":      os.getenv(f"{prefix}_TYPE"),
            "container": os.getenv(f"{prefix}_CONTAINER"),
            "host":      os.getenv(f"{prefix}_HOST"),
            "port":      int(os.getenv(f"{prefix}_PORT", "0")),
            "database":  "",   # lo rellena el usuario
            "user":      os.getenv(f"{prefix}_USER"),
            "password":  os.getenv(f"{prefix}_PASSWORD"),
        })
    return connections