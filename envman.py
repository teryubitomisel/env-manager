import os, json, base64, hashlib
from pathlib import Path

class EnvManager:
    def __init__(self, config_dir="~/.envman"):
        self.config_dir = Path(config_dir).expanduser()
        self.config_dir.mkdir(exist_ok=True)
        self.profiles = {}
        self.active_profile = "default"
        self.load()
    
    def load(self):
        config_file = self.config_dir / "profiles.json"
        if config_file.exists():
            with open(config_file) as f:
                self.profiles = json.load(f)
    
    def save(self):
        with open(self.config_dir / "profiles.json", "w") as f:
            json.dump(self.profiles, f, indent=2)
    
    def create_profile(self, name):
        if name not in self.profiles:
            self.profiles[name] = {"vars": {}, "created": str(os.popen("date").read().strip())}
            self.save()
    
    def set_var(self, key, value, profile=None, encrypt=False):
        p = profile or self.active_profile
        if p not in self.profiles: self.create_profile(p)
        stored = self._encrypt(value) if encrypt else value
        self.profiles[p]["vars"][key] = {"value": stored, "encrypted": encrypt}
        self.save()
    
    def get_var(self, key, profile=None):
        p = profile or self.active_profile
        entry = self.profiles.get(p, {}).get("vars", {}).get(key)
        if not entry: return None
        return self._decrypt(entry["value"]) if entry.get("encrypted") else entry["value"]
    
    def list_vars(self, profile=None):
        p = profile or self.active_profile
        vars_dict = self.profiles.get(p, {}).get("vars", {})
        return {k: "***" if v.get("encrypted") else v["value"] for k, v in vars_dict.items()}
    
    def export_env(self, profile=None):
        lines = []
        for key, entry in self.profiles.get(profile or self.active_profile, {}).get("vars", {}).items():
            val = self._decrypt(entry["value"]) if entry.get("encrypted") else entry["value"]
            lines.append(f"{key}={val}")
        return "
".join(lines)
    
    def _encrypt(self, value):
        return base64.b64encode(value.encode()).decode()
    
    def _decrypt(self, value):
        return base64.b64decode(value.encode()).decode()

if __name__ == "__main__":
    em = EnvManager()
    em.create_profile("dev")
    em.set_var("DB_HOST", "localhost", "dev")
    em.set_var("DB_PASS", "secret123", "dev", encrypt=True)
    print("Vars:", em.list_vars("dev"))
    print("Export:
" + em.export_env("dev"))
