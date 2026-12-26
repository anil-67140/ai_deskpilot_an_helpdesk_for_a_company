import os, tempfile
d = tempfile.mkdtemp()
os.environ.update(SECRET_KEY="t" * 40, EMPLOYEE_PASSWORD="emp", ADMIN_PASSWORD="adm", LLM_API_KEY="",
                  FALLBACK_MODEL="", REDIS_URL="", DATABASE_URL=f"sqlite:///{d}/t.db", CHECKPOINT_PATH=f"{d}/c.db")
