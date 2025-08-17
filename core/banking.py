import requests
import json
from typing import Tuple
from cryptography.fernet import Fernet


class BankAPI:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key
        self.cipher = Fernet.generate_key()

    def verify_card(self, card_number: str, pin: str) -> Tuple[bool, dict]:
        """احراز هویت کارت بانکی"""
        encrypted_data = self._encrypt_data({
            'card_number': card_number,
            'pin': pin,
            'terminal_id': 'ATM001'
        })

        try:
            response = requests.post(
                f"{self.base_url}/verify",
                json=encrypted_data,
                headers={'Authorization': f'Bearer {self.api_key}'},
                timeout=10
            )

            if response.status_code == 200:
                data = self._decrypt_data(response.json())
                return data['success'], data.get('account', {})

            return False, {}

        except requests.exceptions.RequestException as e:
            print(f"Bank API error: {str(e)}")
            return False, {}

    def withdraw(self, account_number: str, amount: float) -> Tuple[bool, str]:
        """درخواست برداشت وجه"""
        encrypted_data = self._encrypt_data({
            'account_number': account_number,
            'amount': amount,
            'currency': 'IRR'
        })

        try:
            response = requests.post(
                f"{self.base_url}/withdraw",
                json=encrypted_data,
                headers={'Authorization': f'Bearer {self.api_key}'},
                timeout=15
            )

            data = self._decrypt_data(response.json())
            return data['success'], data.get('message', '')

        except requests.exceptions.RequestException as e:
            print(f"Withdrawal error: {str(e)}")
            return False, "Connection to bank failed"

    def _encrypt_data(self, data: dict) -> dict:
        """رمزنگاری داده‌های حساس"""
        cipher_suite = Fernet(self.cipher)
        encrypted = cipher_suite.encrypt(json.dumps(data).encode())
        return {'encrypted_data': encrypted.decode()}

    def _decrypt_data(self, encrypted: dict) -> dict:
        """رمزگشایی داده‌های دریافتی"""
        cipher_suite = Fernet(self.cipher)
        decrypted = cipher_suite.decrypt(encrypted['encrypted_data'].encode())
        return json.loads(decrypted.decode())