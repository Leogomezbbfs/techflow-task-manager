# TechFlow Solutions — Sistema de Gerenciamento de Tarefas Logísticas

Projeto desenvolvido para a disciplina de **Engenharia de Software** (Análise e Desenvolvimento de Sistemas — UniFECAF), aplicando práticas de levantamento de requisitos, modelagem UML, arquitetura modular, testes automatizados e integração contínua (CI).

## Escopo e Requisitos (Priorização MoSCoW)

### Requisitos Funcionais (RF)
* **RF01 [Must Have]:** Cadastrar novas tarefas logísticas com título, descrição, prioridade (`Baixa`, `Média`, `Alta`) e status inicial (`A Fazer`).
* **RF02 [Must Have]:** Listar todas as tarefas cadastradas ordenadas por prioridade e data de criação.
* **RF03 [Must Have]:** Atualizar o status de uma tarefa (`A Fazer` -> `Em Andamento` -> `Concluída`).
* **RF04 [Should Have]:** Editar título, descrição ou prioridade de uma tarefa existente.
* **RF05 [Could Have]:** Excluir tarefas canceladas ou concluídas.

### Requisitos Não Funcionais (RNF)
* **RNF01 [Must Have]:** Persistência local relacional utilizando SQLite3 sem dependência de servidores externos.
* **RNF02 [Must Have]:** Cobertura de testes unitários e de integração automatizados via PyTest.
* **RNF03 [Should Have]:** Pipeline de Integração Contínua (CI) executada a cada push/pull request via GitHub Actions.
* **RNF04 [Could Have]:** Interface web responsiva e intuitiva desenvolvida com HTML5, CSS3 e Jinja2.

## Estrutura do Repositório
* `src/` — Código-fonte da aplicação (camada de dados SQLite e rotas Flask) e templates HTML.
* `tests/` — Suíte de testes automatizados com `pytest`.
* `docs/` — Diagramas UML (Casos de Uso e Classes) e documentação técnica.
* `.github/workflows/` — Pipeline de CI/CD no GitHub Actions.

## Como Executar Localmente
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/app.py