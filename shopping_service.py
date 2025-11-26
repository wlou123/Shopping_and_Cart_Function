from cart import Cart
from cart_item import CartItem


class ShoppingService:
    """Service for handling shopping cart operations"""

    def __init__(self):
        self.active_carts = {}

    def get_or_create_cart(self, session_id: str) -> Cart:
        """Get existing cart or create a new one"""
        if session_id not in self.active_carts:
            cart_id = f"cart_{session_id}"
            self.active_carts[session_id] = Cart(cart_id, session_id)
        return self.active_carts[session_id]

    def add_to_cart(self, session_id: str, product, quantity: int = 1):
        """Add product to cart with quantity"""
        cart = self.get_or_create_cart(session_id)

        # Check cart limits
        if len(cart.items) >= 20:
            raise ValueError("Cart cannot contain more than 20 items")
        if quantity > 10:
            raise ValueError("Cannot add more than 10 of the same product")

        # Check if product already in cart
        for item in cart.items:
            if item.product_id == product.product_id:
                if item.quantity + quantity > 10:
                    raise ValueError("Cannot exceed maximum quantity of 10 per product")
                item.quantity += quantity
                item.individual_price = product.price
                cart._update_totals()
                return

        # Add new item to cart
        item_id = f"item_{len(cart.items) + 1}"
        cart_item = CartItem(item_id, product.product_id, quantity, product.price)
        cart.items.append(cart_item)
        cart.items.sort(key=lambda x: x.added_time)
        cart._update_totals()

    def remove_from_cart(self, session_id: str, product_id: str):
        """Remove product from cart"""
        cart = self.get_or_create_cart(session_id)
        cart.items = [item for item in cart.items if item.product_id != product_id]
        cart._update_totals()

    def update_cart_item(self, session_id: str, product_id: str, quantity: int):
        """Update product quantity in cart"""
        cart = self.get_or_create_cart(session_id)

        if quantity > 10:
            raise ValueError("Cannot exceed maximum quantity of 10 per product")

        for item in cart.items:
            if item.product_id == product_id:
                if quantity <= 0:
                    self.remove_from_cart(session_id, product_id)
                else:
                    item.quantity = quantity
                cart._update_totals()
                return

        raise ValueError("Product not found in cart")

    def empty_cart(self, session_id: str):
        """Empty all items from cart"""
        cart = self.get_or_create_cart(session_id)
        cart.items = []
        cart._update_totals()

    def get_cart_details(self, session_id: str):
        """Get cart details"""
        return self.get_or_create_cart(session_id)

    def clear_cart_on_logout(self, session_id: str):
        """Clear cart when user logs out"""
        if session_id in self.active_carts:
            del self.active_carts[session_id]