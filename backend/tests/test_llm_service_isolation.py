from unittest.mock import call, patch

import pytest

from app.services.company_researcher import get_company_researcher
from app.services.job_parser import get_job_parser


COLLIDING_KEY_A = "sk-ant-collision-user-a"
COLLIDING_KEY_B = "sk-ant-collision-user-b"


@pytest.mark.unit
def test_job_parser_does_not_share_clients_for_colliding_key_prefixes():
    parser_a = object()
    parser_b = object()

    with patch(
        "app.services.job_parser.JobParserService",
        side_effect=[parser_a, parser_b],
    ) as service:
        assert get_job_parser("anthropic", COLLIDING_KEY_A) is parser_a
        assert get_job_parser("anthropic", COLLIDING_KEY_B) is parser_b

    assert COLLIDING_KEY_A[:8] == COLLIDING_KEY_B[:8]
    assert service.call_args_list == [
        call(provider="anthropic", api_key=COLLIDING_KEY_A),
        call(provider="anthropic", api_key=COLLIDING_KEY_B),
    ]


@pytest.mark.unit
def test_company_researcher_does_not_share_clients_for_colliding_key_prefixes():
    researcher_a = object()
    researcher_b = object()

    with patch(
        "app.services.company_researcher.CompanyResearchService",
        side_effect=[researcher_a, researcher_b],
    ) as service:
        assert get_company_researcher("anthropic", COLLIDING_KEY_A) is researcher_a
        assert get_company_researcher("anthropic", COLLIDING_KEY_B) is researcher_b

    assert COLLIDING_KEY_A[:8] == COLLIDING_KEY_B[:8]
    assert service.call_args_list == [
        call(provider="anthropic", api_key=COLLIDING_KEY_A),
        call(provider="anthropic", api_key=COLLIDING_KEY_B),
    ]


@pytest.mark.unit
@pytest.mark.parametrize("factory", [get_job_parser, get_company_researcher])
def test_llm_service_factories_still_require_api_keys(factory):
    with pytest.raises(ValueError, match="API key required for anthropic"):
        factory(provider="anthropic", api_key=None)
