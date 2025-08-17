import logging
import logging.handlers
from datetime import datetime
import os


def setup_logging():
    """پیکربندی سیستم ثبت رویدادها"""
    if not os.path.exists('logs'):
        os.makedirs('logs')

    log_filename = f"logs/atm_{datetime.now().strftime('%Y%m%d')}.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.handlers.RotatingFileHandler(
                log_filename, maxBytes=5 * 1024 * 1024, backupCount=3
            ),
            logging.StreamHandler()
        ]
    )

    # تنظیم سطح لاگ برای کتابخانه‌های خارجی
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('PIL').setLevel(logging.WARNING)


class TransactionLogger:
    def __init__(self):
        self.logger = logging.getLogger('transaction')
        handler = logging.FileHandler('logs/transactions.log')
        handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

    def log_transaction(self, transaction_type: str, account: str, amount: float, success: bool):
        """ثبت تراکنش در سیستم"""
        status = "SUCCESS" if success else "FAILED"
        message = f"{transaction_type} - {account} - {amount:,} - {status}"
        self.logger.info(message)