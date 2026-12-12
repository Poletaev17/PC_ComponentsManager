from components import add_component, show_components, create_build, show_builds
from storage import load_data

def print_menu():
    print("\n===== УЧЁТ КОМПЬЮТЕРНЫХ КОМПЛЕКТУЮЩИХ =====")
    print("1. Добавить комплектующую")
    print("2. Показать каталог")
    print("3. Создать сборку компьютера")
    print("4. Показать сохранённые сборки")
    print("0. Выход")

def main():
    components = load_data("data/components.json")
    builds = load_data("data/builds.json")

    while True:
        print_menu()
        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            add_component(components)
        elif choice == "2":
            show_components(components)
        elif choice == "3":
            create_build(components, builds)
        elif choice == "4":
            show_builds(builds)
        elif choice == "0":
            print("Работа программы завершена.")
            break
        else:
            print("Ошибка: выберите пункт из меню.")

if __name__ == "__main__":
    main()
