from components import (
    list_components,
    add_component,
    delete_component,
    edit_component,
    search_components,
    compare_components,
    create_build,
    show_builds,
    get_build_by_id,
)
from compatibility import print_compatibility_report
from reports import print_statistics, export_report
from storage import (
    load_components,
    save_components,
    load_builds,
    save_builds,
)


def print_menu():
    print("\n" + "=" * 55)
    print(" СИСТЕМА УЧЁТА КОМПЬЮТЕРНЫХ КОМПЛЕКТУЮЩИХ")
    print("=" * 55)
    print("1. Просмотреть каталог комплектующих")
    print("2. Добавить комплектующее")
    print("3. Удалить комплектующее")
    print("4. Редактировать комплектующее")
    print("5. Найти комплектующие")
    print("6. Сравнить комплектующие")
    print("7. Создать сборку компьютера")
    print("8. Проверить совместимость сборки")
    print("9. Просмотреть сохранённые сборки")
    print("10. Показать статистику каталога и сборок")
    print("11. Сохранить текстовый отчёт в report.txt")
    print("0. Выход")
    print("=" * 55)


def main():
    components = load_components()
    builds = load_builds()

    print("Данные загружены.")
    print(f"Комплектующих в каталоге: {len(components)}")
    print(f"Сохранённых сборок: {len(builds)}")

    while True:
        print_menu()
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            list_components(components)

        elif choice == "2":
            add_component(components)
            save_components(components)

        elif choice == "3":
            delete_component(components)
            save_components(components)

        elif choice == "4":
            edit_component(components)
            save_components(components)

        elif choice == "5":
            search_components(components)

        elif choice == "6":
            compare_components(components)

        elif choice == "7":
            create_build(components, builds)
            save_builds(builds)

        elif choice == "8":
            build = get_build_by_id(builds)
            if build:
                print_compatibility_report(build, components)

        elif choice == "9":
            show_builds(builds, components)

        elif choice == "10":
            print_statistics(components, builds)

        elif choice == "11":
            try:
                path = export_report(components, builds)
                print(f"Отчёт сохранён: {path.resolve()}")
            except OSError as error:
                print(f"Не удалось сохранить отчёт: {error}")

        elif choice == "0":
            save_components(components)
            save_builds(builds)
            print("Данные сохранены. Работа программы завершена.")
            break

        else:
            print("Неизвестная команда. Выберите пункт от 0 до 11.")


if __name__ == "__main__":
    main()
