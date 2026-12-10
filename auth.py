import bcrypt

def hash_pwd(plain_pwd: str) -> str:
  hashed = bcrypt.hashpw(plain_pwd.encode("utf-8"), bcrypt.gensalt())
  return hashed.decode()

def verify_pwd(plain_pwd: str, hash: str) -> bool:
  return bcrypt.checkpw(plain_pwd.encode(), hash.encode())