def _find_component(build, components, category):
    component_id = build.get("components", {}).get(category)
    if component_id is None:
        return None

    for item in components:
        if item.get("id") == component_id:
            return item
    return None


def _normalize(value):
    return str(value or "").strip().upper()


def _normalize_interfaces(value):
    if isinstance(value, str):
        values = value.split(",")
    elif isinstance(value, list):
        values = value
    else:
        values = []

    return [_normalize(item) for item in values if _normalize(item)]


def check_compatibility(build, components):
    cpu = _find_component(build, components, "CPU")
    motherboard = _find_component(build, components, "Motherboard")
    ram = _find_component(build, components, "RAM")
    storage = _find_component(build, components, "Storage")

    results = []

    if not cpu or not motherboard:
        results.append((
            "Процессор и материнская плата",
            None,
            "Для проверки выберите процессор и материнскую плату."
        ))
    else:
        cpu_socket = _normalize(cpu.get("socket"))
        board_socket = _normalize(motherboard.get("socket"))

        if not cpu_socket or not board_socket:
            results.append((
                "Процессор и материнская плата",
                None,
                "Не указаны данные о сокете одного из компонентов."
            ))
        elif cpu_socket == board_socket:
            results.append((
                "Процессор и материнская плата",
                True,
                f"Сокет {cpu_socket} совпадает."
            ))
        else:
            results.append((
                "Процессор и материнская плата",
                False,
                f"Сокеты не совпадают: {cpu_socket} и {board_socket}."
            ))

    if not ram or not motherboard:
        results.append((
            "Оперативная память",
            None,
            "Для проверки выберите оперативную память и материнскую плату."
        ))
    else:
        ram_type = _normalize(ram.get("ram_type"))
        board_ram_type = _normalize(motherboard.get("ram_type"))

        if not ram_type or not board_ram_type:
            results.append((
                "Оперативная память",
                None,
                "Не указан тип оперативной памяти."
            ))
        elif ram_type == board_ram_type:
            results.append((
                "Оперативная память",
                True,
                f"Тип памяти {ram_type} совпадает."
            ))
        else:
            results.append((
                "Оперативная память",
                False,
                f"Типы памяти не совпадают: {ram_type} и {board_ram_type}."
            ))

    if not storage or not motherboard:
        results.append((
            "Накопитель",
            None,
            "Для проверки выберите накопитель и материнскую плату."
        ))
    else:
        storage_interface = _normalize(storage.get("interface"))
        supported_interfaces = _normalize_interfaces(
            motherboard.get("storage_interfaces", [])
        )

        if not storage_interface or not supported_interfaces:
            results.append((
                "Накопитель",
                None,
                "Не указан интерфейс накопителя или список поддерживаемых интерфейсов."
            ))
        elif storage_interface in supported_interfaces:
            results.append((
                "Накопитель",
                True,
                f"Интерфейс {storage_interface} поддерживается материнской платой."
            ))
        else:
            results.append((
                "Накопитель",
                False,
                f"Интерфейс {storage_interface} не поддерживается. "
                f"Доступные интерфейсы: {', '.join(supported_interfaces)}."
            ))

    return results


def print_compatibility_report(build, components):
    print(f"\nПРОВЕРКА СОВМЕСТИМОСТИ СБОРКИ «{build.get('name', '')}»")
    print("-" * 70)

    results = check_compatibility(build, components)

    for title, status, message in results:
        if status is True:
            label = "СОВМЕСТИМО"
        elif status is False:
            label = "ПРОБЛЕМА"
        else:
            label = "НЕ ПРОВЕРЕНО"

        print(f"[{label}] {title}")
        print(f"  {message}")

    checked = [status for _, status, _ in results if status is not None]
    if checked and all(status is True for status in checked) and len(checked) == 3:
        print("\nВсе три проверки пройдены.")
    elif any(status is False for status in checked):
        print("\nОбнаружены несоответствия. Проверьте выбранные комплектующие.")
    else:
        print("\nДля полной проверки выберите все необходимые комплектующие.")

    print("Важно: проверка учебная и не гарантирует полную совместимость ПК.")
