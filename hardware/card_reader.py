import time
from typing import Optional


class CardReader:
    def __init__(self):
        self.is_card_inserted = False
        self.card_data = None

    def read_card(self) -> Optional[str]:
        """شبیه‌سازی خواندن کارت"""
        print("[HARDWARE] Waiting for card insertion...")
        time.sleep(2)  # شبیه‌سازی تأخیر سخت‌افزاری

        # در محیط واقعی این بخش با سخت‌افزار واقعی ارتباط برقرار می‌کند
        self.is_card_inserted = True
        self.card_data = "6037991234567890"  # شماره کارت تست
        print(f"[HARDWARE] Card read: {self.card_data}")
        return self.card_data

    def eject_card(self):
        """شبیه‌سازی خارج کردن کارت"""
        if self.is_card_inserted:
            print("[HARDWARE] Ejecting card...")
            time.sleep(1)
            self.is_card_inserted = False
            self.card_data = None
            print("[HARDWARE] Card ejected")

    def get_status(self) -> dict:
        """بررسی وضعیت دستگاه"""
        return {
            'status': 'active' if self.is_card_inserted else 'inactive',
            'last_error': None,
            'model': 'CR-X200'
        }