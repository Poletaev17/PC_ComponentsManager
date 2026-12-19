import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
COMPONENTS_FILE = DATA_DIR / "components.json"
BUILDS_FILE = DATA_DIR / "builds.json"


def load_json(path, default):
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return default
    except json.JSONDecodeError:
        print(f"Предупреждение: файл {path.name} повреждён. Используются пустые данные.")
        return default
    except OSError as error:
        print(f"Ошибка чтения {path.name}: {error}")
        return default


def save_json(path, data):
    try:
        DATA_DIR.mkdir(exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        return True
    except OSError as error:
        print(f"Не удалось сохранить {path.name}: {error}")
        return False


def load_components():
    return load_json(COMPONENTS_FILE, [])


def save_components(components):
    return save_json(COMPONENTS_FILE, components)


def load_builds():
    return load_json(BUILDS_FILE, [])


def save_builds(builds):
    return save_json(BUILDS_FILE, builds)
