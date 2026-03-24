import subprocess, os
from datetime import datetime

def get_dumps_dir() -> str:
    path = os.path.join(os.environ["APPDATA"], "DbDumper", "dumps")
    os.makedirs(path, exist_ok=True)
    return path

def _output_path(dump_name: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(get_dumps_dir(), f"{dump_name}_{ts}.sql")

def dump(conn_cfg: dict, dump_name: str) -> tuple[bool, str]:
    if not dump_name:
        return False, "Pon un nombre al dump"

    kind = conn_cfg["type"]
    if kind == "postgresql":
        return _pg(conn_cfg, dump_name)
    elif kind == "mysql":
        return _mysql(conn_cfg, dump_name)
    elif kind == "mongodb":
        return _mongo(conn_cfg, dump_name)
    else:
        return False, f"Tipo no soportado: {kind}"

def _pg(conn_cfg: dict, dump_name: str) -> tuple[bool, str]:
    output = _output_path(dump_name)
    env    = os.environ.copy()
    env["PGPASSWORD"] = conn_cfg["password"]
    if conn_cfg.get("container"):
        cmd = [
            "docker", "exec", conn_cfg["container"],
            "pg_dump",
            "-U", conn_cfg["user"],
            "-d", conn_cfg["database"],
        ]
    else:
        cmd = [
            "docker", "exec",
            "-e", f"PGPASSWORD={conn_cfg['password']}",  # ← pasa la variable al contenedor
            "dbdumper-postgres-1",
            "pg_dump",
            "-h", conn_cfg["host"],  # pero conecta al host remoto
            "-p", str(conn_cfg["port"]),
            "-U", conn_cfg["user"],
            "-d", conn_cfg["database"],
            "--no-password",
            "--no-privileges",  # ← no intenta dumpear permisos
            "--no-owner",  # ← no intenta dumpear owners
            "--schema=rnacen",  # ← solo el schema al que tiene acceso reader
        ]
    with open(output, "w") as f:
        r = subprocess.run(cmd, env=env, stdout=f, stderr=subprocess.PIPE, text=True)
    return r.returncode == 0, output if r.returncode == 0 else r.stderr

def _mysql(conn_cfg: dict, dump_name: str) -> tuple[bool, str]:
    output = _output_path(dump_name)
    cmd = [
        "docker", "exec",
        conn_cfg["container"],
        "mysqldump",
        f"-u{conn_cfg['user']}",
        f"-p{conn_cfg['password']}",
        conn_cfg["database"],
    ]
    with open(output, "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
    return r.returncode == 0, output if r.returncode == 0 else r.stderr

def _mongo(conn_cfg: dict, dump_name: str) -> tuple[bool, str]:
    output_dir = os.path.join(get_dumps_dir(), dump_name)
    cmd = [
        "docker", "exec",
        conn_cfg["container"],
        "mongodump",
        "--db",  conn_cfg["database"],
        "--out", f"/tmp/{dump_name}",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return False, r.stderr

    copy_cmd = [
        "docker", "cp",
        f"{conn_cfg['container']}:/tmp/{dump_name}",
        output_dir,
    ]
    r2 = subprocess.run(copy_cmd, capture_output=True, text=True)
    return r2.returncode == 0, output_dir if r2.returncode == 0 else r2.stderr