import pytest
from app.services.execution import integration_error

@pytest.mark.parametrize('status,fragment', [(401,'chave'),(403,'permissão'),(404,'Modelo indisponível'),(429,'Limite de uso')])
def test_provider_error_classification(status, fragment):
    error = RuntimeError('secret-provider-payload')
    error.status_code = status
    message = integration_error(error)
    assert fragment in message
    assert 'secret-provider-payload' not in message
