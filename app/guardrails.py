import re

INJECTION = re.compile(r"ignore (all |the )?(previous|above) instructions|system prompt|developer mode", re.I)
SECRET = re.compile(r"(password\s*(is|:|=)\s*)\S+|\b(sk|gsk)[-_][A-Za-z0-9]{16,}", re.I)

def blocked(text: str) -> bool:
    return bool(INJECTION.search(text))

def redact(text: str) -> str:
    return SECRET.sub(lambda m: (m.group(1) or "") + "[REDACTED]", text)
