import pytest
from entity_category_rules import load_default_rules, check_entity_category


def test_individual_image_processing_allowed():
    result = check_entity_category('individual', 'tools_image_processing')
    assert result['allowed'] is True
    assert result['requires_qualification'] is False


def test_individual_ai_image_generation_blocked():
    result = check_entity_category('individual', 'ai_image_generation')
    assert result['allowed'] is False
    assert result['requires_qualification'] is False


def test_enterprise_ai_image_generation_allowed():
    result = check_entity_category('enterprise', 'ai_image_generation')
    assert result['allowed'] is True


def test_individual_ecommerce_blocked():
    result = check_entity_category('individual', 'e_commerce')
    assert result['allowed'] is False


def test_enterprise_social_allowed():
    result = check_entity_category('enterprise', 'social')
    assert result['allowed'] is True


def test_education_allowed_indi():
    result = check_entity_category('individual', 'education')
    assert result['allowed'] is True


def test_health_enterprise_req_qualification():
    result = check_entity_category('enterprise', 'health')
    assert result['allowed'] is True
    assert result['requires_qualification'] is True


def test_unknown_category_blocked():
    result = check_entity_category('individual', 'tools_unknown')
    assert result['allowed'] is False


def test_unknown_entity_blocked():
    result = check_entity_category('alien', 'tools_image_processing')
    assert result['allowed'] is False


def test_empty_inputs_blocked():
    res1 = check_entity_category('', 'tools_image_processing')
    assert res1['allowed'] is False
    res2 = check_entity_category('individual', '')
    assert res2['allowed'] is False
    res3 = check_entity_category(None, None)
    assert res3['allowed'] is False


def test_case_whitespace_handling():
    result = check_entity_category(' Individual ', ' AI_QA ')
    assert result['allowed'] is False
    assert result['entity_type'] == 'individual'
    assert result['category'] == 'ai_qa'


def test_custom_rules_override():
    custom_rules = {
        "individual": {
            "ai_image_generation": {
                "allowed": True,
                "requires_qualification": False
            }
        }
    }
    result = check_entity_category('individual', 'ai_image_generation', rules=custom_rules)
    assert result['allowed'] is True


def test_check_returns_expected_keys():
    result = check_entity_category('individual', 'tools_image_processing')
    assert set(result.keys()) == {'allowed', 'entity_type', 'category', 'requires_qualification', 'reasons', 'suggestion'}
