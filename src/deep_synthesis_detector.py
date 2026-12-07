"""
Detector for deep synthesis features (AI Q&A, face swap, painting, video generation).
Uses keyword matching. All keywords are generic examples.
"""

DEFAULT_KEYWORDS = {
    "ai_qa": ["ai问答", "AI问答", "ai qa", "ai问答助手", "智能问答"],
    "ai_face_swap_video": ["ai换脸", "AI换脸", "face swap", "ai换脸视频"],
    "ai_painting": ["ai绘画", "AI绘画", "ai生图", "AI生图", "ai作画", "ai绘图"],
    "ai_video_generation": ["ai视频生成", "ai生成视频"]
}


def detect_deep_synthesis(features, keywords=None):
    """
    Detects deep synthesis features in the provided list of feature strings.

    Args:
        features (list): List of feature description strings.
        keywords (dict, optional): Custom keyword mapping. Defaults to DEFAULT_KEYWORDS.

    Returns:
        dict: Contains 'is_deep_synthesis', 'matched' (list of dicts), 'kinds' (sorted list).
    """
    if keywords is None:
        keywords = DEFAULT_KEYWORDS
        
    if not features or not isinstance(features, list):
        return {
            "is_deep_synthesis": False,
            "matched": [],
            "kinds": []
        }
        
    matched = []
    matched_kinds = set()
    # Dedupe per (kind, feature): one match per kind per feature string,
    # even if several keywords of the same kind match it (e.g. 'ai生图'
    # and 'AI生图' are the same keyword modulo case).
    seen_kind_feature = set()

    for feature in features:
        if not isinstance(feature, str):
            continue

        feat_lower = feature.lower()

        for kind, kws in keywords.items():
            for kw in kws:
                if kw.lower() in feat_lower:
                    key = (kind, feature)
                    if key not in seen_kind_feature:
                        seen_kind_feature.add(key)
                        matched.append({
                            "kind": kind,
                            "feature": feature,
                            "keyword": kw
                        })
                        matched_kinds.add(kind)
                    break
                        
    is_deep = len(matched) > 0
    return {
        "is_deep_synthesis": is_deep,
        "matched": matched,
        "kinds": sorted(list(matched_kinds))
    }


def check_deep_synthesis_allowed(entity_type, features, keywords=None):
    """
    Checks if deep synthesis features are allowed for the given entity type.
    Rule: 'individual' is denied, 'enterprise' is allowed with review note.

    Args:
        entity_type (str): The entity type.
        features (list): List of feature strings.
        keywords (dict, optional): Custom keywords.

    Returns:
        dict: Contains 'allowed', 'entity_type', 'is_deep_synthesis', 'matched', 'kinds', 'reasons', 'suggestion'.
    """
    if not entity_type or not isinstance(entity_type, str):
        return {
            "allowed": False,
            "entity_type": "",
            "is_deep_synthesis": False,
            "matched": [],
            "kinds": [],
            "reasons": ["Invalid or empty entity type."],
            "suggestion": "Provide a valid entity type."
        }
        
    entity_type = entity_type.lower().strip()
    detection = detect_deep_synthesis(features, keywords)
    
    is_ds = detection["is_deep_synthesis"]
    
    if not is_ds:
        return {
            "allowed": True,
            "entity_type": entity_type,
            "is_deep_synthesis": False,
            "matched": [],
            "kinds": [],
            "reasons": ["No deep synthesis features detected."],
            "suggestion": "No extra restrictions for non-deep synthesis features."
        }
        
    # Deep synthesis detected
    if entity_type == "individual":
        return {
            "allowed": False,
            "entity_type": entity_type,
            "is_deep_synthesis": True,
            "matched": detection["matched"],
            "kinds": detection["kinds"],
            "reasons": [f"Deep synthesis features detected: {', '.join(detection['kinds'])}. Individual entities are not allowed to publish deep synthesis features."],
            "suggestion": "Remove deep synthesis features or change entity type to enterprise."
        }
    elif entity_type == "enterprise":
        return {
            "allowed": True,
            "entity_type": entity_type,
            "is_deep_synthesis": True,
            "matched": detection["matched"],
            "kinds": detection["kinds"],
            "reasons": [f"Deep synthesis features detected: {', '.join(detection['kinds'])}. Enterprise entities are allowed but must follow platform rules."],
            "suggestion": "Ensure compliance with specific deep synthesis platform regulations."
        }
    else:
        return {
            "allowed": False,
            "entity_type": entity_type,
            "is_deep_synthesis": True,
            "matched": detection["matched"],
            "kinds": detection["kinds"],
            "reasons": [f"Unknown entity type '{entity_type}' with detected deep synthesis features. {', '.join(detection['kinds'])}"],
            "suggestion": "Verify entity type and deep synthesis compliance."
        }
