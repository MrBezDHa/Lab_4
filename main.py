from flask import Flask, jsonify
from flasgger import Swagger
from routes import api

app = Flask(__name__)

Swagger(app, template={
    "info": {
        "title": "Лабораторная работа №4. Студенты и дисциплины",
        "description": "Web-сервис с API для учёта студентов, изучающих дисциплины в университете (вариант 1)",
        "version": "1.0",
    }
})

app.register_blueprint(api)

@app.errorhandler(404)
def not_found(_):
    return jsonify({"error" : "Такого адреса не существует"}), 404

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

# /api/students          вся коллекция (все студенты)
# /api/students/3        конкретная запись (id=3)
# /api/students/stats    сводка по коллекции
# /apidocs               страница документации
