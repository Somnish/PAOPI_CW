import pickle
import csv
import json
import uuid
import time
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
from typing import List

BASE_DIR = Path(__file__).parent


# 1. Перелічуваний тип
class ListingType(Enum):
    RENT = "Оренда"
    SALE = "Продаж"


# 2. Структура даних
@dataclass
class Client:
    name: str
    phone: str
    email: str

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("Ім'я клієнта не може бути порожнім!")
        if "@" not in self.email:
            raise ValueError("Email повинен містити символ @")


# 3. Базовий клас
class Property:

    def __init__(self, title: str, price: float, area: float, client: Client, listing_type: ListingType, is_available: bool = True):
        self._id = str(uuid.uuid4())[:8]
        self.title = title
        self.price = price
        self.area = area
        self.client = client
        self.is_available = is_available
        self.listing_type = listing_type
        self._status = "Доступний"

    @property
    def property_id(self):
        return self._id

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value <= 0:
            raise ValueError("Ціна нерухомості повинна бути більшою за нуль!")
        self._price = value

    def __str__(self):
        return f"[{self._id}] {self.title} | {self.listing_type.value} | {self.price:,.0f} грн"

    def __repr__(self):
        return f"{self.__class__.__name__}(id='{self._id}', title='{self.title}', price={self.price})"

    def __lt__(self, other):
        return self.price < other.price

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Назва не може бути порожньою")
        self._title = value

    @property
    def area(self):
        return self._area

    @area.setter
    def area(self, value):
        if value <= 0:
            raise ValueError("Площа має бути більшою за нуль")
        self._area = value

    def __add__(self, other):
        if isinstance(other, Property):
            return self.price + other.price
        if isinstance(other, (int, float)):
            return self.price + other
        raise TypeError("Додавати можна лише нерухомість або число!")
    
    @property
    def is_available(self):
        return self._is_available
    
    @is_available.setter        
    def is_available(self, value):
        if not isinstance(value, bool):
            raise TypeError("is_available має бути True або False")
        self._is_available = value

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        self._status = value

    def mark_as_sold(self):
        self._is_available = False
        if self.listing_type == ListingType.SALE:
            self._status = "Продано"
        else:
            self._status = "Здано в оренду"

    def mark_as_available(self):
        self._is_available = True
        self._status = "Доступний"

    def get_description(self) -> str:
        return (f"Нерухомість: {self._title}, площа {self._area} м², "
                f"ціна: {self._price:,.0f} грн, тип: {self.listing_type.value}")
    


# 4. Класи нащадки (Наслідування та Поліморфізм)
class Apartment(Property):

    def __init__(self, title, price, area, client, listing_type, floor):
        super().__init__(title, price, area, client, listing_type)
        self.floor = floor

    def __str__(self):
        return (f"[{self.property_id}] {self.title} | "
                f"Квартира (поверх {self.floor}) | "
                f"{self.listing_type.value} | {self.price:,.0f} грн | {self.status}")
    
    def __repr__(self):
        return (f"Apartment(id='{self.property_id}', title='{self.title}', "
                f"price={self.price}, floor={self.floor})")
    
    def get_description(self) -> str:
        return (f"Квартира: {self._title}, поверх {self.floor}, площа {self._area} м², "
                f"ціна: {self._price:,.0f} грн, тип: {self.listing_type.value}")
    
    

class CommercialSpace(Property):

    def __init__(self, title, price, area, client, listing_type, business_type):
        super().__init__(title, price, area, client, listing_type)
        self.business_type = business_type

    def __str__(self):
        return f"[{self.property_id}] {self.title} | Комерція ({self.business_type}) | {self.listing_type.value} | {self.price:,.0f} грн | {self.status}"

    def __repr__(self):
        return (f"CommercialSpace(id='{self.property_id}', title='{self.title}', "
                f"price={self.price}, business_type='{self.business_type}')")
    
    def get_description(self) -> str:
            return (f"Комерція ({self.business_type}): {self._title}, площа {self._area} м², "
                    f"ціна: {self._price:,.0f} грн, тип: {self.listing_type.value}")

class House(Property):

    def __init__(self, title, price, area, client, listing_type, floors):
        super().__init__(title, price, area, client, listing_type)
        self.floors = floors

    def __str__(self):
        return f"[{self.property_id}] {self.title} | Будинок ({self.floors} поверхи) | {self.listing_type.value} | {self.price:,.0f} грн | {self.status}"

    def __repr__(self):
        return (f"House(id='{self.property_id}', title='{self.title}', "
                f"price={self.price}, floors={self.floors})")
    
    def get_description(self) -> str:
            return (f"Будинок: {self._title}, {self.floors} поверхи, площа {self._area} м², "
                    f"ціна: {self._price:,.0f} грн, тип: {self.listing_type.value}")



# 5. Функтор (Збереження внутрішнього стану)
class CommissionCalculator:

    def __init__(self, sale_rate=0.05, rent_rate=0.5):
        self.sale_rate = sale_rate
        self.rent_rate = rent_rate
        self.calculations_count = 0
        self.total_commission = 0

    # Перевантаження оператора виклику об'єкта як функції
    def __call__(self, prop):
        self.calculations_count += 1
        if prop.listing_type == ListingType.SALE:
            commission = prop.price * self.sale_rate
        else:
            commission = prop.price * self.rent_rate
        self.total_commission += commission
        return commission


# 6. Ітератор (Фільтрація за ціною та типом)
class PropertyFilterIterator:

    def __init__(self, properties, min_price, max_price, target_type, only_available=True):
        self.properties = properties
        self.min_price = min_price
        self.max_price = max_price
        self.target_type = target_type
        self.only_available = only_available 
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self.index < len(self.properties):
            prop = self.properties[self.index]
            self.index += 1

            price_ok = self.min_price <= prop.price <= self.max_price
            type_ok = prop.listing_type == self.target_type
            available_ok = (not self.only_available) or prop.is_available

            if price_ok and type_ok and available_ok:
                return prop

        raise StopIteration

# 7. Контекстний менеджер (Управління сесіями перегляду)
class ViewingSession:

    def __init__(self, prop, timeout_seconds=5):
        self.prop = prop
        self.timeout_seconds = timeout_seconds
        self.status = "Pending"

    def __enter__(self):
        print(f"\nПочаток перегляду: {self.prop.title}")
        self.start_time = time.time()
        self.status = "Active"
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time
        if elapsed > self.timeout_seconds:
            self.status = "Expired"
        else:
            self.status = "Completed"
        print(f"Завершення перегляду. Статус: {self.status}")
        return False


# 8. Клас-редактор (Контекстний менеджер для редагування властивостей)
class PropertyEditor:

    def __init__(self, prop):
        self.prop = prop

    def __enter__(self):
        self.backup = {
            "title": self.prop.title,
            "price": self.prop.price,
            "area": self.prop.area,
            "is_available": self.prop.is_available,
            "status": self.prop.status 
        }
        print(f"\nПочаток редагування об'єкта {self.prop.property_id}")
        return self.prop

    def __exit__(self, exc_type, exc_val, exc_tb):

        if exc_type:
            self.prop.title = self.backup["title"]
            self.prop.price = self.backup["price"]
            self.prop.area = self.backup["area"]
            self.prop.is_available = self.backup["is_available"]
            self.prop.status = self.backup["status"]
            print("Помилка редагування. Дані відновлено.")

        else:
            print("Редагування успішно завершено.")
        return False


# 9. Клас-менеджер (Композиція)
class Agency:

    def __init__(self, name):
        self.name = name
        self._properties: List[Property] = []
        self.commission_calc = CommissionCalculator()
        self.config = {}

    # --- Робота з конфігурацією JSON ---
    def load_config(self, filepath="config.json"):
        path = BASE_DIR / filepath
        with open(path, "r", encoding="utf-8") as f:
            self.config = json.load(f)

    def add_property(self, prop):
        limit = self.config.get("max_listings", 100)
        if len(self._properties) >= limit:
            print(f"Досягнуто ліміт оголошень ({limit})")
            return
        self._properties.append(prop)
        # Автоматичний підрахунок комісії при додаванні
        self.commission_calc(prop)

        
    def find_by_id(self, property_id: str):
        for prop in self._properties:
            if prop.property_id == property_id:
                return prop
        return None


    def search_by_title(self, keyword: str):
        results = []

        for prop in self._properties:
            if keyword.lower() in prop.title.lower():
                results.append(prop)

        return results

    # Виклик кастомного ітератора
    def get_filtered_properties(self, min_price, max_price, target_type, only_available=True):
        return PropertyFilterIterator(
            self._properties, min_price, max_price, target_type, only_available)
    
    # --- Генератори та ліниві обчислення ---
    def export_to_csv_generator(self, only_available: bool = False):
        yield "ID,Назва,Категорія,Тип,Ціна,Площа,Клієнт,Доступний"
        for p in self._properties:
            if only_available and not p.is_available:
                continue
            yield (f"{p.property_id},{p.title},{type(p).__name__},"
                f"{p.listing_type.value},{p.price},{p.area},"
                f"{p.client.name},{'Так' if p.is_available else 'Ні'}")
            
    # --- Бінарна серіалізація (Pickle) ---
    def save_state(self, filepath="agency.pkl"):
        path = BASE_DIR / filepath
        state = {
            "agency_name": self.name,
            "properties": self._properties,
            "commission_calc": self.commission_calc,
        }
        with open(path, "wb") as f:
            pickle.dump(state, f)
        print("Стан успішно збережено.")

    def load_state(self, filepath="agency.pkl"):
        path = BASE_DIR / filepath
        try:
            with open(path, "rb") as f:
                state = pickle.load(f)
            self.name = state.get("agency_name", self.name)
            self._properties = state.get("properties", [])
            self.commission_calc = state.get("commission_calc", CommissionCalculator())
        except FileNotFoundError:
            print("Файл збереження не знайдено. Розпочинаємо з порожньою базою.")

    # --- Експорт звіту в CSV ---
    def export_csv(self, filepath="properties.csv", only_available: bool = False):
        path = BASE_DIR / filepath
        props = [p for p in self._properties if p.is_available] if only_available else self._properties
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Назва", "Категорія", "Тип", "Ціна", "Площа", "Клієнт", "Доступний"])
            for p in props:
                writer.writerow([
                    p.property_id, p.title, type(p).__name__,
                    p.listing_type.value, p.price, p.area,
                    p.client.name, "Так" if p.is_available else "Ні"
                ])
        print("CSV успішно створено.")

    def __str__(self) -> str:
        return f"Агентство '{self.name}': {len(self._properties)} об'єктів"

    def __repr__(self) -> str:
        return f"Agency(name={self.name!r}, listings_count={len(self._properties)})"
        
    def __iter__(self):
        return iter(sorted(self._properties))

    def __len__(self):
        return len(self._properties)

    def __getitem__(self, index):
        return self._properties[index]