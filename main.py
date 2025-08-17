import logging
from core.banking import BankAPI
from core.auth import Authenticator
from hardware.card_reader import CardReader
from hardware.cash_dispenser import CashDispenser
from ui.gui import ATMGUI
from utils.logger import setup_logging
from utils.config import load_config


class ATM:
    def __init__(self):
        setup_logging()
        self.config = load_config()
        self.bank_api = BankAPI(
            self.config['bank_api_url'],
            self.config['bank_api_key']
        )
        self.auth = Authenticator(self.bank_api)
        self.card_reader = CardReader()
        self.cash_dispenser = CashDispenser()
        self.gui = ATMGUI(self)

    def start(self):
        """راه‌اندازی سیستم خودپرداز"""
        logging.info("Starting ATM system")
        try:
            self.gui.run()
        except Exception as e:
            logging.critical(f"System failure: {str(e)}")
            self.gui.show_error("System error occurred. Please contact support.")


if __name__ == "__main__":
    atm = ATM()
    atm.start()