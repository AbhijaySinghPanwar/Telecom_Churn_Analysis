import sys
from pathlib import Path

# Ensure project root is on the path so config/ can be resolved
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Force UTF-8 on Windows so emoji output doesn't raise UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from sqlalchemy import create_engine
from config.settings import (
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_USER,
    MYSQL_PASSWORD,
    MYSQL_DATABASE,
)

engine = create_engine(
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
)

try:
    with engine.connect():
        print("✅ Successfully connected to MySQL database.")
except Exception as e:
    print("❌ Connection failed.")
    print(e)