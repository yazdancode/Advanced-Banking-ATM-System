import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
from typing import Callable


class ATMGUI:
    def __init__(self, atm_controller):
        self.atm = atm_controller
        self.root = tk.Tk()
        self.root.title("بانک ملی ایران - خودپرداز")
        self.root.geometry("800x600")
        self.root.resizable(False, False)

        # تنظیم تم تاریک
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._setup_styles()

        self.current_frame = None
        self.card_number = None
        self.account_data = None

        self.show_welcome_screen()

    def _setup_styles(self):
        """تنظیم استایل‌های رابط کاربری"""
        self.style.configure('TButton', font=('B Nazanin', 14), padding=10)
        self.style.configure('TLabel', font=('B Nazanin', 16), background='#333', foreground='white')
        self.style.configure('Title.TLabel', font=('B Nazanin', 24, 'bold'))
        self.style.configure('Amount.TButton', font=('B Nazanin', 18), width=8)

    def run(self):
        """اجرای حلقه اصلی رابط کاربری"""
        self.root.mainloop()

    def show_welcome_screen(self):
        """نمایش صفحه خوش‌آمدگویی"""
        self._clear_frame()

        frame = ttk.Frame(self.root)
        frame.pack(expand=True, fill=tk.BOTH)

        # لوگو بانک
        try:
            img = Image.open("assets/bank_logo.png")
            img = img.resize((300, 150), Image.ANTIALIAS)
            logo = ImageTk.PhotoImage(img)
            logo_label = ttk.Label(frame, image=logo)
            logo_label.image = logo
            logo_label.pack(pady=20)
        except:
            title = ttk.Label(frame, text="بانک ملی ایران", style='Title.TLabel')
            title.pack(pady=40)

        # پیام خوش‌آمد
        welcome = ttk.Label(frame, text="به سیستم خودپرداز خوش آمدید", style='TLabel')
        welcome.pack(pady=20)

        # دکمه شروع
        start_btn = ttk.Button(frame, text="شروع", command=self.show_card_insert)
        start_btn.pack(pady=30, ipadx=40)

        self.current_frame = frame

    def show_card_insert(self):
        """نمایش صفحه درخواست کارت"""
        self._clear_frame()

        frame = ttk.Frame(self.root)
        frame.pack(expand=True, fill=tk.BOTH)

        # شبیه‌سازی خواندن کارت
        ttk.Label(frame, text="لطفا کارت خود را وارد کنید", style='Title.TLabel').pack(pady=50)

        # ورود دستی شماره کارت (برای تست)
        card_entry = ttk.Entry(frame, font=('B Nazanin', 16), justify='center')
        card_entry.pack(pady=20, ipadx=50)

        def proceed():
            self.card_number = card_entry.get()
            if len(self.card_number) == 16 and self.card_number.isdigit():
                self.show_pin_entry()
            else:
                messagebox.showerror("خطا", "شماره کارت نامعتبر است")

        ttk.Button(frame, text="ادامه", command=proceed).pack(pady=20)
        ttk.Button(frame, text="انصراف", command=self.show_welcome_screen).pack()

        self.current_frame = frame

    def show_pin_entry(self):
        """نمایش صفحه ورود رمز عبور"""
        self._clear_frame()

        frame = ttk.Frame(self.root)
        frame.pack(expand=True, fill=tk.BOTH)

        ttk.Label(frame, text="لطفا رمز عبور خود را وارد کنید", style='Title.TLabel').pack(pady=30)

        # صفحه کلید مجازی
        pin_var = tk.StringVar()
        pin_entry = ttk.Entry(frame, textvariable=pin_var, font=('B Nazanin', 18),
                              show="•", justify='center', width=6)
        pin_entry.pack(pady=20)

        # صفحه کلید اعداد
        num_frame = ttk.Frame(frame)
        num_frame.pack(pady=20)

        for i in range(1, 10):
            btn = ttk.Button(num_frame, text=str(i), width=3,
                             command=lambda x=i: pin_var.set(pin_var.get() + str(x)))
            btn.grid(row=(i - 1) // 3, column=(i - 1) % 3, padx=5, pady=5)

        # ردیف آخر صفحه کلید
        ttk.Button(num_frame, text="0", width=3,
                   command=lambda: pin_var.set(pin_var.get() + "0")) \
            .grid(row=3, column=1, padx=5, pady=5)

        ttk.Button(num_frame, text="پاک کردن",
                   command=lambda: pin_var.set("")) \
            .grid(row=3, column=0, padx=5, pady=5)

        ttk.Button(num_frame, text="تأیید",
                   command=lambda: self._verify_pin(pin_var.get())) \
            .grid(row=3, column=2, padx=5, pady=5)

        self.current_frame = frame

    def _verify_pin(self, pin: str):
        """احراز هویت رمز عبور"""
        success, message = self.atm.auth.authenticate(self.card_number, pin)

        if success:
            self.account_data = self.atm.bank_api.get_account_info(self.card_number)
            self.show_main_menu()
        else:
            messagebox.showerror("خطا", message)
            if "locked" in message:
                self.show_welcome_screen()

    def show_main_menu(self):
        """نمایش منوی اصلی"""
        self._clear_frame()

        frame = ttk.Frame(self.root)
        frame.pack(expand=True, fill=tk.BOTH)

        ttk.Label(frame,
                  text=f"حساب: {self.account_data['account_number']}\nموجودی: {self.account_data['balance']:,} ریال",
                  style='TLabel').pack(pady=20)

        options = [
            ("برداشت نقدی", self.show_withdrawal),
            ("واریز وجه", self.show_deposit),
            ("انتقال وجه", self.show_transfer),
            ("تغییر رمز", self.show_change_pin),
            ("خروج", self._logout)
        ]

        for text, command in options:
            ttk.Button(frame, text=text, command=command).pack(fill=tk.X, padx=100, pady=5)

        self.current_frame = frame

    def show_withdrawal(self):
        """نمایش صفحه برداشت وجه"""
        self._clear_frame()

        frame = ttk.Frame(self.root)
        frame.pack(expand=True, fill=tk.BOTH)

        ttk.Label(frame, text="مبلغ مورد نظر را انتخاب کنید", style='Title.TLabel').pack(pady=20)

        amounts = [
            ("50,000", 50000),
            ("100,000", 100000),
            ("200,000", 200000),
            ("500,000", 500000),
            ("1,000,000", 1000000),
            ("مبلغ دیگر", "other")
        ]

        amount_frame = ttk.Frame(frame)
        amount_frame.pack(pady=20)

        for i, (text, value) in enumerate(amounts):
            btn = ttk.Button(amount_frame, text=text, style='Amount.TButton',
                             command=lambda v=value: self._process_withdrawal(v))
            btn.grid(row=i // 2, column=i % 2, padx=10, pady=10)

        ttk.Button(frame, text="بازگشت", command=self.show_main_menu).pack(pady=20)

        self.current_frame = frame

    def _process_withdrawal(self, amount):
        """پردازش درخواست برداشت وجه"""
        if amount == "other":
            self._enter_custom_amount()
            return

        if amount > self.account_data['balance']:
            messagebox.showerror("خطا", "موجودی کافی نیست")
            return

        success, message = self.atm.bank_api.withdraw(
            self.account_data['account_number'],
            amount
        )

        if success:
            self.atm.cash_dispenser.dispense(amount)
            messagebox.showinfo("موفق", f"مبلغ {amount:,} ریال برداشت شد")
            self.account_data['balance'] -= amount
            self.show_main_menu()
        else:
            messagebox.showerror("خطا", message)

    def _enter_custom_amount(self):
        """درخواست مبلغ دلخواه"""
        amount = tk.simpledialog.askinteger(
            "مبلغ دلخواه",
            "لطفا مبلغ مورد نظر را وارد کنید:",
            parent=self.root,
            minvalue=10000,
            maxvalue=5000000
        )

        if amount:
            self._process_withdrawal(amount)

    def _logout(self):
        """خروج از حساب کاربری"""
        self.card_number = None
        self.account_data = None
        self.show_welcome_screen()

    def _clear_frame(self):
        """پاک کردن فریم فعلی"""
        if self.current_frame:
            self.current_frame.destroy()

    def show_error(self, message: str):
        """نمایش خطای سیستم"""
        messagebox.showerror("خطای سیستم", message)