import pytest


@pytest.fixture
def sample_session_id():
    return "test-session-123"


@pytest.fixture
def sample_question():
    return "Qual é o objetivo principal do projeto?"
