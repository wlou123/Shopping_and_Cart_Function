from datetime import datetime

class CartItem:
    """Represents an item in a shopping cart"""
    def __init__(self, item_id: str, product_id: str, quantity: int,
                 individual_price: float, added_time: datetime = None):
        self.item_id = item_id
        self.product_id = product_id
        self.quantity = quantity
        self.individual_price = individual_price
        self.added_time = added_time or datetime.now()