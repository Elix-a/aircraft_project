from .airplane import Aeroplane
from .api import AeroplanesApi
from .file_manager import JsonFileManager


def sort_aeroplanes_by_altitude(aeroplanes: list) -> list:
    """Сортировка по высоте (по убыванию)."""
    return sorted(aeroplanes, key=lambda a: a.baro_altitude, reverse=True)


def get_top_aeroplanes(aeroplanes: list, n: int) -> list:
    """Возвращает топ N самолётов по высоте."""
    sorted_aeroplanes = sort_aeroplanes_by_altitude(aeroplanes)
    return sorted_aeroplanes[:n]


def filter_aeroplanes_by_country(aeroplanes: list, countries: list) -> list:
    """Фильтрует по странам регистрации."""
    countries_set = {c.lower() for c in countries}
    return [a for a in aeroplanes if a.origin_country.lower() in countries_set]


def get_aeroplanes_by_altitude_range(aeroplanes: list, altitude_range: str) -> list:
    """Фильтрует по диапазону высот (пример: '1000-5000')."""
    try:
        low, high = map(float, altitude_range.replace(" ", "").split("-"))
    except ValueError:
        raise ValueError("Некорректный формат диапазона высот")
    return [a for a in aeroplanes if low <= a.baro_altitude <= high]


def print_aeroplanes(aeroplanes: list) -> None:
    """Выводит список самолётов в читаемом виде."""
    if not aeroplanes:
        print("Нет самолётов для отображения.")
        return
    for aeroplane in aeroplanes:
        print(aeroplane)


def user_interaction() -> None:
    """Основная функция взаимодействия с пользователем."""
    api = AeroplanesApi()
    json_saver = JsonFileManager()
    while True:
        country = input("Введите название страны (или 'quit' для выхода): ").strip()
        if country.lower() == "quit":
            break
        try:
            raw_data = api.get_aeroplanes(country)
            aeroplanes = Aeroplane.cast_to_object_list(raw_data)
            print(f"Получено самолётов: {len(aeroplanes)}")

            for aero in aeroplanes:
                try:
                    json_saver.add_aeroplane(aero)
                except ValueError as e:
                    print(f"Ошибка сохранения {aero.callsign}: {e}")

            top_n = int(input("Сколько самолётов показать в топе по высоте? "))
            top = get_top_aeroplanes(aeroplanes, top_n)
            print("\nТоп самолётов по высоте:")
            print_aeroplanes(top)

            country_filter = input(
                "Введите страны регистрации для фильтра (через пробел, или Enter чтобы пропустить): "
            )
            if country_filter:
                countries = country_filter.split()
                filtered = filter_aeroplanes_by_country(aeroplanes, countries)
                print("\nОтфильтрованные самолёты:")
                print_aeroplanes(filtered)

        except Exception as e:
            print(f"Произошла ошибка: {e}")


if __name__ == "__main__":
    user_interaction()
