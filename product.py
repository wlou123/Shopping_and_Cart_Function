class Product:
    """Represents a product in the e-commerce system"""
    def __init__(self, product_id: str, product_name: str, description: str,
                 price: float, availability: bool, category: str,
                 subcategory: str, brand: str):
        self.product_id = product_id
        self.product_name = product_name
        self.description = description
        self.price = price
        self.availability = availability
        self.category = category
        self.subcategory = subcategory
        self.brand = brand