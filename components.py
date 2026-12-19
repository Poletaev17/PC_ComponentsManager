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
        "price": read_price(),
        "specifications": input(
            "Дополнительные характеристики (например, AM4, DDR4, 650W): "
        ).strip()
    }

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


def find_component(components, component_id):
    return next((item for item in components if item["id"] == component_id), None)


def search_components(components):
    print("\n--- Поиск комплектующих ---")
    if not components:
        print("Каталог пока пуст.")
        return

    query = input("Введите название, производителя или характеристику: ").strip().casefold()
    if not query:
        print("Поисковый запрос не должен быть пустым.")
        return

    fields = ("category", "name", "manufacturer", "specifications")
    found = [
        item for item in components
        if any(query in str(item.get(field, "")).casefold() for field in fields)
    ]

    if not found:
        print("Совпадений не найдено.")
        return

    print(f"Найдено комплектующих: {len(found)}")
    show_components(found)


def edit_component(components):
    print("\n--- Редактирование комплектующей ---")
    if not components:
        print("Каталог пока пуст.")
        return

    show_components(components)
    try:
        component_id = int(input("Введите ID для редактирования: ").strip())
    except ValueError:
        print("ID должен быть целым числом.")
        return

    item = find_component(components, component_id)
    if item is None:
        print("Комплектующая с таким ID не найдена.")
        return

    print("Оставьте поле пустым, если не хотите менять значение.")
    name = input(f"Название [{item['name']}]: ").strip()
    manufacturer = input(f"Производитель [{item['manufacturer']}]: ").strip()
    price_text = input(f"Цена [{item['price']:.2f}]: ").strip()
    specifications = input(
        f"Характеристики [{item.get('specifications', '')}]: "
    ).strip()

    if name:
        item["name"] = name
    if manufacturer:
        item["manufacturer"] = manufacturer
    if specifications:
        item["specifications"] = specifications

    if price_text:
        try:
            new_price = float(price_text)
            if new_price < 0:
                print("Цена не может быть отрицательной. Остальные изменения сохранены.")
            else:
                item["price"] = new_price
        except ValueError:
            print("Некорректная цена. Остальные изменения сохранены.")

    save_data("data/components.json", components)
    print("Изменения сохранены.")


def delete_component(components, builds):
    print("\n--- Удаление комплектующей ---")
    if not components:
        print("Каталог пока пуст.")
        return

    show_components(components)
    try:
        component_id = int(input("Введите ID для удаления: ").strip())
    except ValueError:
        print("ID должен быть целым числом.")
        return

    item = find_component(components, component_id)
    if item is None:
        print("Комплектующая с таким ID не найдена.")
        return

    confirmation = input(
        f"Удалить «{item['name']}»? (да/нет): "
    ).strip().casefold()
    if confirmation not in ("да", "д", "yes", "y"):
        print("Удаление отменено.")
        return

    components.remove(item)

    # Удаляем ссылку на компонент из сохранённых сборок и пересчитываем стоимость.
    for build in builds:
        build["component_ids"] = [
            current_id for current_id in build.get("component_ids", [])
            if current_id != component_id
        ]
        build["total_price"] = sum(
            component["price"]
            for component in components
            if component["id"] in build["component_ids"]
        )

    save_data("data/components.json", components)
    save_data("data/builds.json", builds)
    print("Комплектующая удалена.")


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
        selected_ids = list(dict.fromkeys(
            int(value.strip()) for value in raw_ids.split(",") if value.strip()
        ))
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
