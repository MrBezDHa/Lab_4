import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")

NUMERIC_FIELDS = ["semester", "grade", "age"]
STRING_FIELDS = ["full_name", "discipline", "teacher"]
ALL_FIELDS = ["id"] + STRING_FIELDS + NUMERIC_FIELDS


def load_students():
    """Загружает список студентов.

    Файла нет   — создаёт пустое хранилище (первый запуск);
    файл пустой — возвращает пустой список;
    файл с данными — обычная загрузка.
    """
    if not os.path.exists(DATA_FILE):
        save_students([])
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            return []
        return json.loads(content)


def save_students(students):
    """Сохраняет список студентов в JSON-файл."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(students, f, ensure_ascii=False, indent=2)


def next_id(students):
    """Возвращает следующий свободный id"""
    return max((s["id"] for s in students), default=0) + 1


def find_student(students, students_id):
    """Ищет студента по id"""
    return next((s for s in students if s["id"] == students_id), None)


def validate_payload(payload, partial=False):
    """Проверяет данные из запроса.

    partial=False — все поля (кроме id) обязательны (POST);
    partial=True  — достаточно хотя бы одного известного поля (PUT).
    Возвращает (clean_data, error_message).
    """
    if not isinstance(payload, dict):
        return None, "Тело запроса должно быть JSON-объектом"

    required = STRING_FIELDS + NUMERIC_FIELDS
    if partial and not any(field in payload for field in required):
        return None, "Не передано ни одного известного поля"

    clean = {}
    for field in STRING_FIELDS:
        if field in payload:
            if not isinstance(payload[field], str) or not payload[field].strip():
                return None, f"Поле '{field}' должно быть непустой строкой"
            clean[field] = payload[field].strip()
        elif not partial:
            return None, f"Отсутствует обязательное поле '{field}'"

    limits = {"semester": (1, 12), "grade": (2, 5), "age": (15, 100)}
    for field in NUMERIC_FIELDS:
        if field in payload:
            value = payload[field]
            if isinstance(value, bool) or not isinstance(value, int):
                return None, f"Поле '{field}' должно быть целым числом"
            low, high = limits[field]
            if not low <= value <= high:
                return None, f"Поле '{field}' должно быть в диапазоне {low}..{high}"
            clean[field] = value
        elif not partial:
            return None, f"Отсутствует обязательное поле '{field}'"

    return clean, None


def sort_students(students, sort_by, order):
    """Сортирует записи по любому полю. Возвращает (результат, ошибка)."""
    if sort_by is None:
        return students, None
    if sort_by not in ALL_FIELDS:
        return None, f"Сортировка возможна только по полям: {', '.join(ALL_FIELDS)}"
    reverse = order == "desc"
    return sorted(students, key=lambda s: s[sort_by], reverse=reverse), None


def get_stats(students):
    """Считает min, max и среднее по всем числовым полям."""
    stats = {}
    for field in NUMERIC_FIELDS:
        values = [s[field] for s in students]
        if values:
            stats[field] = {
                "min": min(values),
                "max": max(values),
                "avg": round(sum(values) / len(values), 2),
            }
        else:
            stats[field] = {"min": None, "max": None, "avg": None}
    return stats

