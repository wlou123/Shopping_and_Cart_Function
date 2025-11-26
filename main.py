from session_service import SessionService
from shopping_service import ShoppingService
from product_service import ProductService
from customer import Customer


class FeatureThreeSystem:
    """Main system class with interface connections for login and checkout"""

    def __init__(self, customer_data=None, checkout_callback=None):
        """
        Initialize system with customer data from login module and checkout callback

        Args:
            customer_data: Dict containing customer information from login module
                         Expected keys: customer_id, customer_name
            checkout_callback: Function to call when proceeding to checkout
        """
        self.session_service = SessionService()
        self.shopping_service = ShoppingService()
        self.product_service = ProductService()
        self.current_session = None
        self.checkout_callback = checkout_callback

        # Use provided customer data or create default customer
        if customer_data and 'customer_id' in customer_data:
            self.current_customer = Customer(
                customer_data['customer_id'],
                customer_data.get('customer_name', 'Customer')
            )
        else:
            self.current_customer = Customer("cust_001", "John Doe")

    def run(self, from_login=True):
        """
        Run the system with interface connections

        Args:
            from_login: Boolean indicating if called from login module

        Returns:
            Dict containing checkout data if proceeding to checkout
            None if returning to login or other module
        """
        if from_login:
            print("=" * 60)
            print("E-Commerce Shopping System")
            print("=" * 60)
            print(f"Welcome, {self.current_customer.customer_name}!")

        # Create session
        self.current_session = self.session_service.create_session(self.current_customer.customer_id)

        # Start product browsing
        result = self.product_browsing_screen()

        # Cleanup
        self.session_service.end_session(self.current_session.session_id)
        self.shopping_service.clear_cart_on_logout(self.current_session.session_id)

        # Return checkout data if proceeding to checkout
        if result == "checkout":
            return self.prepare_checkout_data()

        return None

    def prepare_checkout_data(self):
        """Prepare data for checkout module"""
        cart = self.shopping_service.get_cart_details(self.current_session.session_id)

        checkout_data = {
            'customer_id': self.current_customer.customer_id,
            'customer_name': self.current_customer.customer_name,
            'session_id': self.current_session.session_id,
            'cart_items': [],
            'total_price': cart.total_price,
            'item_count': cart.item_count,
            'checkout_type': 'cart'  # or 'buy_now'
        }

        # Add cart items details
        for item in cart.items:
            product = self.product_service.get_product_by_id(item.product_id)
            if product:
                checkout_data['cart_items'].append({
                    'product_id': product.product_id,
                    'product_name': product.product_name,
                    'quantity': item.quantity,
                    'unit_price': item.individual_price,
                    'total_price': item.quantity * item.individual_price
                })

        return checkout_data

    def prepare_buy_now_data(self, product, quantity):
        """Prepare data for buy now checkout"""
        return {
            'customer_id': self.current_customer.customer_id,
            'customer_name': self.current_customer.customer_name,
            'session_id': self.current_session.session_id,
            'cart_items': [{
                'product_id': product.product_id,
                'product_name': product.product_name,
                'quantity': quantity,
                'unit_price': product.price,
                'total_price': quantity * product.price
            }],
            'total_price': quantity * product.price,
            'item_count': 1,
            'checkout_type': 'buy_now'
        }

    # === EXTERNAL INTERFACE METHODS ===

    def set_customer_data(self, customer_data):
        """Set customer data from external login module"""
        if customer_data and 'customer_id' in customer_data:
            self.current_customer = Customer(
                customer_data['customer_id'],
                customer_data.get('customer_name', 'Customer')
            )
            return True
        return False

    def set_checkout_callback(self, checkout_callback):
        """Set checkout callback function"""
        self.checkout_callback = checkout_callback

    def get_cart_summary(self):
        """Get current cart summary for external modules"""
        if not self.current_session:
            return None

        cart = self.shopping_service.get_cart_details(self.current_session.session_id)
        return {
            'item_count': cart.item_count,
            'total_price': cart.total_price,
            'session_id': self.current_session.session_id
        }

    def clear_cart(self):
        """Clear cart - called by external modules"""
        if self.current_session:
            self.shopping_service.empty_cart(self.current_session.session_id)
            return True
        return False


    def product_browsing_screen(self):
        """Product browsing screen as shown in flowchart"""
        while True:
            print("\n" + "=" * 60)
            print("PRODUCT BROWSING SCREEN")
            print("=" * 60)

            # Display available products (default by category)
            products = self.product_service.get_all_products()
            for i, product in enumerate(products, 1):
                availability = "Available" if product.availability else "Out of Stock"
                print(f"{i}. {product.product_name} - ${product.price:.2f} ({availability})")

            print("\nFilter Options:")
            print(f"{len(products) + 1}. Category")
            print(f"{len(products) + 2}. Brand")
            print(f"{len(products) + 3}. Price Range")
            print(f"{len(products) + 4}. Availability")
            print("-1. View Cart")  # Direct cart access
            print("0. Log out")

            try:
                choice = int(input("\nEnter your choice: "))

                if choice == 0:
                    return "logout"
                elif choice == -1:  # Direct cart access
                    result = self.shopping_cart_page()
                    if result == "checkout":
                        return "checkout"
                elif 1 <= choice <= len(products):
                    result = self.show_product_detail(products[choice - 1])
                    if result == "checkout":
                        return "checkout"
                elif choice == len(products) + 1:
                    self.filter_by_category()
                elif choice == len(products) + 2:
                    self.filter_by_brand()
                elif choice == len(products) + 3:
                    self.filter_by_price_range()
                elif choice == len(products) + 4:
                    self.filter_by_availability()
                else:
                    print("Invalid choice")
            except ValueError:
                print("Please enter a valid number")

    def shopping_cart_page(self):
        """Shopping cart page as shown in flowchart"""
        while True:
            cart = self.shopping_service.get_cart_details(self.current_session.session_id)

            print("\n" + "=" * 60)
            print("SHOPPING CART PAGE")
            print("=" * 60)

            if cart.item_count == 0:
                print("Your cart is empty")
            else:
                print(f"Cart contains {cart.item_count} items (Maximum 20 items per cart)")
                print("-" * 40)
                # Items ordered by time of addition
                for item in cart.items:
                    product = self.product_service.get_product_by_id(item.product_id)
                    if product:
                        print(f"{product.product_name}")
                        print(f"  Price: ${item.individual_price:.2f}")
                        print(f"  Quantity: {item.quantity}")
                        print(f"  Total: ${item.quantity * item.individual_price:.2f}")
                        print()
                print(f"TOTAL PRICE: ${cart.total_price:.2f}")

            print("\nOptions:")
            if cart.item_count > 0:
                print("1. Edit options")
            print("-1. Check out")  # Matches flowchart
            print("0. Return to shopping")  # Matches flowchart

            try:
                choice = int(input("\nEnter your choice: "))

                if choice == 0:
                    return "back"
                elif choice == -1:
                    if cart.item_count > 0:
                        return self.checkout_flow()
                    else:
                        print("Your cart is empty")
                elif choice == 1 and cart.item_count > 0:
                    self.product_edit_options()
                else:
                    print("Invalid choice")
            except ValueError:
                print("Please enter a valid number")

    def product_edit_options(self):
        """Product edit options as shown in flowchart"""
        while True:
            print("\nPRODUCT EDIT OPTIONS")
            print("-" * 30)
            print("1. Remove item")
            print("2. Update quantity")
            print("3. Empty cart")
            print("0. Back to cart")

            try:
                choice = int(input("\nEnter your choice: "))

                if choice == 0:
                    return
                elif choice == 1:
                    self.remove_item_flow()
                elif choice == 2:
                    self.update_quantity_flow()
                elif choice == 3:
                    self.empty_cart_confirm()
                else:
                    print("Invalid choice")
            except ValueError:
                print("Please enter a valid number")

    def remove_item_flow(self):
        """Remove item flow as shown in flowchart"""
        cart = self.shopping_service.get_cart_details(self.current_session.session_id)
        if cart.item_count == 0:
            print("Cart is empty")
            return

        print("\nREMOVE ITEM")
        print("-" * 20)
        for i, item in enumerate(cart.items, 1):
            product = self.product_service.get_product_by_id(item.product_id)
            if product:
                print(f"{i}. {product.product_name} - Qty: {item.quantity}")

        try:
            choice = int(input("Enter item number to remove (0 to cancel): "))
            if choice == 0:
                return
            if 1 <= choice <= len(cart.items):
                product_id = cart.items[choice - 1].product_id
                self.shopping_service.remove_from_cart(self.current_session.session_id, product_id)
                print("Item removed from cart")
            else:
                print("Invalid item number")
        except ValueError:
            print("Invalid input")

    def update_quantity_flow(self):
        """Update quantity flow as shown in flowchart"""
        cart = self.shopping_service.get_cart_details(self.current_session.session_id)
        if cart.item_count == 0:
            print("Cart is empty")
            return

        print("\nUPDATE QUANTITY")
        print("-" * 20)
        for i, item in enumerate(cart.items, 1):
            product = self.product_service.get_product_by_id(item.product_id)
            if product:
                print(f"{i}. {product.product_name} - Current Qty: {item.quantity}")

        try:
            choice = int(input("Enter item number to update (0 to cancel): "))
            if choice == 0:
                return
            if 1 <= choice <= len(cart.items):
                product_id = cart.items[choice - 1].product_id
                new_quantity = int(input("Enter new quantity (1-10): "))
                if 1 <= new_quantity <= 10:
                    self.shopping_service.update_cart_item(
                        self.current_session.session_id, product_id, new_quantity
                    )
                    print("Quantity updated")
                else:
                    print("Quantity must be between 1 and 10")
            else:
                print("Invalid item number")
        except ValueError:
            print("Invalid input")

    def filter_by_category(self):
        """Filter products by category and subcategory"""
        print("\nFilter by Category:")
        categories = list(self.product_service.categories.values())
        for i, category in enumerate(categories, 1):
            print(f"{i}. {category.category_name}")
        print("0. Back")

        try:
            choice = int(input("\nSelect category: "))
            if choice == 0:
                return
            if 1 <= choice <= len(categories):
                category_id = list(self.product_service.categories.keys())[choice - 1]
                self.filter_by_subcategory_in_category(category_id)
            else:
                print("Invalid category number")
        except ValueError:
            print("Please enter a valid number")

    def filter_by_subcategory_in_category(self, category_id):
        """Filter products by subcategory within a specific category"""
        print("\nFilter by Subcategory:")
        subcategories = [
            sub for sub in self.product_service.subcategories.values()
            if sub.category_id == category_id
        ]

        if not subcategories:
            print("No subcategories found for this category")
            return

        for i, subcategory in enumerate(subcategories, 1):
            print(f"{i}. {subcategory.subcategory_name}")
        print("0. Back")

        try:
            choice = int(input("\nSelect subcategory: "))
            if choice == 0:
                return
            if 1 <= choice <= len(subcategories):
                subcategory_id = subcategories[choice - 1].subcategory_id
                filtered_products = self.product_service.filter_products(
                    category_id=category_id,
                    subcategory_id=subcategory_id
                )
                self.browse_filtered_products(
                    filtered_products,
                    f"Category: {self.product_service.categories[category_id].category_name} > "
                    f"Subcategory: {subcategories[choice - 1].subcategory_name}"
                )
            else:
                print("Invalid subcategory number")
        except ValueError:
            print("Please enter a valid number")

    def filter_by_brand(self):
        """Filter products by brand"""
        print("\nFilter by Brand:")
        brands = list(self.product_service.brands.values())
        for i, brand in enumerate(brands, 1):
            print(f"{i}. {brand.brand_name}")
        print("0. Back")

        try:
            choice = int(input("\nEnter your choice: "))
            if choice == 0:
                return
            if 1 <= choice <= len(brands):
                brand_id = list(self.product_service.brands.keys())[choice - 1]
                filtered_products = self.product_service.filter_products(brand_id=brand_id)
                self.browse_filtered_products(filtered_products, f"Brand: {brands[choice - 1].brand_name}")
            else:
                print("Invalid brand number")
        except ValueError:
            print("Please enter a valid number")

    def filter_by_price_range(self):
        """Filter products by price range"""
        print("\nFilter by Price Range:")
        print("1. Under $50")
        print("2. $50 - $100")
        print("3. $100 - $500")
        print("4. $500 - $1000")
        print("5. Over $1000")
        print("0. Back")

        try:
            choice = int(input("\nEnter your choice: "))
            if choice == 0:
                return

            filtered_products = []
            if choice == 1:
                filtered_products = self.product_service.filter_products(max_price=50)
            elif choice == 2:
                filtered_products = self.product_service.filter_products(min_price=50, max_price=100)
            elif choice == 3:
                filtered_products = self.product_service.filter_products(min_price=100, max_price=500)
            elif choice == 4:
                filtered_products = self.product_service.filter_products(min_price=500, max_price=1000)
            elif choice == 5:
                filtered_products = self.product_service.filter_products(min_price=1000)
            else:
                print("Invalid choice")
                return

            price_ranges = ["Under $50", "$50 - $100", "$100 - $500", "$500 - $1000", "Over $1000"]
            self.browse_filtered_products(filtered_products, f"Price Range: {price_ranges[choice - 1]}")
        except ValueError:
            print("Please enter a valid number")

    def filter_by_availability(self):
        """Filter products by availability"""
        print("\nFilter by Availability:")
        print("1. Available")
        print("2. Out of Stock")
        print("0. Back")

        try:
            choice = int(input("\nEnter your choice: "))
            if choice == 0:
                return
            if choice == 1:
                filtered_products = self.product_service.filter_products(availability=True)
                self.browse_filtered_products(filtered_products, "Available Products")
            elif choice == 2:
                filtered_products = self.product_service.filter_products(availability=False)
                self.browse_filtered_products(filtered_products, "Out of Stock Products")
            else:
                print("Invalid choice")
        except ValueError:
            print("Please enter a valid number")

    def browse_filtered_products(self, products, filter_name):
        """Browse filtered products"""
        if not products:
            print(f"No products found for {filter_name}")
            return

        while True:
            print(f"\n{filter_name}")
            print("-" * 40)
            for i, product in enumerate(products, 1):
                availability = "Available" if product.availability else "Out of Stock"
                print(f"{i}. {product.product_name} - ${product.price:.2f} ({availability})")

            print("0. Back to browsing")

            try:
                choice = int(input("\nEnter product number to view details: "))
                if choice == 0:
                    return
                if 1 <= choice <= len(products):
                    result = self.show_product_detail(products[choice - 1])
                    if result == "checkout":
                        return "checkout"
                    return
                else:
                    print("Invalid product number")
            except ValueError:
                print("Please enter a valid number")

    def show_product_detail(self, product):
        """Show product detail page as shown in flowchart"""
        while True:
            print("\n" + "=" * 60)
            print("PRODUCT DETAIL PAGE")
            print("=" * 60)
            print(f"Name: {product.product_name}")
            print(f"Price: ${product.price:.2f}")
            print(f"Description: {product.description}")

            brand = self.product_service.brands.get(product.brand)
            category = self.product_service.categories.get(product.category)
            subcategory = self.product_service.subcategories.get(product.subcategory)

            if brand:
                print(f"Brand: {brand.brand_name}")
            if category and subcategory:
                print(f"Category: {category.category_name} > {subcategory.subcategory_name}")

            if product.availability:
                print("\nOptions:")
                print("1. Buy now")
                print("2. Add to cart")  # Matches flowchart order
                print("0. Back")

                try:
                    choice = int(input("\nEnter your choice: "))

                    if choice == 0:
                        return "back"
                    elif choice == 1:
                        result = self.buy_now(product)
                        if result == "checkout":
                            return "checkout"
                        return "back"
                    elif choice == 2:
                        self.add_to_cart_flow(product)
                        return "back"
                    else:
                        print("Invalid choice")
                except ValueError:
                    print("Please enter a valid number")
            else:
                print("\nProduct is out of stock")
                print("0. Back")
                try:
                    choice = int(input("\nEnter your choice: "))
                    if choice == 0:
                        return "back"
                except ValueError:
                    print("Please enter a valid number")

    def buy_now(self, product):
        """Handle buy now flow - direct checkout"""
        quantity = self.get_quantity(product, "buy")
        if quantity > 0:
            # Prepare buy now data
            buy_now_data = self.prepare_buy_now_data(product, quantity)

            # If checkout callback is set, use it
            if self.checkout_callback:
                print("\nRedirecting to checkout system...")
                self.checkout_callback(buy_now_data)
                return "checkout"
            else:
                # Fallback to internal checkout
                total = product.price * quantity
                print(f"Purchased {quantity} x {product.product_name}")
                print(f"Total: ${total:.2f}")
                print("Thank you for your purchase!")
                input("\nPress Enter to continue...")
                return "back"
        return "back"

    def add_to_cart_flow(self, product):
        """Handle add to cart flow"""
        quantity = self.get_quantity(product, "add to cart")
        if quantity > 0:
            try:
                self.shopping_service.add_to_cart(
                    self.current_session.session_id, product, quantity
                )
                print(f"Added {quantity} x {product.product_name} to cart")
            except ValueError as e:
                print(f"Error: {e}")

    def get_quantity(self, product, action):
        """Get quantity from user with validation"""
        while True:
            try:
                quantity = int(input(f"Enter quantity to {action} (1-10, 0 to cancel): "))
                if quantity == 0:
                    return 0
                if 1 <= quantity <= 10:
                    return quantity
                else:
                    print("Quantity must be between 1 and 10")
            except ValueError:
                print("Please enter a valid number")

    def empty_cart_confirm(self):
        """Confirm empty cart action as shown in flowchart"""
        print("\nEmpty Cart - Are you sure?")
        print("1. Yes")
        print("2. No")

        try:
            choice = int(input("Enter your choice: "))
            if choice == 1:
                self.shopping_service.empty_cart(self.current_session.session_id)
                print("Cart emptied")
            elif choice == 2:
                print("Cancelled")
            else:
                print("Invalid choice")
        except ValueError:
            print("Invalid input")

    def checkout_flow(self):
        """Handle checkout process - interface to external checkout system"""
        cart = self.shopping_service.get_cart_details(self.current_session.session_id)
        if cart.item_count == 0:
            print("Your cart is empty")
            return "back"

        print("\n" + "=" * 60)
        print("CHECKOUT PAGE")
        print("=" * 60)

        print("Proceeding to checkout...")
        print(f"Total amount: ${cart.total_price:.2f}")

        # If checkout callback is set, use it
        if self.checkout_callback:
            print("Redirecting to checkout system...")
            checkout_data = self.prepare_checkout_data()
            self.checkout_callback(checkout_data)
            return "checkout"
        else:
            # Fallback to internal checkout
            print("Processing payment internally...")
            self.shopping_service.empty_cart(self.current_session.session_id)
            print("Purchase confirmed! Thank you for your order.")
            input("\nPress Enter to continue...")
            return "back"


# === EXTERNAL MODULE INTERFACE FUNCTIONS ===

def create_shopping_system(customer_data=None, checkout_callback=None):
    """
    Factory function to create shopping system instance
    Called by login module after successful authentication

    Args:
        customer_data: Dict with customer information
        checkout_callback: Function to call when proceeding to checkout

    Returns:
        FeatureThreeSystem instance
    """
    return FeatureThreeSystem(customer_data, checkout_callback)


def process_checkout(checkout_data):
    """
    Process checkout data received from shopping system
    Called by payment/checkout module

    Args:
        checkout_data: Dict containing cart and customer information

    Returns:
        Dict with payment processing result
    """
    # This function would be implemented by the checkout module
    print("\n" + "=" * 60)
    print("CHECKOUT MODULE - Processing Order")
    print("=" * 60)
    print(f"Customer: {checkout_data.get('customer_name', 'Unknown')}")
    print(f"Checkout Type: {checkout_data.get('checkout_type', 'Unknown')}")
    print(f"Items: {checkout_data.get('item_count', 0)}")
    print(f"Total: ${checkout_data.get('total_price', 0):.2f}")

    # Simulate payment processing
    print("\nPayment processing completed successfully!")

    return {
        'status': 'success',
        'order_id': f"ORD_{checkout_data.get('session_id', 'unknown')}",
        'amount': checkout_data.get('total_price', 0),
        'customer_id': checkout_data.get('customer_id')
    }


# === STANDALONE RUN FOR TESTING ===
if __name__ == "__main__":
    # Test the system standalone
    print("Testing Feature Three System Standalone")

    # Simulate login data
    login_data = {
        'customer_id': 'cust_12345',
        'customer_name': 'Test User'
    }

    # Create system with login data and checkout callback
    system = FeatureThreeSystem(login_data, process_checkout)

    # Run the system
    result = system.run(from_login=True)

    if result:
        print("\nProceeding to checkout with data:")
        print(f"Customer: {result.get('customer_name')}")
        print(f"Total: ${result.get('total_price', 0):.2f}")

        # Simulate checkout processing
        payment_result = process_checkout(result)
        print(f"Checkout result: {payment_result}")
    else:
        print("\nReturning to login module")