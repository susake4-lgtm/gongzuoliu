import os

def load_env_file(env_path: str = ".env"):
    """
    Simple function to load .env file into os.environ
    """
    if not os.path.exists(env_path):
        # Try looking in parent directories
        current = os.getcwd()
        while True:
            path = os.path.join(current, ".env")
            if os.path.exists(path):
                env_path = path
                break
            parent = os.path.dirname(current)
            if parent == current:
                break
            current = parent
            
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip()
