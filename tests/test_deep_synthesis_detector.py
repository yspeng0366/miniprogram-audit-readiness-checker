import copy
from deep_synthesis_detector import detect_deep_synthesis, check_deep_synthesis_allowed


def test_ai_image_gen_detected_painting():
    features = ["AI生图", "图片处理"]
    res = detect_deep_synthesis(features)
    assert res['is_deep_synthesis'] is True
    assert "ai_painting" in res['kinds']


def test_ai_painting_detected():
    features = ["AI绘画"]
    res = detect_deep_synthesis(features)
    assert res['is_deep_synthesis'] is True
    assert "ai_painting" in res['kinds']


def test_ai_qa_detected():
    features = ["AI问答"]
    res = detect_deep_synthesis(features)
    assert res['is_deep_synthesis'] is True
    assert "ai_qa" in res['kinds']


def test_ai_face_swap_detected():
    features = ["AI换脸视频"]
    res = detect_deep_synthesis(features)
    assert res['is_deep_synthesis'] is True
    assert "ai_face_swap_video" in res['kinds']


def test_plain_text_not_deep_synthesis():
    res = detect_deep_synthesis(["普通图片处理"])
    assert res['is_deep_synthesis'] is False
    assert res['kinds'] == []


def test_empty_features():
    res = detect_deep_synthesis([])
    assert res['is_deep_synthesis'] is False


def test_non_string_ignored():
    features = [123, None, ["深层列表"], {"key": "val"}, "AI绘画"]
    res = detect_deep_synthesis(features)
    assert res['is_deep_synthesis'] is True
    for m in res['matched']:
        assert isinstance(m['feature'], str)


def test_multiple_kinds_collected():
    res = detect_deep_synthesis(["AI问答", "AI绘画", "AI换脸视频"])
    assert res['is_deep_synthesis'] is True
    assert "ai_qa" in res['kinds']
    assert "ai_painting" in res['kinds']
    assert "ai_face_swap_video" in res['kinds']


def test_check_individual_blocked():
    features = ["AI生图"]
    res = check_deep_synthesis_allowed('individual', features)
    assert res['allowed'] is False


def test_check_enterprise_allowed():
    features = ["AI生图", "高级功能"]
    res = check_deep_synthesis_allowed('enterprise', features)
    assert res['allowed'] is True


def test_dedupe_features():
    features = ["AI生图", "AI生图"]
    res = detect_deep_synthesis(features)
    assert res['is_deep_synthesis'] is True
    painting_matches = [m for m in res['matched'] if m['kind'] == 'ai_painting']
    assert len(painting_matches) == 1


def test_dedupe_keywords():
    features = ["AI生图AI生图"]
    res = detect_deep_synthesis(features)
    assert res['is_deep_synthesis'] is True
    painting_matches = [m for m in res['matched'] if m['kind'] == 'ai_painting']
    assert len(painting_matches) == 1


def test_returns_expected_keys():
    res = detect_deep_synthesis(["AI生图"])
    assert set(res.keys()) == {'is_deep_synthesis', 'matched', 'kinds'}
    
    res2 = check_deep_synthesis_allowed('individual', ["AI生图"])
    assert set(res2.keys()) == {'allowed', 'entity_type', 'is_deep_synthesis', 'matched', 'kinds', 'reasons', 'suggestion'}


def test_check_normalizes_entity_type():
    features = ["AI生图"]
    res = check_deep_synthesis_allowed('Individual', features)
    assert res['entity_type'] == 'individual'
    assert res['allowed'] is False
