class Medicine:
    medicine_count = 0

    def __init__(
        self,
        medicine_id,
        generic_name,
        brand_name,
        selling_price,
        stock_quantity
    ):
        if not generic_name or not generic_name.strip():
            raise ValueError("Generic name is required.")

        self.medicine_id = medicine_id
        self.generic_name = generic_name.strip()
        self.brand_name = brand_name.strip() if brand_name else ""

        self.__selling_price = 0
        self.__stock_quantity = 0

        self.selling_price = selling_price
        self.stock_quantity = stock_quantity

        Medicine.medicine_count += 1

    @property
    def selling_price(self):
        return self.__selling_price

    @selling_price.setter
    def selling_price(self, value):
        value = float(value)

        if value <= 0:
            raise ValueError("Selling price must be greater than zero.")

        self.__selling_price = value

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    @stock_quantity.setter
    def stock_quantity(self, value):
        value = int(value)

        if value < 0:
            raise ValueError("Stock cannot be negative.")

        self.__stock_quantity = value

    def reduce_stock(self, quantity):
        quantity = int(quantity)

        if quantity <= 0:
            raise ValueError("Quantity must be positive.")

        if quantity > self.__stock_quantity:
            raise ValueError("Insufficient stock.")

        self.__stock_quantity -= quantity

    def add_stock(self, quantity):
        quantity = int(quantity)

        if quantity <= 0:
            raise ValueError("Quantity must be positive.")

        self.__stock_quantity += quantity

    def get_details(self):
        return {
            "Medicine ID": self.medicine_id,
            "Generic Name": self.generic_name,
            "Brand Name": self.brand_name,
            "Selling Price": self.selling_price,
            "Stock Quantity": self.stock_quantity
        }

    @classmethod
    def get_medicine_count(cls):
        return Medicine.medicine_count

    @staticmethod
    def calculate_total(price, quantity):
        if price < 0 or quantity < 0:
            raise ValueError("Price and quantity cannot be negative.")

        return float(price) * int(quantity)