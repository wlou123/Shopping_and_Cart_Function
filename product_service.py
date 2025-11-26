from product import Product
from brand import Brand
from category import Category
from subcategory import Subcategory
from data_loader import load_all_data


class ProductService:
    """Service for handling product data and operations"""

    def __init__(self, data_dir: str = "data"):
        self.products = []
        self.brands = {}
        self.categories = {}
        self.subcategories = {}
        self.data_dir = data_dir
        self._load_data()

    def _load_data(self):
        """Load data from CSV files"""
        data = load_all_data(self.data_dir)

        # Load brands
        for brand_data in data['brands']:
            brand = Brand(brand_data['brand_id'], brand_data['brand_name'])
            self.brands[brand.brand_id] = brand

        # Load categories
        for category_data in data['categories']:
            category = Category(category_data['category_id'], category_data['category_name'])
            self.categories[category.category_id] = category

        # Load subcategories
        for subcategory_data in data['subcategories']:
            subcategory = Subcategory(
                subcategory_data['subcategory_id'],
                subcategory_data['subcategory_name'],
                subcategory_data['category_id']
            )
            self.subcategories[subcategory.subcategory_id] = subcategory

        # Load products
        for product_data in data['products']:
            # Convert price to float
            price = float(product_data['price'])

            # Convert availability to boolean
            availability = product_data['availability'].lower() == 'true'

            product = Product(
                product_data['product_id'],
                product_data['product_name'],
                product_data['description'],
                price,
                availability,
                product_data['category'],
                product_data['subcategory'],
                product_data['brand']
            )
            self.products.append(product)

    def get_all_products(self):
        """Get all products"""
        return self.products

    def get_product_by_id(self, product_id: str):
        """Get product by ID"""
        for product in self.products:
            if product.product_id == product_id:
                return product
        return None

    def filter_products(self, category_id=None, subcategory_id=None, brand_id=None,
                        min_price=None, max_price=None, availability=None):
        """Filter products based on criteria"""
        results = self.products

        if category_id:
            results = [p for p in results if p.category == category_id]
        if subcategory_id:
            results = [p for p in results if p.subcategory == subcategory_id]
        if brand_id:
            results = [p for p in results if p.brand == brand_id]
        if min_price is not None:
            results = [p for p in results if p.price >= min_price]
        if max_price is not None:
            results = [p for p in results if p.price <= max_price]
        if availability is not None:
            results = [p for p in results if p.availability == availability]

        return results