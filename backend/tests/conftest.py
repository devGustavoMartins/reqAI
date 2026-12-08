import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.session import Base
from app.main import app
from app.api import routes
from app.services import execution
import app.main as main

@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine('sqlite:///' + str(tmp_path / 'test.db'), connect_args={'check_same_thread': False})
    factory = sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(main, 'engine', engine)
    for module in [main, routes, execution]:
        monkeypatch.setattr(module, 'Session', factory)
    monkeypatch.setattr(routes, 'supervise', lambda id: None)
    with TestClient(app) as c:
        yield c
    engine.dispose()

@pytest.fixture
def payload():
    return {'project_name': 'Clínica', 'description': 'Pacientes podem agendar consultas na clínica.'}

@pytest.fixture
def result():
    return {'interpretation': {'summary': 'Agendamento clínico', 'needs': [{'id': 'N001', 'description': 'Agendar consultas', 'source_quote': 'Pacientes podem agendar consultas'}], 'ambiguities': ['Disponibilidade indefinida'], 'questions': ['Como verificar disponibilidade?'], 'contradictions': []},
            'specification': {'requirements': [{'id': 'RF001', 'title': 'Agendar', 'description': 'O sistema deve permitir agendar consultas.', 'type': 'funcional', 'priority': 'alta', 'source_ids': ['N001'], 'status': 'pendente_validacao', 'clarification_dependencies': ['Disponibilidade']}]},
            'quality': {'criteria': [{'id': 'CA001', 'requirement_id': 'RF001', 'description': 'Registrar solicitação de agendamento.'}], 'test_cases': [{'id': 'CT001', 'requirement_id': 'RF001', 'given': 'paciente solicita consulta', 'when': 'envia solicitação', 'then': 'solicitação registrada'}], 'untestable_requirement_ids': [], 'inconsistencies': []}}
