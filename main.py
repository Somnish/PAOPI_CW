import sys
import time

from agency import (
    Agency, Apartment, CommercialSpace,
    House, Client, ListingType,
    ViewingSession, PropertyEditor, BASE_DIR
    )


# 10. Допоміжні функції для вводу та меню
def show_menu():
    print("\n" + "=" * 50)
    print("      АГЕНТСТВО НЕРУХОМОСТІ ELITE HOUSE")
    print("=" * 50)
    print("1.  Показати всі об'єкти (за зростанням ціни)")
    print("2.  Додати квартиру")
    print("3.  Додати комерційне приміщення")
    print("4.  Додати будинок")
    print("5.  Фільтрація за ціною та типом")
    print("6.  Зберегти стан системи")
    print("7.  Експорт CSV (повний список)")
    print("8.  Демонстрація контекстного менеджера")
    print("9.  Показати статистику комісії")
    print("10. Редагувати об'єкт")
    print("11. Пошук об'єкта за назвою або ID")
    print("12. Експорт CSV через генератор (тільки доступні)")
    print("0.  Вихід")
    print("=" * 50)

def read_client() -> Client:
    name = input("Ім'я клієнта: ").strip()
    phone = input("Телефон: ").strip()
    email = input("Email: ").strip()
    if "@" not in email:
        raise ValueError("Email повинен містити символ @")
    return Client(name, phone, email)

def read_positive_float(prompt: str) -> float:
    value = float(input(prompt))
    if value <= 0:
        raise ValueError("Значення повинно бути більше нуля!")
    return value

def read_positive_int(prompt: str) -> int:
    value = int(input(prompt))
    if value <= 0:
        raise ValueError("Значення повинно бути більше нуля!")
    return value

def read_listing_type()-> ListingType:
    raw = input("Тип угоди (RENT / SALE): ").strip().upper()
    return ListingType[raw]


# 11. Блок демонстрації роботи (Головний цикл програми)
def main():
    agency = Agency("Elite House")

    # --- Робота з конфігурацією JSON ---
    try:
        agency.load_config()
    except FileNotFoundError:
        print("Файл config.json не знайдено.")

    # --- Бінарна серіалізація (Pickle) ---
    agency.load_state()

    print("\nЛаскаво просимо до системи агентства нерухомості!")

    while True:
        show_menu()
        try:
            choice = input("\nОберіть пункт меню: ").strip()
 
            match choice:
                case "1":
                    if len(agency) == 0:
                        print("\nБаза об'єктів порожня.")
                    else:
                        print(f"\nУсього об'єктів: {len(agency)}")
                        for obj in agency:
                            print(obj.get_description())

                case "2":
                    print("\n--- Додавання квартири ---")
                    title = input("Назва: ").strip()
                    price = read_positive_float("Ціна: ")
                    area = read_positive_float("Площа: ")
                    floor = read_positive_int("Поверх: ")
                    client = read_client()
                    listing_type = read_listing_type()
                    agency.add_property(Apartment(title, price, area, client, listing_type, floor))
                    print("Квартиру додано.")

                case "3":
                    print("\n--- Додавання комерції ---")
                    title = input("Назва: ")
                    price = read_positive_float("Ціна: ")
                    area = read_positive_float("Площа: ")
                    business_type = input("Тип бізнесу: ")
                    client = read_client()
                    listing_type = read_listing_type()
                    agency.add_property(CommercialSpace(title, price, area, client, listing_type, business_type))
                    print("Комерційне приміщення додано.")

                case "4":
                    print("\n--- Додавання будинку ---")
                    title = input("Назва: ")
                    price = read_positive_float("Ціна: ")
                    area = read_positive_float("Площа: ")
                    floors = read_positive_int("Кількість поверхів: ")
                    client = read_client()
                    listing_type = read_listing_type()
                    agency.add_property(House(title, price, area, client, listing_type, floors))
                    print("Будинок додано.")

                case "5":
                    print("\n--- Фільтрація за ціною та типом ---")
                    min_price = float(input("Мінімальна ціна: "))
                    max_price = float(input("Максимальна ціна: "))
                    listing_type = read_listing_type()

                    print("\nСортування за ціною:")
                    print("1. Від дешевших до дорожчих")
                    print("2. Від дорожчих до дешевших")
                    sort_choice = input("Оберіть порядок: ").strip()
                    reverse = sort_choice == "2"

                    result = sorted(
                        agency.get_filtered_properties(min_price, max_price, listing_type),
                        reverse=reverse
                    )

                    if not result:
                        print("Нічого не знайдено.")
                    else:
                        print(f"\nЗнайдено {len(result)} об'єктів:")
                        for obj in result:
                            print(obj)

                case "6":
                    agency.save_state()

                case "7":
                    print("\n--- Експорт звіту в CSV ---")
                    agency.export_csv()

                case "8":
                    if len(agency) == 0:
                        print("Спочатку додайте об'єкт.")
                    else:
                        print("\n--- Демонстрація контекстного менеджера ---")
                        with ViewingSession(agency[0], timeout_seconds=3):
                            time.sleep(2)

                case "9":
                    print("\n--- Демонстрація функтора (Статистика) ---")
                    print(f"Кількість розрахунків: {agency.commission_calc.calculations_count}")
                    print(f"Загальна комісія: {agency.commission_calc.total_commission:,.0f} грн")

                
                case "10":
                    property_id = input("Введіть ID об'єкта: ")
                    prop = agency.find_by_id(property_id)
                    if prop is None:
                        print("Об'єкт не знайдено.")
                        continue

                    with PropertyEditor(prop) as editable:
                        new_title = input("Нова назва: ").strip()
                        if new_title:
                            editable.title = new_title

                        new_price = input("Нова ціна (Enter — залишити): ").strip()
                        if new_price:
                            editable.price = float(new_price)
                                                
                        current = "доступний(+)" if editable.is_available else "недоступний(-)"
                        print(f"Поточний статус: {current}")
                        change = input("Змінити статус? (доступний(+))/(недоступний(-))): ").strip().lower()

                        if change == "+":
                            editable.mark_as_available()
                            print("Статус змінено: доступний.")
                        elif change == "-":
                            editable.mark_as_sold()
                            print(f"Статус змінено: {editable.status}")

                    print("Зміни збережено.")

                case "11":
                    print("\n--- Пошук об'єкта ---")
                    query = input("Введіть назву або ID: ").strip()

                    # Спочатку пошук за ID
                    found_by_id = agency.find_by_id(query)
                    if found_by_id:
                        print("\nЗнайдено за ID:")
                        print(found_by_id)
                    else:
                        # Пошук за назвою
                        results = agency.search_by_title(query)
                        if results:
                            print(f"\nЗнайдено за назвою ({len(results)} шт.):")
                            for obj in results:
                                print(obj)
                        else:
                            print("Нічого не знайдено.")

                case "12":
                    print("\n--- Експорт через генератор (тільки доступні об'єкти) ---")
                    filepath = "available_export.csv"
                    full_path = BASE_DIR / filepath
                    with open(full_path, "w", encoding="utf-8-sig") as f:
                        for line in agency.export_to_csv_generator(only_available=True):
                            f.write(line + "\n")
                    print(f"Генераторний CSV збережено у файл: {filepath}")

                case "0":
                    print("\nАвтозбереження...")
                    agency.save_state()
                    print("До побачення!")
                    sys.exit()

                case _:
                    print("Невірний пункт меню.")

        except KeyError:
            print("\nПомилка: введіть RENT або SALE.")
        except ValueError as e:
            print(f"\nПомилка: {e}")
        except Exception as e:
            print(f"\nНевідома помилка: {e}")


if __name__ == "__main__":
    main()