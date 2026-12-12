from storage import save_data

CATEGORIES = {
    "1": "Процессор",
    "2": "Материнская плата",
    "3": "Видеокарта",
    "4": "Оперативная память",
    "5": "Блок питания",
    "6": "Накопитель"
}

def next_id(items):
    return max((item["id"] for item in items), default=0) + 1

def read_price():
    while True:
        try:
            value = float(input("Цена (руб.): "))
            if value < 0:
                print("Цена не может быть отрицательной.")
                continue
            return value
        except ValueError:
            print("Введите число.")

def add_component(components):
    print("\n--- Добавление комплектующей ---")
    for key, value in CATEGORIES.items():
        print(f"{key}. {value}")

    category_key = input("Категория: ").strip()
    if category_key not in CATEGORIES:
        print("Неизвестная категория.")
        return

    name = input("Название модели: ").strip()
    manufacturer = input("Производитель: ").strip()
    if not name or not manufacturer:
        print("Название и производитель не должны быть пустыми.")
        return

    component = {
        "id": next_id(components),
        "category": CATEGORIES[category_key],
        "name": name,
        "manufacturer": manufacturer,
        "price": read_price()
    }

    # В черновике технические характеристики вводятся универсально.
    specs = input("Дополнительные характеристики (например, AM4, DDR4, 650W): ").strip()
    component["specifications"] = specs

    components.append(component)
    save_data("data/components.json", components)
    print(f"Комплектующая добавлена. Её ID: {component['id']}")

def show_components(components):
    print("\n--- Каталог комплектующих ---")
    if not components:
        print("Каталог пока пуст.")
        return

    for item in components:
        print(
            f"ID: {item['id']} | {item['category']} | {item['name']} | "
            f"{item['manufacturer']} | {item['price']:.2f} руб. | "
            f"{item.get('specifications', '')}"
        )

def create_build(components, builds):
    print("\n--- Создание сборки ---")
    if not components:
        print("Сначала добавьте комплектующие в каталог.")
        return

    title = input("Название сборки: ").strip()
    if not title:
        print("Название сборки не может быть пустым.")
        return

    show_components(components)
    raw_ids = input("Введите ID комплектующих через запятую: ").strip()

    try:
        selected_ids = [int(x.strip()) for x in raw_ids.split(",") if x.strip()]
    except ValueError:
        print("ID должны быть целыми числами.")
        return

    selected = [item for item in components if item["id"] in selected_ids]
    if not selected:
        print("Не выбраны существующие комплектующие.")
        return

    total = sum(item["price"] for item in selected)
    build = {
        "id": next_id(builds),
        "name": title,
        "component_ids": [item["id"] for item in selected],
        "total_price": total
    }
    builds.append(build)
    save_data("data/builds.json", builds)
    print(f"Сборка сохранена. Общая стоимость: {total:.2f} руб.")

def show_builds(builds):
    print("\n--- Сохранённые сборки ---")
    if not builds:
        print("Сохранённых сборок пока нет.")
        return

    for build in builds:
        ids = ", ".join(map(str, build["component_ids"]))
        print(
            f"ID: {build['id']} | {build['name']} | "
            f"Комплектующие: {ids} | Итого: {build['total_price']:.2f} руб."
        )
