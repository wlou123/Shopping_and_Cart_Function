class Subcategory:
    """Represents a product subcategory"""
    def __init__(self, subcategory_id: str, subcategory_name: str, category_id: str):
        self.subcategory_id = subcategory_id
        self.subcategory_name = subcategory_name
        self.category_id = category_id