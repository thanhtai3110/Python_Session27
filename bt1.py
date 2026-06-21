from abc import ABC, abstractmethod


# ================== BASE ACCOUNT ==================
class BaseAccount(ABC):
    # Class Attribute
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, balance=0):
        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = balance

    # Property đọc số dư
    @property
    def balance(self):
        return self.__balance

    # Hàm nội bộ để thay đổi số dư
    def _set_balance(self, amount):
        self.__balance = amount

    # Property tên chủ tài khoản
    @property
    def owner_name(self):
        return self.__owner_name

    # Setter chuẩn hóa tên
    @owner_name.setter
    def owner_name(self, name):
        self.__owner_name = " ".join(name.upper().split())

    # Static Method kiểm tra số tài khoản
    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    # Class Method đổi tên ngân hàng
    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    # Operator overloading +
    def __add__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance + other.balance
        return NotImplemented

    # Operator overloading <
    def __lt__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance < other.balance
        return NotImplemented

    # Abstract Methods
    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass


# ================== SAVINGS ACCOUNT ==================
class SavingsAccount(BaseAccount):

    def __init__(self, account_number, owner_name,
                 interest_rate, balance=0):
        super().__init__(account_number, owner_name, balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền phải > 0")

        self._set_balance(self.balance + amount)

    def withdraw(self, amount):

        fee = amount * 0.02
        total = amount + fee

        if total > self.balance:
            raise ValueError("Không đủ số dư")

        self._set_balance(self.balance - total)

        return fee

    def apply_interest(self):

        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)

        return interest


# ================== CREDIT ACCOUNT ==================
class CreditAccount(BaseAccount):

    def __init__(self,
                 account_number,
                 owner_name,
                 credit_limit,
                 balance=0):

        super().__init__(account_number,
                         owner_name,
                         balance)

        self.credit_limit = credit_limit

    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Số tiền phải > 0")

        self._set_balance(self.balance + amount)

    def withdraw(self, amount):

        if self.balance - amount < -self.credit_limit:
            raise ValueError(
                "Vượt quá hạn mức thấu chi cho phép"
            )

        self._set_balance(self.balance - amount)


# ================== PREMIUM MIXIN ==================
class DigitalPremiumMixin:

    def cashback_reward(self, amount):

        if amount > 5_000_000:

            cashback = amount * 0.01

            self._set_balance(
                self.balance + cashback
            )

            print(
                f"[Ưu đãi Premium] Hoàn tiền "
                f"{cashback:,.0f} VND"
            )


# ================== HYBRID ACCOUNT ==================
class HybridAccount(SavingsAccount,
                    DigitalPremiumMixin):

    pass


# ================== PAYMENT GATEWAY ==================
class VNPayGateway:

    def execute_pay(self, account, amount):

        print(
            f"[VNPay] Đang kết nối tài khoản "
            f"{account.account_number}..."
        )

        account.withdraw(amount)

        print("Thanh toán thành công!")


class ViettelMoneyGateway:

    def execute_pay(self, account, amount):

        print(
            f"[Viettel Money] Đang kết nối tài khoản "
            f"{account.account_number}..."
        )

        account.withdraw(amount)

        print("Thanh toán thành công!")


# ================== DUCK TYPING ==================
def process_payment(payment_gateway,
                    account,
                    amount):

    try:

        payment_gateway.execute_pay(
            account,
            amount
        )

    except AttributeError:

        print(
            "Cổng thanh toán không hợp lệ "
            "hoặc chưa được tích hợp"
        )


# ================== SHOW ACCOUNT ==================
def show_account(account):

    print("\n----- THÔNG TIN TÀI KHOẢN -----")

    print("Loại tài khoản:",
          type(account).__name__)

    print("Ngân hàng:",
          account.bank_name)

    print("Số tài khoản:",
          account.account_number)

    print("Chủ tài khoản:",
          account.owner_name)

    print("Số dư:",
          f"{account.balance:,.0f} VND")

    if isinstance(account,
                  (SavingsAccount,
                   HybridAccount)):

        print(
            "Lãi suất:",
            f"{account.interest_rate*100}%"
        )

    if isinstance(account,
                  CreditAccount):

        print(
            "Hạn mức:",
            f"{account.credit_limit:,.0f}"
        )

    print("\nMRO:")

    for cls in type(account).mro():
        print(cls.__name__)


# ================== MAIN ==================
accounts = []
current_account = None

while True:

    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới")
    print("2. Xem thông tin & Kiểm tra MRO")
    print("3. Giao dịch Nạp / Rút tiền")
    print("4. Áp dụng lãi suất định kỳ")
    print("5. Gộp tài khoản & So sánh")
    print("6. Thanh toán hóa đơn")
    print("7. Thoát")

    choice = input("Chọn chức năng: ")

    # ====================================
    # 1. OPEN ACCOUNT
    # ====================================
    if choice == "1":

        print("\n1. Savings Account")
        print("2. Credit Account")
        print("3. Hybrid Account")

        account_type = input("Chọn loại tài khoản: ")

        account_number = input(
            "Nhập số tài khoản 10 chữ số: "
        )

        if not BaseAccount.validate_account_number(
                account_number):
            print("Số tài khoản không hợp lệ!")
            continue

        owner_name = input(
            "Nhập tên chủ tài khoản: "
        )

        try:

            if account_type == "1":

                interest_rate = float(
                    input("Nhập lãi suất: ")
                )

                account = SavingsAccount(
                    account_number,
                    owner_name,
                    interest_rate
                )

            elif account_type == "2":

                credit_limit = float(
                    input("Nhập hạn mức tín dụng: ")
                )

                account = CreditAccount(
                    account_number,
                    owner_name,
                    credit_limit
                )

            elif account_type == "3":

                interest_rate = float(
                    input("Nhập lãi suất: ")
                )

                account = HybridAccount(
                    account_number,
                    owner_name,
                    interest_rate
                )

            else:
                print("Lựa chọn không hợp lệ")
                continue

            accounts.append(account)
            current_account = account

            print("Mở tài khoản thành công!")

        except Exception as e:
            print(e)

    # ====================================
    # 2. SHOW INFO
    # ====================================
    elif choice == "2":

        if current_account is None:
            print("Chưa có tài khoản")
        else:
            show_account(current_account)

    # ====================================
    # 3. DEPOSIT / WITHDRAW
    # ====================================
    elif choice == "3":

        if current_account is None:
            print("Chưa có tài khoản")
            continue

        print("1. Nạp tiền")
        print("2. Rút tiền")

        option = input("Chọn: ")

        amount = float(
            input("Nhập số tiền: ")
        )

        try:

            if option == "1":

                current_account.deposit(amount)

                print("Nạp tiền thành công!")

                # Hybrid hoàn tiền
                if isinstance(current_account,
                              HybridAccount):

                    current_account.cashback_reward(
                        amount
                    )

            elif option == "2":

                if isinstance(current_account,
                              SavingsAccount):

                    fee = current_account.withdraw(
                        amount
                    )

                    print(
                        f"Phí rút trước hạn: "
                        f"{fee:,.0f} VND"
                    )

                else:
                    current_account.withdraw(
                        amount
                    )

                print("Rút tiền thành công")

            print(
                "Số dư:",
                f"{current_account.balance:,.0f} VND"
            )

        except Exception as e:
            print(e)

    # ====================================
    # 4. APPLY INTEREST
    # ====================================
    elif choice == "4":

        if current_account is None:
            print("Chưa có tài khoản")

        elif isinstance(current_account,
                        (SavingsAccount,
                         HybridAccount)):

            interest = current_account.apply_interest()

            print(
                f"Lãi nhận được: "
                f"{interest:,.0f} VND"
            )

            print(
                f"Số dư mới: "
                f"{current_account.balance:,.0f} VND"
            )

        else:
            print(
                "Tài khoản này không hỗ trợ tính lãi"
            )

    # ====================================
    # 5. OVERLOADING
    # ====================================
    elif choice == "5":

        if len(accounts) < 2:
            print(
                "Cần ít nhất 2 tài khoản"
            )
            continue

        if current_account is None:
            print("Chưa có tài khoản")
            continue

        print("\nDanh sách tài khoản:")

        for i, acc in enumerate(accounts):

            if acc != current_account:

                print(
                    i,
                    acc.owner_name,
                    f"{acc.balance:,.0f}"
                )

        index = int(
            input("Chọn tài khoản đối ứng: ")
        )

        other = accounts[index]

        try:

            if current_account < other:
                print(
                    "Tài khoản hiện tại nhỏ hơn"
                )
            else:
                print(
                    "Tài khoản hiện tại lớn hơn hoặc bằng"
                )

            total_money = current_account + other

            print(
                "Tổng tiền:",
                f"{total_money:,.0f} VND"
            )

        except TypeError:
            print(
                "Không thể so sánh"
            )

    # ====================================
    # 6. PAYMENT
    # ====================================
    elif choice == "6":

        if current_account is None:
            print("Chưa có tài khoản")
            continue

        print("1. VNPay")
        print("2. Viettel Money")

        gateway_choice = input(
            "Chọn cổng thanh toán: "
        )

        amount = float(
            input("Nhập số tiền hóa đơn: ")
        )

        if gateway_choice == "1":

            gateway = VNPayGateway()

        elif gateway_choice == "2":

            gateway = ViettelMoneyGateway()

        else:

            gateway = object()

        process_payment(
            gateway,
            current_account,
            amount
        )

        print(
            "Số dư:",
            f"{current_account.balance:,.0f} VND"
        )

    # ====================================
    # 7. EXIT
    # ====================================
    elif choice == "7":

        print(
            "Cảm ơn đã sử dụng hệ thống!"
        )

        break

    else:
        print("Lựa chọn không hợp lệ")