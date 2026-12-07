"""
Configurable rule table for checking entity type vs functional category compatibility.
NOT legal advice. All values are generic examples and must be updated to reflect
current platform rules before production use.
"""

DEFAULT_RULES = {
    "entity_types": ["individual", "enterprise"],
    "categories": {
        "tools_image_processing": {
            "allowed_entities": ["individual", "enterprise"],
            "requires_qualification": False,
            "notes": "General image processing tools."
        },
        "ai_image_generation": {
            "allowed_entities": ["enterprise"],
            "requires_qualification": False,
            "notes": "Deep synthesis AI image generation."
        },
        "ai_qa": {
            "allowed_entities": ["enterprise"],
            "requires_qualification": False,
            "notes": "AI Q&A services."
        },
        "ai_face_swap_video": {
            "allowed_entities": ["enterprise"],
            "requires_qualification": False,
            "notes": "AI face-swap video generation."
        },
        "e_commerce": {
            "allowed_entities": ["enterprise"],
            "requires_qualification": False,
            "notes": "E-commerce features."
        },
        "social": {
            "allowed_entities": ["enterprise"],
            "requires_qualification": False,
            "notes": "Social interaction features."
        },
        "education": {
            "allowed_entities": ["individual", "enterprise"],
            "requires_qualification": False,
            "notes": "Education and learning features."
        },
        "health": {
            "allowed_entities": ["enterprise"],
            "requires_qualification": True,
            "notes": "Health-related features require extra qualification."
        }
    }
}


def load_default_rules():
    """
    Returns a copy of the default built-in rule table.
    """
    # Deep copy to prevent mutation of the global constant
    import copy
    return copy.deepcopy(DEFAULT_RULES)


def _normalize_rules(rules):
    """Accept two rule-table shapes and return (entity_types, categories).

    Shape 1 (built-in / YAML): {"entity_types": [...],
        "categories": {name: {"allowed_entities": [...],
        "requires_qualification": bool, ...}}}.
    Shape 2 (per-entity override): {entity_type: {category:
        {"allowed": bool, "requires_qualification": bool}}}.
    """
    if isinstance(rules, dict) and "categories" in rules:
        return list(rules.get("entity_types", [])), dict(rules.get("categories", {}))
    categories = {}
    entity_types = []
    for entity, cats in (rules or {}).items():
        if not isinstance(cats, dict):
            continue
        entity_types.append(entity)
        for cat, info in cats.items():
            entry = categories.setdefault(
                cat, {"allowed_entities": [], "requires_qualification": False})
            if isinstance(info, dict):
                if info.get("allowed"):
                    entry["allowed_entities"].append(entity)
                if info.get("requires_qualification"):
                    entry["requires_qualification"] = True
    return entity_types, categories


def check_entity_category(entity_type, category, rules=None):
    """
    Checks if a given entity type is allowed to publish a specific functional category.

    Args:
        entity_type (str): Type of the entity (e.g., 'individual', 'enterprise').
        category (str): Functional category (e.g., 'tools_image_processing').
        rules (dict, optional): Custom rules. Defaults to built-in rules.

    Returns:
        dict: Result containing 'allowed', 'entity_type', 'category',
              'requires_qualification', 'reasons', 'suggestion'.
    """
    if rules is None:
        rules = load_default_rules()
    
    if not entity_type or not isinstance(entity_type, str):
        return {
            "allowed": False,
            "entity_type": "",
            "category": category if category else "",
            "requires_qualification": False,
            "reasons": ["Empty or invalid entity type provided."],
            "suggestion": "Provide a valid entity type string."
        }
        
    if not category or not isinstance(category, str):
        return {
            "allowed": False,
            "entity_type": entity_type.lower().strip(),
            "category": "",
            "requires_qualification": False,
            "reasons": ["Empty or invalid category provided."],
            "suggestion": "Provide a valid category string."
        }

    entity_type = entity_type.lower().strip()
    category = category.lower().strip()

    valid_entity_types, categories_table = _normalize_rules(rules)
    
    if entity_type not in valid_entity_types:
        return {
            "allowed": False,
            "entity_type": entity_type,
            "category": category,
            "requires_qualification": False,
            "reasons": [f"unknown entity type (example values: {', '.join(valid_entity_types)})"],
            "suggestion": "Use a supported entity type."
        }
        
    if category not in categories_table:
        return {
            "allowed": False,
            "entity_type": entity_type,
            "category": category,
            "requires_qualification": False,
            "reasons": [f"unknown category ({category})"],
            "suggestion": f"Use a supported category. Available: {', '.join(categories_table.keys())}"
        }
        
    cat_info = categories_table[category]
    allowed_entities = cat_info.get("allowed_entities", [])
    requires_qualification = cat_info.get("requires_qualification", False)
    
    if entity_type in allowed_entities:
        reasons = []
        if requires_qualification:
            reasons.append(f"Category '{category}' requires extra qualification for {entity_type} entities.")
        return {
            "allowed": True,
            "entity_type": entity_type,
            "category": category,
            "requires_qualification": requires_qualification,
            "reasons": reasons,
            "suggestion": "Proceed with submission, ensuring all qualifications are met."
        }
    else:
        return {
            "allowed": False,
            "entity_type": entity_type,
            "category": category,
            "requires_qualification": requires_qualification,
            "reasons": [f"Entity type '{entity_type}' is not allowed for category '{category}.'"],
            "suggestion": f"Switch to a supported entity type (e.g., {', '.join(allowed_entities)}) or choose a different category."
        }
