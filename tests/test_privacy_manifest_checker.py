import copy
from privacy_manifest_checker import check_privacy_manifest, normalize_manifest


def create_complete_manifest():
    return {
        "info_types": ["相册（仅写入）"],
        "purposes": ["保存生成的图片到相册"],
        "contact": "example@example.com",
        "change_notice": "小程序内弹窗",
        "storage_period": "90 days"
    }


def test_complete_manifest_passes():
    res = check_privacy_manifest(create_complete_manifest())
    assert res['complete'] is True
    assert res['missing_fields'] == []
    assert res['empty_fields'] == []
    assert res['mismatches'] == []


def test_missing_contact_reported():
    manifest = create_complete_manifest()
    del manifest['contact']
    res = check_privacy_manifest(manifest)
    assert res['complete'] is False
    assert 'contact' in res['missing_fields']


def test_missing_multiple_fields_reported():
    manifest = create_complete_manifest()
    del manifest['contact']
    del manifest['change_notice']
    del manifest['purposes']
    res = check_privacy_manifest(manifest)
    assert res['complete'] is False
    assert 'contact' in res['missing_fields']
    assert 'change_notice' in res['missing_fields']
    assert 'purposes' in res['missing_fields']
    assert 'info_types' not in res['missing_fields']


def test_empty_string_fields_reported():
    manifest = create_complete_manifest()
    manifest['contact'] = ""
    res = check_privacy_manifest(manifest)
    assert res['complete'] is False
    assert 'contact' in res['empty_fields']


def test_storage_period_mismatch():
    manifest = create_complete_manifest()
    manifest['storage_period'] = "永久"
    res = check_privacy_manifest(manifest)
    assert res['complete'] is False
    mismatches = {m['field'] for m in res['mismatches']}
    assert 'storage_period' in mismatches


def test_contact_mismatch():
    manifest = create_complete_manifest()
    manifest['contact'] = "invalid contact info"
    res = check_privacy_manifest(manifest)
    assert res['complete'] is False
    mismatches = {m['field'] for m in res['mismatches']}
    assert 'contact' in mismatches


def test_non_dict_manifest():
    res = check_privacy_manifest("I am a string")
    assert res['complete'] is False
    assert res['missing_fields'] == ['info_types', 'purposes', 'contact', 'change_notice', 'storage_period']


def test_normalize_manifest_strips_and_does_not_mutate():
    original = {
        "info_types": [" A ", " B "],
        "purposes": [" C "],
        "contact": " @example.com",
        "change_notice": " notice ",
        "storage_period": " 30 days "
    }
    original_copy = copy.deepcopy(original)
    
    res = normalize_manifest(original)
    
    assert original == original_copy, "Input was mutated"
    assert res['contact'] == "@example.com"
    assert res['info_types'] == ["A", "B"]


def test_extra_ignored_keys():
    manifest = create_complete_manifest()
    manifest['foo'] = 'bar'
    res = check_privacy_manifest(manifest)
    assert res['complete'] is True
