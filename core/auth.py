import hashlib
from datetime import datetime, timedelta
from typing import Optional, Tuple


class Authenticator:
    def __init__(self, bank_api):
        self.bank_api = bank_api
        self.failed_attempts = {}
        self.locked_accounts = {}

    def authenticate(self, card_number: str, pin: str) -> Tuple[bool, Optional[str]]:
        """احراز هویت کاربر با شماره کارت و رمز عبور"""

        # بررسی قفل بودن حساب
        if self._is_account_locked(card_number):
            return False, "Account temporarily locked. Try again later."

        # بررسی صحت PIN
        if not self._validate_pin_format(pin):
            return False, "Invalid PIN format"

        # ارتباط با سیستم بانکی
        success, account_data = self.bank_api.verify_card(card_number, pin)

        if success:
            self._reset_failed_attempts(card_number)
            return True, None
        else:
            self._record_failed_attempt(card_number)
            attempts = self.failed_attempts.get(card_number, 0)
            remaining = 3 - attempts
            return False, f"Invalid PIN. {remaining} attempts remaining."

    def _validate_pin_format(self, pin: str) -> bool:
        """بررسی فرمت رمز عبور"""
        return pin.isdigit() and len(pin) == 4

    def _record_failed_attempt(self, card_number: str):
        """ثبت تلاش ناموفق"""
        self.failed_attempts[card_number] = self.failed_attempts.get(card_number, 0) + 1

        if self.failed_attempts[card_number] >= 3:
            self._lock_account(card_number)

    def _lock_account(self, card_number: str, minutes: int = 30):
        """قفل کردن حساب موقت"""
        lock_time = datetime.now() + timedelta(minutes=minutes)
        self.locked_accounts[card_number] = lock_time
        logging.warning(f"Account {card_number} locked until {lock_time}")

    def _is_account_locked(self, card_number: str) -> bool:
        """بررسی وضعیت قفل بودن حساب"""
        lock_time = self.locked_accounts.get(card_number)
        if lock_time and datetime.now() < lock_time:
            return True
        if lock_time and datetime.now() >= lock_time:
            del self.locked_accounts[card_number]
            self.failed_attempts.pop(card_number, None)
        return False

    def _reset_failed_attempts(self, card_number: str):
        """بازنشانی شمارنده تلاش‌های ناموفق"""
        self.failed_attempts.pop(card_number, None)