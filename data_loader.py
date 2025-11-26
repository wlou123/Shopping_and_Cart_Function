import csv
import os


def load_csv_data(filename: str) -> list:
    """Load data from a CSV file"""
    data = []
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                data.append(row)
    except FileNotFoundError:
        print(f"Warning: File not found - {filename}")
    except Exception as e:
        print(f"Error loading {filename}: {str(e)}")
    return data


def load_all_data(data_dir: str = 'data'):
    """Load all data from CSV files"""
    data = {}

    # Construct file paths
    brands_path = os.path.join(data_dir, 'brands.csv')
    categories_path = os.path.join(data_dir, 'categories.csv')
    subcategories_path = os.path.join(data_dir, 'subcategories.csv')
    products_path = os.path.join(data_dir, 'products.csv')

    # Load data
    data['brands'] = load_csv_data(brands_path)
    data['categories'] = load_csv_data(categories_path)
    data['subcategories'] = load_csv_data(subcategories_path)
    data['products'] = load_csv_data(products_path)

    return data