# test_dump.py
from config import load_env
load_env()

from scanner import scan_connections
from dump import dump

connections = scan_connections()

print("\nBBDDs disponibles:")
for i, conn in enumerate(connections):
    print(f"{i+1}. {conn['type']} ({conn['prefix']})")

try:
    choice = int(input("\nElige una BD: ")) - 1
    if choice < 0 or choice >= len(connections):
        print("Número fuera de rango")
        exit()
except ValueError:
    print("Número inválido")
    exit()

conn = connections[choice]
conn["database"] = input("Nombre de la BD: ").strip()
dump_name        = input("Nombre del dump: ").strip()

if not conn["database"]:
    print("El nombre de la BD no puede estar vacío")
    exit()
if not dump_name:
    print("El nombre del dump no puede estar vacío")
    exit()

print(f"\nDumpeando {conn['type']} / {conn['database']} como '{dump_name}'...")
ok, result = dump(conn, dump_name)
print(f"{'✓ Guardado en:' if ok else '✗ Error:'} {result}")