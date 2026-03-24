import sys, os
from dotenv import load_dotenv

def get_base_path() -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.dirname(sys.executable)
    return os.path.abspath(".")

def load_env():
    load_dotenv(os.path.join(get_base_path(), ".env"))