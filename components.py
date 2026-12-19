from copy import deepcopy

CATEGORY_FIELDS = {
    "CPU": {
        "title": "Процессор",
        "fields": [
            ("socket", "Сокет (например, AM4, LGA1700)"),
            ("cores", "Количество ядер", "int"),
            ("threads", "Количество потоков", "int"),
            ("tdp_w", "Тепловыделение TDP, Вт", "float"),
        ],
    },
    "Motherboard": {
        "title": "Материнская плата",
        "fields": [
            ("socket", "Сокет процессора"),
            ("ram_type", "Тип оперативной памяти (DDR4, DDR5)"),
            ("form_factor", "Форм-фактор (ATX, mATX, Mini-ITX)"),
            ("storage_interfaces", "Поддерживаемые интерфейсы накопителей через запятую (например, SATA, M.2 NVMe)"),
        ],
    },
    "GPU": {
        "title": "Видеокарта",
        "fields": [
            ("interface", "Интерфейс подключения (обычно PCIe x16)"),
            ("vram_gb", "Объём видеопамяти, ГБ", "int"),
            ("tdp_w", "Энергопотребление TDP, Вт", "float"),
            ("recommended_psu_w", "Рекомендуемая мощность БП, Вт", "int"),
        ],
    },
    "RAM": {
        "title": "Оперативная память",
        "fields": [
            ("ram_type", "Тип памяти (DDR4, DDR5)"),
            ("capacity_gb", "Общий объём, ГБ", "int"),
            ("frequency_mhz", "Частота, МГц", "int"),
        ],
    },
    "PSU": {
        "title": "Блок питания",
        "fields": [
            ("power_w", "Номинальная мощность, Вт", "int"),
        ],
    },
    "Storage": {
        "title": "Накопитель",
        "fields": [
            ("interface", "Интерфейс (SATA, M.2 NVMe)"),
            ("capacity_gb", "Объём, ГБ", "int"),
        ],
    },
}


def read_number(prompt, number_type=float, minimum=0):
    """Запрашивает число и повторяет ввод, пока значение не станет корректным."""
    while True:
        value = input(prompt).strip().replace(",", ".")
        try:
            number = number_type(value)
            if number < minimum:
                print(f"Значение должно быть не меньше {minimum}.")
                continue
            return number
        except ValueError:
            print("Ошибка: введите корректное число.")


def read_nonempty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Поле не должно быть пустым.")


def list_components(components):
    if not components:
        print("\nКаталог пока пуст.")
        return

    print("\n" + "=" * 95)
    print(f"{'ID':<5} {'Категория':<15} {'Название':<30} {'Производитель':<20} {'Цена':>10}")
    print("-" * 95)
    for item in components:
        category = CATEGORY_FIELDS.get(item.get("category"), {}).get("title", item.get("category", ""))
        print(
            f"{item.get('id', '?'):<5} {category[:14]:<15} "
            f"{item.get('name', '')[:29]:<30} "
            f"{item.get('manufacturer', '')[:19]:<20} "
            f"{item.get('price', 0):>10.2f}"
        )
    print("=" * 95)


def show_component_details(component):
    print(f"\nID: {component.get('id')}")
    print(f"Категория: {CATEGORY_FIELDS.get(component.get('category'), {}).get('title', component.get('category'))}")
    print(f"Название: {component.get('name')}")
    print(f"Производитель: {component.get('manufacturer')}")
    print(f"Цена: {component.get('price')}")

    excluded = {"id", "category", "name", "manufacturer", "price"}
    for key, value in component.items():
        if key not in excluded:
            print(f"{key}: {value}")


def add_component(components):
    print("\nКатегории:")
    categories = list(CATEGORY_FIELDS.keys())
    for index, category in enumerate(categories, start=1):
        print(f"{index}. {CATEGORY_FIELDS[category]['title']}")

    choice = read_number("Выберите категорию: ", int, 1)
    if choice > len(categories):
        print("Такой категории нет.")
        return

    category = categories[choice - 1]
    item = {
        "id": max((component.get("id", 0) for component in components), default=0) + 1,
        "category": category,
        "name": read_nonempty("Название модели: "),
        "manufacturer": read_nonempty("Производитель: "),
        "price": read_number("Цена: ", float, 0),
    }

    print("\nВведите характеристики:")
    for field in CATEGORY_FIELDS[category]["fields"]:
        key, description = field[0], field[1]
        if len(field) == 3:
            value_type = int if field[2] == "int" else float
            item[key] = read_number(f"{description}: ", value_type, 0)
        else:
            item[key] = read_nonempty(f"{description}: ")
            if key == "storage_interfaces":
                item[key] = [part.strip().upper() for part in item[key].split(",") if part.strip()]

    components.append(item)
    print(f"\nКомплектующее добавлено. Его ID: {item['id']}")


def delete_component(components):
    component_id = read_number("Введите ID комплектующего для удаления: ", int, 1)
    for item in components:
        if item.get("id") == component_id:
            show_component_details(item)
            confirmation = input("Удалить эту запись? (д/н): ").strip().lower()
            if confirmation == "д":
                components.remove(item)
                print("Запись удалена.")
            else:
                print("Удаление отменено.")
            return
    print("Комплектующее с таким ID не найдено.")


def edit_component(components):
    component_id = read_number("Введите ID комплектующего для редактирования: ", int, 1)
    item = next((x for x in components if x.get("id") == component_id), None)
    if item is None:
        print("Комплектующее не найдено.")
        return

    show_component_details(item)
    print("\nВведите новые основные данные. Enter — оставить прежнее значение.")
    new_name = input(f"Название [{item['name']}]: ").strip()
    new_manufacturer = input(f"Производитель [{item['manufacturer']}]: ").strip()
    new_price = input(f"Цена [{item['price']}]: ").strip().replace(",", ".")

    if new_name:
        item["name"] = new_name
    if new_manufacturer:
        item["manufacturer"] = new_manufacturer
    if new_price:
        try:
            price = float(new_price)
            if price < 0:
                raise ValueError
            item["price"] = price
        except ValueError:
            print("Некорректная цена. Она оставлена без изменений.")

    print("Основные данные обновлены. Для изменения технических характеристик удалите запись и добавьте её заново.")


def search_components(components):
    query = read_nonempty("Введите название или производителя для поиска: ").casefold()
    found = [
        item for item in components
        if query in item.get("name", "").casefold()
        or query in item.get("manufacturer", "").casefold()
    ]
    list_components(found)
    if found:
        details = input("Показать подробности по ID? (введите ID или Enter): ").strip()
        if details:
            try:
                component_id = int(details)
                item = next((x for x in found if x["id"] == component_id), None)
                if item:
                    show_component_details(item)
                else:
                    print("В найденных результатах такого ID нет.")
            except ValueError:
                print("ID должен быть целым числом.")


def compare_components(components):
    if len(components) < 2:
        print("Для сравнения нужно минимум два комплектующих.")
        return

    list_components(components)
    raw_ids = input("Введите ID комплектующих через запятую: ")
    try:
        ids = list(dict.fromkeys(int(part.strip()) for part in raw_ids.split(",") if part.strip()))
    except ValueError:
        print("Некорректный список ID.")
        return

    selected = [next((x for x in components if x.get("id") == item_id), None) for item_id in ids]
    if len(selected) < 2 or any(item is None for item in selected):
        print("Нужно указать минимум два существующих ID.")
        return

    categories = {item["category"] for item in selected}
    if len(categories) != 1:
        print("Для корректного сравнения выберите комплектующие одной категории.")
        return

    keys = []
    for item in selected:
        for key in item:
            if key not in {"id", "category"} and key not in keys:
                keys.append(key)

    print("\nСРАВНЕНИЕ КОМПЛЕКТУЮЩИХ")
    print("-" * 100)
    print(f"{'Характеристика':<25}", end="")
    for item in selected:
        print(f"{item.get('name', '')[:22]:>24}", end="")
    print()
    print("-" * 100)
    for key in keys:
        print(f"{key:<25}", end="")
        for item in selected:
            print(f"{str(item.get(key, '—'))[:22]:>24}", end="")
        print()


def choose_component(components, category, prompt):
    available = [item for item in components if item.get("category") == category]
    if not available:
        print(f"В каталоге нет категории: {CATEGORY_FIELDS[category]['title']}.")
        return None

    print(f"\n{prompt}")
    list_components(available)
    while True:
        raw = input("Введите ID или 0, чтобы пропустить: ").strip()
        try:
            component_id = int(raw)
            if component_id == 0:
                return None
            item = next((x for x in available if x.get("id") == component_id), None)
            if item:
                return item
            print("В этой категории нет комплектующего с таким ID.")
        except ValueError:
            print("Введите целое число.")


def create_build(components, builds):
    print("\nСОЗДАНИЕ СБОРКИ КОМПЬЮТЕРА")
    categories = [
        ("CPU", "Выберите процессор"),
        ("Motherboard", "Выберите материнскую плату"),
        ("RAM", "Выберите оперативную память"),
        ("GPU", "Выберите видеокарту (можно пропустить)"),
        ("PSU", "Выберите блок питания"),
        ("Storage", "Выберите накопитель (можно пропустить)"),
    ]

    selected = {}
    for category, prompt in categories:
        item = choose_component(components, category, prompt)
        if item is not None:
            selected[category] = item["id"]

    if not selected:
        print("Сборка не создана: не выбрано ни одного компонента.")
        return

    name = read_nonempty("Название сборки: ")
    build = {
        "id": max((item.get("id", 0) for item in builds), default=0) + 1,
        "name": name,
        "components": selected,
    }
    builds.append(build)
    print(f"Сборка «{name}» сохранена. ID сборки: {build['id']}")


def show_builds(builds, components):
    if not builds:
        print("\nСохранённых сборок пока нет.")
        return

    for build in builds:
        print(f"\nСборка №{build.get('id')}: {build.get('name')}")
        total = 0
        for category, component_id in build.get("components", {}).items():
            item = next((x for x in components if x.get("id") == component_id), None)
            if item:
                print(f"  {CATEGORY_FIELDS[category]['title']}: {item['name']} — {item['price']:.2f}")
                total += item.get("price", 0)
            else:
                print(f"  {CATEGORY_FIELDS.get(category, {}).get('title', category)}: компонент удалён из каталога")
        print(f"  Общая стоимость: {total:.2f}")


def get_build_by_id(builds):
    if not builds:
        print("Сохранённых сборок нет.")
        return None
    for build in builds:
        print(f"{build['id']}. {build['name']}")
    build_id = read_number("Введите ID сборки: ", int, 1)
    return next((item for item in builds if item.get("id") == build_id), None)
