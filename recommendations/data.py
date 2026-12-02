# Fictional dataset for the SmartShop FA04 assignment.
# All prices are in Singapore dollars.

PRODUCTS = [
    {
        "id": "P001",
        "name": "Wireless Mouse",
        "category": "Electronics",
        "price": 25,
        "description": "A compact wireless mouse for everyday computer use.",
    },
    {
        "id": "P002",
        "name": "Laptop Stand",
        "category": "Electronics",
        "price": 39,
        "description": "An adjustable stand for a laptop.",
    },
    {
        "id": "P003",
        "name": "Bluetooth Headphones",
        "category": "Electronics",
        "price": 65,
        "description": "Wireless headphones for music and online lessons.",
    },
    {
        "id": "P004",
        "name": "Exercise Mat",
        "category": "Fitness",
        "price": 29,
        "description": "A padded mat for stretching and home exercise.",
    },
    {
        "id": "P005",
        "name": "Resistance Bands",
        "category": "Fitness",
        "price": 19,
        "description": "A set of bands for strength and mobility exercises.",
    },
    {
        "id": "P006",
        "name": "Sports Water Bottle",
        "category": "Fitness",
        "price": 15,
        "description": "A reusable bottle for exercise and outdoor activities.",
    },
    {
        "id": "P007",
        "name": "Storage Containers",
        "category": "Home",
        "price": 22,
        "description": "Reusable containers for organising household items.",
    },
    {
        "id": "P008",
        "name": "Desk Organiser",
        "category": "Home",
        "price": 18,
        "description": "A desktop organiser for stationery and small items.",
    },
    {
        "id": "P009",
        "name": "Reading Lamp",
        "category": "Home",
        "price": 35,
        "description": "An adjustable lamp for reading and desk work.",
    },
]

USERS = [
    {
        "id": "U001",
        "name": "Alex Tan",
        "interests": ["Electronics"],
        "budget": 80,
    },
    {
        "id": "U002",
        "name": "Jamie Lim",
        "interests": ["Fitness"],
        "budget": 40,
    },
    {
        "id": "U003",
        "name": "Chris Lee",
        "interests": ["Home"],
        "budget": 50,
    },
    {
        "id": "U004",
        "name": "New Customer",
        "interests": [],
        "budget": 50,
    },
]

# Purchased product IDs for each fictional customer.
PURCHASE_HISTORY = {
    "U001": ["P001"],
    "U002": ["P004"],
    "U003": ["P007"],
    "U004": [],
}

# Products viewed but not necessarily purchased.
VIEW_HISTORY = {
    "U001": ["P002", "P003"],
    "U002": ["P005", "P006"],
    "U003": ["P008", "P009"],
    "U004": [],
}