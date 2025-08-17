import json
import os
from typing import Dict, Any

DEFAULT_CONFIG = {
    "bank_api_url": "https://api.bank-melli.com/v1",
    "bank_api_key": "default-key",
    "max_withdrawal": 5000000,
    "language": "fa",
    "timeout": 30
}


class ConfigManager:
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """بارگذاری تنظیمات از فایل"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return {**DEFAULT_CONFIG, **json.load(f)}
            except (json.JSONDecodeError, IOError):
                return DEFAULT_CONFIG
        return DEFAULT_CONFIG

    def get(self, key: str, default=None) -> Any:
        """دریافت مقدار یک تنظیم"""
        return self.config.get(key, default)

    def set(self, key: str, value: Any):
        """تغییر یک تنظیم"""
        self.config[key] = value
        self._save_config()

    def _save_config(self):
        """ذخیره تنظیمات در فایل"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving config: {str(e)}")


def load_config() -> Dict[str, Any]:
    """تابع کمکی برای بارگذاری تنظیمات"""
    return ConfigManager().config