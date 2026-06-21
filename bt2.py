from abc import ABC, abstractmethod


# ================= BASE PRODUCT =================
class BaseProduct(ABC):
    # Class attributes
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        self.product_code = product_code
        self.product_name = product_name
        self.__stock_quantity = 0

    # Property đọc số lượng tồn kho
    @property
    def stock_quantity(self):
        return self.__stock_quantity

    # Hàm nội bộ thay đổi tồn kho
    def _set_stock_quantity(self, quantity):
        self.__stock_quantity = quantity

    # Property tên sản phẩm
    @property
    def product_name(self):
        return self.__product_name

    # Setter chuẩn hóa tên
    @product_name.setter
    def product_name(self, name):
        self.__product_name = " ".join(name.upper().split())

    # Static Method
    @staticmethod
    def validate_product_code(product_code):
        return (
            len(product_code) == 10
            and product_code[0].isalpha()
        )

    # Class Method
    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name

    # Operator overloading +
    def __add__(self, other):
        if isinstance(other, BaseProduct):
            return self.stock_quantity + other.stock_quantity
        return NotImplemented

    # Operator overloading <
    def __lt__(self, other):
        if isinstance(other, BaseProduct):
            return self.stock_quantity < other.stock_quantity
        return NotImplemented

    # Abstract methods
    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass


# ================= COLD STORAGE =================
class ColdStorageProduct(BaseProduct):

    def __init__(self,
                 product_code,
                 product_name,
                 required_temperature):

        super().__init__(product_code,
                         product_name)

        self.required_temperature = required_temperature

    def import_stock(self, quantity):

        if quantity <= 0:
            raise ValueError("Quantity must > 0")

        self._set_stock_quantity(
            self.stock_quantity + quantity
        )

    def export_stock(self, quantity):

        loss = quantity * 0.05
        total = quantity + loss

        if total > self.stock_quantity:
            raise ValueError(
                "Not enough stock"
            )

        self._set_stock_quantity(
            self.stock_quantity - total
        )

        return loss

    def apply_cooling_cost(self):

        cost = self.stock_quantity * 3000

        return cost


# ================= HAZARDOUS PRODUCT =================
class HazardousProduct(BaseProduct):

    def __init__(self,
                 product_code,
                 product_name,
                 max_safety_limit):

        super().__init__(
            product_code,
            product_name
        )

        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):

        if self.stock_quantity + quantity > self.max_safety_limit:

            raise ValueError(
                "Exceed safety limit"
            )

        self._set_stock_quantity(
            self.stock_quantity + quantity
        )

    def export_stock(self, quantity):

        if quantity > self.stock_quantity:
            raise ValueError(
                "Not enough stock"
            )

        self._set_stock_quantity(
            self.stock_quantity - quantity
        )


# ================= HYBRID PRODUCT =================
class HybridPremiumProduct(
        ColdStorageProduct,
        HazardousProduct):

    def __init__(self,
                 product_code,
                 product_name,
                 required_temperature,
                 max_safety_limit):

        ColdStorageProduct.__init__(
            self,
            product_code,
            product_name,
            required_temperature
        )

        self.max_safety_limit = max_safety_limit

    # Override import để kiểm tra giới hạn
    def import_stock(self, quantity):

        if self.stock_quantity + quantity > self.max_safety_limit:

            raise ValueError(
                "Exceed safety limit"
            )

        self._set_stock_quantity(
            self.stock_quantity + quantity
        )


# ================= CARRIER =================
class FedExCarrier:

    def ship_package(self,
                     product,
                     quantity):

        print(
            f"[FedEx] Receiving "
            f"{product.product_code}"
        )

        product.export_stock(quantity)

        print("Shipping successful")


class DHLCarrier:

    def ship_package(self,
                     product,
                     quantity):

        print(
            f"[DHL] Receiving "
            f"{product.product_code}"
        )

        product.export_stock(quantity)

        print("Shipping successful")


# ================= DUCK TYPING =================
def dispatch_to_carrier(
        carrier_agent,
        product,
        quantity):

    try:

        carrier_agent.ship_package(
            product,
            quantity
        )

    except AttributeError:

        print(
            "Đơn vị vận chuyển không hợp lệ "
            "hoặc chưa ký kết hợp đồng kỹ thuật"
        )


# ================= SHOW PRODUCT =================
def show_product(product):

    print("\n----- PRODUCT INFO -----")

    print(
        "Type:",
        type(product).__name__
    )

    print(
        "Warehouse:",
        product.warehouse_name
    )

    print(
        "Code:",
        product.product_code
    )

    print(
        "Name:",
        product.product_name
    )

    print(
        "Stock:",
        product.stock_quantity
    )

    if isinstance(
            product,
            (ColdStorageProduct,
             HybridPremiumProduct)):

        print(
            "Temperature:",
            product.required_temperature
        )

    if isinstance(
            product,
            (HazardousProduct,
             HybridPremiumProduct)):

        print(
            "Safety limit:",
            product.max_safety_limit
        )

    print("\nMRO:")

    for cls in type(product).mro():
        print(cls.__name__)

# ================= MAIN =================
products = []
current_product = None

while True:

    print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
    print("1. Register product")
    print("2. Show info & MRO")
    print("3. Import / Export")
    print("4. Cooling cost")
    print("5. Merge & Compare")
    print("6. Dispatch to carrier")
    print("7. Exit")

    choice = input("Choose: ")

    # ================= 1 =================
    if choice == "1":

        print("\n1. Cold Storage Product")
        print("2. Hazardous Product")
        print("3. Hybrid Premium Product")

        product_type = input(
            "Choose type: "
        )

        product_code = input(
            "Enter product code: "
        )

        if not BaseProduct.validate_product_code(
                product_code):
            print("Invalid product code")
            continue

        product_name = input(
            "Enter product name: "
        )

        try:

            if product_type == "1":

                temp = float(
                    input("Temperature: ")
                )

                product = ColdStorageProduct(
                    product_code,
                    product_name,
                    temp
                )

            elif product_type == "2":

                limit = int(
                    input(
                        "Safety limit: "
                    )
                )

                product = HazardousProduct(
                    product_code,
                    product_name,
                    limit
                )

            elif product_type == "3":

                temp = float(
                    input(
                        "Temperature: "
                    )
                )

                limit = int(
                    input(
                        "Safety limit: "
                    )
                )

                product = HybridPremiumProduct(
                    product_code,
                    product_name,
                    temp,
                    limit
                )

            else:
                print("Invalid")
                continue

            products.append(product)
            current_product = product

            print(
                "Register successful!"
            )

        except Exception as e:
            print(e)

    # ================= 2 =================
    elif choice == "2":

        if current_product is None:
            print(
                "No product available"
            )

        else:
            show_product(
                current_product
            )

    # ================= 3 =================
    elif choice == "3":

        if current_product is None:
            print(
                "No product available"
            )
            continue

        print("1. Import")
        print("2. Export")

        option = input(
            "Choose: "
        )

        quantity = float(
            input(
                "Quantity: "
            )
        )

        try:

            if option == "1":

                current_product.import_stock(
                    quantity
                )

                print(
                    "Import successful"
                )

            elif option == "2":

                if isinstance(
                        current_product,
                        ColdStorageProduct):

                    loss = current_product.export_stock(
                        quantity
                    )

                    print(
                        f"Loss: {loss}"
                    )

                else:

                    current_product.export_stock(
                        quantity
                    )

                print(
                    "Export successful"
                )

            print(
                "Current stock:",
                current_product.stock_quantity
            )

        except Exception as e:
            print(e)

    # ================= 4 =================
    elif choice == "4":

        if current_product is None:
            print(
                "No product available"
            )

        elif isinstance(
                current_product,
                (ColdStorageProduct,
                 HybridPremiumProduct)):

            cost = current_product.apply_cooling_cost()

            print(
                f"Cooling cost: "
                f"{cost:,.0f} VND"
            )

        else:

            print(
                "Feature not supported"
            )

    # ================= 5 =================
    elif choice == "5":

        if len(products) < 2:

            print(
                "Need at least 2 products"
            )

            continue

        print("\nProduct list:")

        for i, p in enumerate(products):

            if p != current_product:

                print(
                    i,
                    p.product_name,
                    p.stock_quantity
                )

        index = int(
            input(
                "Choose product: "
            )
        )

        other = products[index]

        try:

            if current_product < other:

                print(
                    "Current stock is smaller"
                )

            else:

                print(
                    "Current stock is greater or equal"
                )

            total = current_product + other

            print(
                "Total stock:",
                total
            )

        except TypeError:

            print(
                "Comparison failed"
            )

    # ================= 6 =================
    elif choice == "6":

        if current_product is None:

            print(
                "No product available"
            )

            continue

        print("1. FedEx")
        print("2. DHL")

        carrier_choice = input(
            "Choose carrier: "
        )

        quantity = float(
            input(
                "Quantity: "
            )
        )

        if carrier_choice == "1":

            carrier = FedExCarrier()

        elif carrier_choice == "2":

            carrier = DHLCarrier()

        else:

            carrier = object()

        dispatch_to_carrier(
            carrier,
            current_product,
            quantity
        )

        print(
            "Current stock:",
            current_product.stock_quantity
        )

    # ================= 7 =================
    elif choice == "7":

        print(
            "Thanks for using "
            "Amazon Inventory Simulator Pro!"
        )

        break

    else:

        print(
            "Invalid choice"
        )