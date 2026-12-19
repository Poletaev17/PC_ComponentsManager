from pathlib import Path
from components import CATEGORY_FIELDS


def calculate_build_price(build, components):
    total = 0
    for component_id in build.get("components", {}).values():
        item = next((x for x in components if x.get("id") == component_id), None)
        if item:
            total += float(item.get("price", 0))
    return total


def get_statistics(components, builds):
    category_counts = {}
    for item in components:
        category = item.get("category", "Не указана")
        category_counts[category] = category_counts.get(category, 0) + 1

    prices = [float(item.get("price", 0)) for item in components]
    return {
        "component_count": len(components),
        "build_count": len(builds),
        "catalog_value": sum(prices),
        "average_price": sum(prices) / len(prices) if prices else 0,
        "cheapest": min(components, key=lambda x: float(x.get("price", 0))) if components else None,
        "most_expensive": max(components, key=lambda x: float(x.get("price", 0))) if components else None,
        "category_counts": category_counts,
        "build_prices": [(build.get("name", "Без названия"), calculate_build_price(build, components)) for build in builds],
    }


def print_statistics(components, builds):
    stats = get_statistics(components, builds)
    print("\nСТАТИСТИКА ПРОЕКТА")
    print("-" * 45)
    print(f"Комплектующих в каталоге: {stats['component_count']}")
    print(f"Сохранённых сборок: {stats['build_count']}")
    print(f"Суммарная стоимость каталога: {stats['catalog_value']:.2f}")
    print(f"Средняя цена комплектующего: {stats['average_price']:.2f}")
    print("\nКоличество по категориям:")
    if stats["category_counts"]:
        for category, count in sorted(stats["category_counts"].items()):
            title = CATEGORY_FIELDS.get(category, {}).get("title", category)
            print(f"  {title}: {count}")
    else:
        print("  Каталог пуст.")

    for label, key in (("Самое дешёвое", "cheapest"), ("Самое дорогое", "most_expensive")):
        item = stats[key]
        if item:
            print(f"{label}: {item.get('name')} — {float(item.get('price', 0)):.2f}")

    if stats["build_prices"]:
        print("\nСтоимость сборок:")
        for name, price in stats["build_prices"]:
            print(f"  {name}: {price:.2f}")


def export_report(components, builds, path="report.txt"):
    stats = get_statistics(components, builds)
    lines = [
        "ОТЧЁТ ПО УЧЁТУ КОМПЬЮТЕРНЫХ КОМПЛЕКТУЮЩИХ",
        "=" * 48,
        f"Количество комплектующих: {stats['component_count']}",
        f"Количество сборок: {stats['build_count']}",
        f"Суммарная стоимость каталога: {stats['catalog_value']:.2f}",
        f"Средняя цена комплектующего: {stats['average_price']:.2f}",
        "",
        "КОМПЛЕКТУЮЩИЕ",
        "-" * 48,
    ]
    for item in components:
        category = CATEGORY_FIELDS.get(item.get("category"), {}).get("title", item.get("category", ""))
        lines.append(
            f"ID {item.get('id')} | {category} | {item.get('name')} | "
            f"{item.get('manufacturer', '')} | {float(item.get('price', 0)):.2f}"
        )

    lines.extend(["", "СБОРКИ", "-" * 48])
    for build, (name, price) in zip(builds, stats["build_prices"]):
        lines.append(f"{build.get('id')}. {name} — {price:.2f}")

    output = Path(path)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output
