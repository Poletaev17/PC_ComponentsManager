from components import CATEGORY_FIELDS


def check_compatibility(build, components):
    selected = {}
    for category, component_id in build.get("components", {}).items():
        component = next(
            (item for item in components if item.get("id") == component_id),
            None
        )
        if component:
            selected[category] = component

    results = []

    cpu = selected.get("CPU")
    motherboard = selected.get("Motherboard")
    ram = selected.get("RAM")
    gpu = selected.get("GPU")
    psu = selected.get("PSU")
    storage = selected.get("Storage")

    if cpu and motherboard:
        if cpu.get("socket", "").upper() == motherboard.get("socket", "").upper():
            results.append(("Процессор и материнская плата", True, "Сокеты совпадают."))
        else:
            results.append((
                "Процессор и материнская плата", False,
                f"Сокеты не совпадают: {cpu.get('socket')} и {motherboard.get('socket')}."
            ))
    else:
        results.append(("Процессор и материнская плата", None, "Для проверки нужны оба компонента."))

    if ram and motherboard:
        if ram.get("ram_type", "").upper() == motherboard.get("ram_type", "").upper():
            results.append(("Оперативная память", True, "Тип памяти совпадает."))
        else:
            results.append((
                "Оперативная память", False,
                f"Типы памяти не совпадают: {ram.get('ram_type')} и {motherboard.get('ram_type')}."
            ))
    else:
        results.append(("Оперативная память", None, "Для проверки нужны память и материнская плата."))

    if storage and motherboard:
        supported = motherboard.get("storage_interfaces", [])
        if isinstance(supported, str):
            supported = [part.strip().upper() for part in supported.split(",")]
        supported = [str(value).upper() for value in supported]
        interface = storage.get("interface", "").upper()
        if interface in supported:
            results.append(("Накопитель", True, f"Интерфейс {interface} указан среди поддерживаемых."))
        else:
            results.append((
                "Накопитель", False,
                f"Интерфейс {interface} не найден среди поддерживаемых: {', '.join(supported) or 'не указаны'}."
            ))
    else:
        results.append(("Накопитель", None, "Для проверки нужны накопитель и материнская плата."))

    if gpu and motherboard:
        # В рамках учебной модели предполагается, что материнская плата имеет PCIe x16,
        # если пользователь указал это в характеристике интерфейса видеокарты.
        if gpu.get("interface", "").upper().startswith("PCIE"):
            results.append((
                "Видеокарта", None,
                "Интерфейс видеокарты PCIe. Физическую совместимость слота и корпуса нужно проверить отдельно."
            ))
        else:
            results.append((
                "Видеокарта", None,
                "Интерфейс подключения указан, но автоматическая проверка этого параметра не реализована."
            ))
    elif gpu:
        results.append(("Видеокарта", None, "Для проверки нужен выбранный процессор/плата; также проверьте корпус и длину карты вручную."))

    if psu:
        if gpu:
            required = gpu.get("recommended_psu_w", 0)
            reason = "использована рекомендованная мощность блока питания для видеокарты"
        else:
            cpu_tdp = cpu.get("tdp_w", 0) if cpu else 0
            required = (cpu_tdp + 150) * 1.2
            reason = "ориентировочная оценка по TDP процессора с запасом"
        if required <= 0:
            results.append(("Блок питания", None, "Недостаточно данных для оценки мощности."))
        elif psu.get("power_w", 0) >= required:
            results.append((
                "Блок питания", True,
                f"Мощность {psu.get('power_w')} Вт достаточна по выбранному ориентиру ({required:.0f} Вт; {reason})."
            ))
        else:
            results.append((
                "Блок питания", False,
                f"Мощность {psu.get('power_w')} Вт ниже ориентира {required:.0f} Вт ({reason})."
            ))
    else:
        results.append(("Блок питания", None, "Блок питания не выбран."))

    return results


def print_compatibility_report(build, components):
    print(f"\nПРОВЕРКА СОВМЕСТИМОСТИ СБОРКИ «{build.get('name', '')}»")
    print("-" * 75)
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

    if all(status is True for _, status, _ in results if status is not None) and all(
        status is not None for _, status, _ in results
    ):
        print("\nВсе реализованные проверки пройдены.")
    else:
        print("\nЕсть проблемы или параметры, которые программа не смогла проверить.")
    print("\nВажно: это учебная проверка основных характеристик, а не гарантия полной совместимости.")
