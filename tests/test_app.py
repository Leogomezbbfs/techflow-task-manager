"""Suíte de testes automatizados (unitários e de integração) com Pytest."""

import pytest
from src.app import create_app
from src.database import create_task, init_db, list_tasks, update_task_status


@pytest.fixture
def client(tmp_path):
    """Cria um cliente de teste Flask isolado com um banco SQLite temporário."""
    db_file = tmp_path / "test_techflow.db"
    app = create_app(db_path=str(db_file))
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client, str(db_file)


def test_index_loads_and_creates_task(client):
    """Verifica se a página inicial carrega e se o cadastro de tarefa persiste no banco."""
    test_client, db_path = client

    response = test_client.get("/")
    assert response.status_code == 200
    assert b"TechFlow Solutions" in response.data

    post_resp = test_client.post(
        "/create",
        data={"title": "Configurar Pipeline CI", "description": "GitHub Actions", "priority": "Alta"},
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"Tarefa criada com sucesso!" in post_resp.data

    tasks = list_tasks(db_path)
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Configurar Pipeline CI"
    assert tasks[0]["priority"] == "Alta"


def test_create_task_rejects_empty_title(client):
    """Garante que tarefas com título vazio ou apenas espaços sejam rejeitadas."""
    test_client, db_path = client

    response = test_client.post(
        "/create",
        data={"title": "   ", "description": "Inválida", "priority": "Baixa"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "O título da tarefa é obrigatório.".encode("utf-8") in response.data
    assert list_tasks(db_path) == []


def test_update_status_edit_and_delete_task(client):
    """Testa o fluxo completo de movimentação no Kanban, edição de dados e exclusão."""
    test_client, db_path = client
    task_id = create_task("Tarefa Inicial", "Desc", "Média", db_path=db_path)

    # 1. Mover status no Kanban
    status_resp = test_client.post(
        f"/tasks/{task_id}/status",
        data={"status": "Em Andamento"},
        follow_redirects=True,
    )
    assert status_resp.status_code == 200
    assert list_tasks(db_path)[0]["status"] == "Em Andamento"

    # 2. Editar título e prioridade
    edit_resp = test_client.post(
        f"/tasks/{task_id}/edit",
        data={"title": "Tarefa Atualizada", "description": "Nova desc", "priority": "Alta"},
        follow_redirects=True,
    )
    assert edit_resp.status_code == 200
    updated = list_tasks(db_path)[0]
    assert updated["title"] == "Tarefa Atualizada"
    assert updated["priority"] == "Alta"

    # 3. Excluir tarefa
    del_resp = test_client.post(f"/tasks/{task_id}/delete", follow_redirects=True)
    assert del_resp.status_code == 200
    assert list_tasks(db_path) == []


def test_invalid_status_raises_value_error(tmp_path):
    """Valida se a camada de banco bloqueia status inválidos fora do padrão Kanban."""
    db_file = str(tmp_path / "unit_test.db")
    init_db(db_file)
    task_id = create_task("Teste Unitário", "", "Baixa", db_path=db_file)

    with pytest.raises(ValueError):
        update_task_status(task_id, "Status Inexistente", db_path=db_file)


def test_filter_by_priority_and_column_counter(client):
    """Valida a mudança de escopo: filtro por prioridade e exibição de contadores por coluna."""
    test_client, db_path = client
    create_task("Tarefa Urgente", "Desc 1", "Alta", db_path=db_path)
    create_task("Tarefa Rotina", "Desc 2", "Baixa", db_path=db_path)

    response = test_client.get("/?priority=Alta")
    assert response.status_code == 200
    assert b"Tarefa Urgente" in response.data
    assert b"Tarefa Rotina" not in response.data
    assert b"A Fazer (1)" in response.data
