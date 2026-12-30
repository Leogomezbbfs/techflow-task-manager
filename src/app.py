"""Aplicação web Flask e definição das rotas CRUD do quadro Kanban TechFlow."""
import os
from flask import Flask, flash, redirect, render_template, request, url_for
from src.database import (
    create_task,
    delete_task,
    init_db,
    list_tasks,
    update_task,
    update_task_status,
)


def create_app(db_path="techflow.db"):
    """Inicializa a instância da aplicação Flask, o banco SQLite e registra as rotas HTTP."""
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "techflow-dev-secret-key")
    app.config["DB_PATH"] = db_path

    init_db(app.config["DB_PATH"])

    @app.route("/", methods=["GET"])
    def index():
        """Renderiza o quadro Kanban principal com filtro de prioridade e contadores por coluna."""
        selected_priority = request.args.get("priority", "Todas")
        tasks = list_tasks(app.config["DB_PATH"], priority_filter=selected_priority)
        counts = {
            "A Fazer": sum(1 for t in tasks if t["status"] == "A Fazer"),
            "Em Andamento": sum(1 for t in tasks if t["status"] == "Em Andamento"),
            "Concluída": sum(1 for t in tasks if t["status"] == "Concluída"),
        }
        return render_template(
            "index.html",
            tasks=tasks,
            selected_priority=selected_priority,
            counts=counts,
        )

    @app.route("/create", methods=["POST"])
    def add_task():
        """Processa o envio do formulário POST para cadastrar uma nova tarefa."""
        title = request.form.get("title", "")
        description = request.form.get("description", "")
        priority = request.form.get("priority", "Média")

        try:
            create_task(title, description, priority, app.config["DB_PATH"])
            flash("Tarefa criada com sucesso!", "success")
        except ValueError as err:
            flash(str(err), "error")

        return redirect(url_for("index"))

    @app.route("/tasks/<int:task_id>/status", methods=["POST"])
    def change_status(task_id):
        """Move uma tarefa entre as colunas 'A Fazer', 'Em Andamento' e 'Concluída'."""
        new_status = request.form.get("status", "")
        try:
            if update_task_status(task_id, new_status, app.config["DB_PATH"]):
                flash("Status da tarefa atualizado com sucesso!", "success")
        except ValueError as err:
            flash(str(err), "error")

        return redirect(url_for("index"))

    @app.route("/tasks/<int:task_id>/edit", methods=["POST"])
    def edit_task(task_id):
        """Salva as alterações de título, descrição e prioridade de uma tarefa existente."""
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
        """Exclui permanentemente uma tarefa do banco de dados a partir do seu ID."""
        if delete_task(task_id, app.config["DB_PATH"]):
            flash("Tarefa excluída com sucesso!", "success")
        else:
            flash("Tarefa não encontrada.", "error")

        return redirect(url_for("index"))
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
