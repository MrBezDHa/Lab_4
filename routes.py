from flask import Blueprint, jsonify, request

from models import (
    ALL_FIELDS, find_student, get_stats, load_students,
    next_id, save_students, sort_students, validate_payload,
)

api = Blueprint("api", __name__, url_prefix="/api")

@api.route("/students", methods=["GET"])
def get_students():
    """Список студентов с сортировкой по любому полю.
    ---
    tags:
      - students
    parameters:
      - name: sort_by
        in: query
        type: string
        enum: [id, full_name, discipline, teacher, semester, grade, age]
        required: false
        description: Поле для сортировки
      - name: order
        in: query
        type: string
        enum: [asc, desc]
        default: asc
        required: false
        description: Направление сортировки
    responses:
      200:
        description: Список записей
      400:
        description: Неверное поле сортировки
    """
    students = load_students()
    sort_by = request.args.get("sort_by")
    order = request.args.get("order", "asc")

    result, error = sort_students(students, sort_by, order)
    if error:
        return jsonify({"error": error}), 400
    return jsonify(result)

@api.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    """Получить одну запись по id.
    ---
    tags:
      - students
    parameters:
      - name: student_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Найденная запись
      404:
        description: Запись не найдена
    """
    student = find_student(load_students(), student_id)
    if student is None:
        return jsonify({"error": f"Студент с id={student_id} не найден"}), 404
    return jsonify(student)

@api.route("/students/stats", methods=["GET"])
def get_students_stats():
    """Статистика (min, max, среднее) по числовым полям.
    ---
    tags:
      - students
    responses:
      200:
        description: Статистика по полям semester, grade, age
    """
    return jsonify(get_stats(load_students()))

@api.route("/students", methods=["POST"])
def add_student():
    """Добавить новую запись.
    ---
    tags:
      - students
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required: [full_name, discipline, teacher, semester, grade, age]
          properties:
            full_name: {type: string, example: "Иванов Иван Иванович"}
            discipline: {type: string, example: "Разработка Веб-сервисов"}
            teacher: {type: string, example: "Суханов А.Я."}
            semester: {type: integer, example: 3}
            grade: {type: integer, example: 5}
            age: {type: integer, example: 20}
    responses:
      201:
        description: Созданная запись
      400:
        description: Ошибка валидации
    """
    clean, error = validate_payload(request.get_json(silent=True), partial=False)
    if error:
        return jsonify({"error": error}), 400

    students = load_students()
    student = {"id": next_id(students), **clean}
    students.append(student)
    save_students(students)
    return jsonify(student), 201

@api.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    """Обновить запись по id (достаточно передать изменяемые поля).
    ---
    tags:
      - students
    parameters:
      - name: student_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            full_name: {type: string}
            discipline: {type: string}
            teacher: {type: string}
            semester: {type: integer}
            grade: {type: integer}
            age: {type: integer}
    responses:
      200:
        description: Обновлённая запись
      400:
        description: Ошибка валидации
      404:
        description: Запись не найдена
    """
    students = load_students()
    student = find_student(students, student_id)
    if student is None:
        return jsonify({"error": f"Студент с id={student_id} не найден"}), 404

    clean, error = validate_payload(request.get_json(silent=True), partial=True)
    if error:
        return jsonify({"error": error}), 400

    student.update(clean)
    save_students(students)
    return jsonify(student)

@api.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    """Удалить запись по id.
    ---
    tags:
      - students
    parameters:
      - name: student_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Запись удалена
      404:
        description: Запись не найдена
    """
    students = load_students()
    student = find_student(students, student_id)
    if student is None:
        return jsonify({"error": f"Студент с id={student_id} не найден"}), 404

    students.remove(student)
    save_students(students)
    return jsonify({"deleted": student})
