import os
from flask import Flask, flash, redirect, render_template, request, session, url_for
from src.database import (
    create_task,
    delete_task,
    init_db,
    list_tasks,
    update_task,
    update_task_status,
)
def create_app(db_path="techflow.db"):
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "techflow-dev-secret-key")
    app.config["DB_PATH"] = db_path

    init_db(app.config["DB_PATH"])

    @app.route("/", methods=["GET"])
    def index():
        tasks = list_tasks(app.config["DB_PATH"])
        return render_template("index.html", tasks=tasks)

    @app.route("/create", methods=["POST"])
    def add_task():
        title = request.form.get("title","")
        description = request.form.get("description","")
        priority = request.form.get("priority","Média")

        try:
            create_task(title, description, priority, app.config["DB_PATH"])
            flash("Tarefa criada com sucesso!", "success")
        except ValueError as err:
            flash(str(err), "error")

        return redirect(url_for("index"))

    @app.route("/tasks/<int:task_id>/status", methods=["POST"])
    def change_status(task_id):
        new_status = request.form.get("status", "")
        try:
            if update_task_status(task_id, new_status, app.config["DB_PATH"]):
                flash("Status da tarefa atualizado com sucesso!", "success")
        except ValueError as err:
            flash(str(err), "error")

        return redirect(url_for("index"))

    @app.route("/tasks/<int:task_id>/edit", methods=["POST"])
    def edit_task(task_id):
        title = request.form.get("title", "")
        description = request.form.get("description", "")
        priority = request.form.get("priority", "Média")

        try:
            if update_task(task_id, title, description, priority, app.config["DB_PATH"]):
                flash("Tarefa atualizada com sucesso!", "success")
            else:
                flash("Tarefa não encontrada.", "error")
        except ValueError as err:
            flash(str(err), "error")

        return redirect(url_for("index"))
    @app.route("/tasks/<int:task_id>/delete", methods=["POST"])
    def remove_task(task_id):
        if delete_task(task_id, app.config["DB_PATH"]):
            flash("Tarefa excluída com sucesso!", "success")
        else:
            flash("Tarefa não encontrada.", "error")

        return redirect(url_for("index"))
    return app
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
