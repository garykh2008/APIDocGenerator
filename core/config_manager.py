import configparser
import json
import os

# 統一的資料目錄：容器化部署時掛載此目錄即可持久化設定與資料庫。
# 預設為當前工作目錄下的 ./data，可用環境變數 APIDOC_DATA_DIR 覆寫。
DATA_DIR = os.environ.get("APIDOC_DATA_DIR", os.path.join(os.getcwd(), "data"))
os.makedirs(DATA_DIR, exist_ok=True)

class BaseConfigManager:
    """
    A generic configuration manager for any Python project.
    Handles INI and JSON storage with basic get/set operations.
    """
    def __init__(self, config_file="config.ini"):
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self._load()

    def _load(self):
        if os.path.exists(self.config_file):
            self.config.read(self.config_file, encoding='utf-8')

    def _save(self):
        with open(self.config_file, "w", encoding='utf-8') as f:
            self.config.write(f)

    def get(self, section, key, fallback=""):
        if section not in self.config: return fallback
        return self.config[section].get(key, fallback)

    def set(self, section, key, value):
        if section not in self.config: self.config[section] = {}
        self.config[section][key] = str(value)
        self._save()

# --- Example of specialized manager for this app ---
class AppConfigManager(BaseConfigManager):
    def __init__(self):
        super().__init__(os.path.join(DATA_DIR, "settings.ini"))
        if "Appearance" not in self.config: self.config["Appearance"] = {}

    def get_theme(self): return self.get("Appearance", "theme", "nord")
    def set_theme(self, name): self.set("Appearance", "theme", name)

config_manager = AppConfigManager()
