"""
Checker for privacy declaration manifest completeness and consistency.
"""

REQUIRED_FIELDS = [
    'info_types',
    'purposes',
    'contact',
    'change_notice',
    'storage_period'
]


def normalize_manifest(manifest):
    """
    Returns a copy of the manifest with string values stripped and none values removed.
    
    Args:
        manifest (dict): The raw manifest.
        
    Returns:
        dict: Normalized manifest.
    """
    if not isinstance(manifest, dict):
        return {}
        
    normalized = {}
    for k, v in manifest.items():
        if v is None:
            continue
        if isinstance(v, str):
            normalized[k] = v.strip()
        elif isinstance(v, list):
            normalized[k] = [item.strip() if isinstance(item, str) else item
                             for item in v]
        else:
            normalized[k] = v
    return normalized


def check_privacy_manifest(manifest):
    """
    Checks the privacy manifest for completeness and logical consistency.

    Args:
        manifest (dict): The privacy manifest.

    Returns:
        dict: Contains 'complete', 'missing_fields', 'empty_fields', 'mismatches', 'suggestions'.
    """
    if not isinstance(manifest, dict):
        return {
            "complete": False,
            "missing_fields": REQUIRED_FIELDS.copy(),
            "empty_fields": [],
            "mismatches": [{"field": "manifest",
                            "message": "Manifest must be a dictionary."}],
            "suggestions": ["Provide a valid dictionary for the privacy manifest."]
        }
        
    normalized = normalize_manifest(manifest)

    mismatches = []
    suggestions = []

    # missing = required key absent; empty = present but empty/blank/None.
    missing_fields = [f for f in REQUIRED_FIELDS if f not in manifest]
    empty_fields = []
    for field in REQUIRED_FIELDS:
        if field in manifest:
            val = manifest[field]
            if val is None:
                empty_fields.append(field)
            elif isinstance(val, str) and val.strip() == "":
                empty_fields.append(field)
            elif isinstance(val, list) and len(val) == 0:
                empty_fields.append(field)
    
    # Mismatches
    info_types = normalized.get('info_types')
    purposes = normalized.get('purposes')
    storage_period = normalized.get('storage_period')
    contact = normalized.get('contact')
    
    if info_types and isinstance(info_types, list) and len(info_types) > 0:
        # info_types declared but purposes present-yet-empty.
        if isinstance(purposes, list) and len(purposes) == 0:
                 mismatches.append({
                     "field": "purposes",
                     "message": "Info types are declared but no purposes are provided."})

    if storage_period is not None and isinstance(storage_period, str):
        if not any(char.isdigit() for char in storage_period):
            mismatches.append({
                "field": "storage_period",
                "message": "storage period should state a duration (example: 90 days)"})

    if contact is not None and isinstance(contact, str):
        has_email = '@' in contact
        has_phone = any(char.isdigit() for char in contact)
        if not has_email and not has_phone:
            mismatches.append({
                "field": "contact",
                "message": "contact should be an email or phone (example values only)"})

    # Suggestions
    if missing_fields:
        suggestions.append(f"Missing required fields: {', '.join(missing_fields)}")
    if empty_fields:
        suggestions.append(f"Empty fields detected: {', '.join(empty_fields)}")
    if mismatches:
        suggestions.extend(m["message"] for m in mismatches)
        
    complete = len(missing_fields) == 0 and len(empty_fields) == 0 and len(mismatches) == 0
    
    return {
        "complete": complete,
        "missing_fields": missing_fields,
        "empty_fields": empty_fields,
        "mismatches": mismatches,
        "suggestions": suggestions
    }
