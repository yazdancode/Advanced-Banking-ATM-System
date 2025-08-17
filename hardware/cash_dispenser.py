import time
from typing import Dict


class CashDispenser:
    def __init__(self):
        self.cash_available = {
            50000: 100,  # 50,000 bills
            100000: 100,  # 100,000 bills
            200000: 50,  # 200,000 bills
            500000: 20  # 500,000 bills
        }

    def dispense(self, amount: int):
        """تحویل وجه به مشتری"""
        if not self._can_dispense(amount):
            raise ValueError("Cannot dispense requested amount")

        print(f"[HARDWARE] Dispensing {amount:,} Rials...")
        time.sleep(3)  # شبیه‌سازی تأخیر سخت‌افزاری

        # محاسبه ترکیب اسکناس‌ها
        bills = self._calculate_bills(amount)

        # به‌روزرسانی موجودی
        for denomination, count in bills.items():
            self.cash_available[denomination] -= count

        print("[HARDWARE] Cash dispensed successfully")
        print(f"Bills dispensed: {bills}")

    def _can_dispense(self, amount: int) -> bool:
        """بررسی امکان پرداخت مبلغ درخواستی"""
        try:
            self._calculate_bills(amount)
            return True
        except ValueError:
            return False

    def _calculate_bills(self, amount: int) -> Dict[int, int]:
        """محاسبه ترکیب بهینه اسکناس‌ها"""
        remaining = amount
        bills = {}

        # ترتیب اسکناس‌ها از بزرگ به کوچک
        denominations = sorted(self.cash_available.keys(), reverse=True)

        for denom in denominations:
            if remaining <= 0:
                break

            max_possible = min(self.cash_available[denom], remaining // denom)
            if max_possible > 0:
                bills[denom] = max_possible
                remaining -= denom * max_possible

        if remaining != 0:
            raise ValueError("Cannot dispense exact amount with available bills")

        return bills

    def get_status(self) -> dict:
        """بررسی وضعیت دستگاه و موجودی اسکناس‌ها"""
        total = sum(denom * count for denom, count in self.cash_available.items())
        return {
            'status': 'active',
            'total_cash': total,
            'bills_available': self.cash_available,
            'model': 'CD-X500'
        }