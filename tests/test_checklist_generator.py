from checklist_generator import generate_checklist, render_checklist_markdown


def create_ready_submission():
    return {
        "entity_type": "enterprise",
        "category": "tools_image_processing",
        "features": ["高级API调用"],
        "privacy_manifest": {
            "info_types": ["相册（仅写入）"],
            "purposes": ["保存生成的文件"],
            "contact": "admin@example.com",
            "change_notice": "应用内通知",
            "storage_period": "30 days"
        }
    }


def test_ready_submission():
    sub = create_ready_submission()
    res = generate_checklist(sub)
    assert res['verdict'] == 'ready'
    assert res['overall_ready'] is True
    check_names = [c['name'] for c in res['checks']]
    for name in ['entity_category', 'deep_synthesis', 'privacy_manifest']:
        assert name in check_names
        
    for c in res['checks']:
        assert c['passed'] is True


def test_individua_ai_image_blocked():
    sub = create_ready_submission()
    sub['entity_type'] = 'individual'
    sub['category'] = 'ai_image_generation'
    res = generate_checklist(sub)
    assert res['verdict'] == 'not_ready'
    assert res['overall_ready'] is False
    entity_check = [c for c in res['checks'] if c['name'] == 'entity_category'][0]
    assert entity_check['passed'] is False
    assert len(res['blockers']) >= 1


def test_deep_synthesis_blocked():
    sub = create_ready_submission()
    sub['entity_type'] = 'individual'
    sub['category'] = 'tools_image_processing'
    sub['features'] = ["AI生图"]
    res = generate_checklist(sub)
    assert res['verdict'] == 'not_ready'
    ds_check = [c for c in res['checks'] if c['name'] == 'deep_synthesis'][0]
    assert ds_check['passed'] is False


def test_enterprise_ai_ready():
    sub = create_ready_submission()
    sub['entity_type'] = 'enterprise'
    sub['category'] = 'ai_image_generation'
    sub['features'] = ["AI生图"]
    res = generate_checklist(sub)
    assert res['verdict'] == 'ready'
    assert res['overall_ready'] is True


def test_needs_review():
    sub = create_ready_submission()
    del sub['privacy_manifest']['contact']
    res = generate_checklist(sub)
    assert res['verdict'] == 'needs_review'
    assert res['overall_ready'] is False
    privacy_check = [c for c in res['checks'] if c['name'] == 'privacy_manifest'][0]
    assert privacy_check['passed'] is False
    entity_check = [c for c in res['checks'] if c['name'] == 'entity_category'][0]
    assert entity_check['passed'] is True


def test_empty_sub():
    res = generate_checklist({})
    assert res['verdict'] == 'not_ready'
    assert res['overall_ready'] is False


def test_check_order():
    sub = create_ready_submission()
    res = generate_checklist(sub)
    check_names = [c['name'] for c in res['checks']]
    expected = ['entity_category', 'deep_synthesis', 'privacy_manifest']
    assert check_names == expected


def test_render_md_pass_and_fail():
    sub = create_ready_submission()
    sub['entity_type'] = 'individual'
    sub['category'] = 'ai_qa'
    del sub['privacy_manifest']['contact']
    res = generate_checklist(sub)
    md = render_checklist_markdown(res)
    assert '- [ ]' in md
    assert '- [x]' in md
    assert 'not_ready' in md
    assert 'Blockers' in md


def test_render_md_ready():
    sub = create_ready_submission()
    res = generate_checklist(sub)
    md = render_checklist_markdown(res)
    assert '- [ ]' not in md
    assert '- [x]' in md
    assert 'ready' in md


def test_checklist_custom_rules_passthrough():
    sub = create_ready_submission()
    sub['entity_type'] = 'individual'
    sub['category'] = 'ai_image_generation'
    sub['features'] = []
    custom_rules = {"individual": {"ai_image_generation": {"allowed": True, "requires_qualification": False}}}
    res = generate_checklist(sub, rules=custom_rules)
    entity_check = [c for c in res['checks'] if c['name'] == 'entity_category'][0]
    assert entity_check['passed'] is True
    assert res['verdict'] == 'ready'


def test_checklist_custom_keywords_passthrough():
    sub = create_ready_submission()
    sub['entity_type'] = 'individual'
    sub['features'] = ["my custom synth feature"]
    res = generate_checklist(sub, keywords={"ai_painting": ["my custom synth feature"]})
    ds_check = [c for c in res['checks'] if c['name'] == 'deep_synthesis'][0]
    assert ds_check['passed'] is False
    assert res['verdict'] == 'not_ready'


def test_render_md_blocks():
    sub = create_ready_submission()
    sub['features'] = ["AI生图"]
    sub['entity_type'] = 'individual'
    res = generate_checklist(sub)
    md = render_checklist_markdown(res)
    assert 'Blockers' in md
    
    # Non ready
    sub2 = create_ready_submission()
    sub2['entity_type'] = 'individual'
    sub2['category'] = 'ai_qa'
    res2 = generate_checklist(sub2)
    md2 = render_checklist_markdown(res2)

    assert 'not_ready' in md2
    
    # Ready
    sub3 = create_ready_submission()
    res3 = generate_checklist(sub3)
    md3 = render_checklist_markdown(res3)
    assert 'ready' in md3
