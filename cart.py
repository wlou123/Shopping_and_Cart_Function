class Cart:
    """Represents a shopping cart in the e-commerce system"""

    def __init__(self, cart_id: str, session_id: str):
        self.cart_id = cart_id
        self.session_id = session_id
        self.items = []
        self.item_count = 0
        self.total_price = 0.0

    def _update_totals(self):
        """Update cart totals based on items"""
        self.item_count = len(self.items)
        self.total_price = sum(item.individual_price * item.quantity for item in self.items)