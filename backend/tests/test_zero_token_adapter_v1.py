from __future__ import annotations

from scripts.tools.validate_zero_token_adapter_v1 import build_contract


def test_zero_token_adapter_contract_has_required_shape() -> None:
    contract = build_contract()
    assert contract['schema'] == 'zero_token_adapter_contract_v1'
    assert contract['status'] == 'PASS'
    assert contract['provider_adapter_id'] == 'openclaw-zero-token'
    assert contract['integration_mode'] == 'provider_adapter'
    assert contract['fallback_receipt']['status'] == 'READY'
    assert contract['fallback_receipt']['target_provider'] == 'system_configured_llm_provider'
    assert 'prompt_review' in contract['priority_nodes']
    assert contract['schema_compliance_status'] == 'PASS'
