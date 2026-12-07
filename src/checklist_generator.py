"""
Generates a submission readiness checklist based on entity, deep synthesis, and privacy checks.
"""

try:
    from entity_category_rules import check_entity_category
    from deep_synthesis_detector import check_deep_synthesis_allowed
    from privacy_manifest_checker import check_privacy_manifest
except ImportError:
    from .entity_category_rules import check_entity_category
    from .deep_synthesis_detector import check_deep_synthesis_allowed
    from .privacy_manifest_checker import check_privacy_manifest


def generate_checklist(submission, rules=None, keywords=None):
    """
    Generates the overall status report for a miniprogram submission.

    Args:
        submission (dict): Contains 'entity_type', 'category', 'features', 'privacy_manifest'.
        rules (dict, optional): Custom entity/category rule table, passed
            through to check_entity_category. Defaults to the built-in table.
        keywords (dict, optional): Custom deep-synthesis keyword map, passed
            through to check_deep_synthesis_allowed. Defaults to DEFAULT_KEYWORDS.

    Returns:
        dict: Contains 'overall_ready', 'verdict', 'checks', 'blockers', 'warnings', 'summary'.
    """
    if not isinstance(submission, dict):
        submission = {}

    entity_type = submission.get('entity_type', '')
    category = submission.get('category', '')
    features = submission.get('features', [])
    privacy_manifest = submission.get('privacy_manifest', {})

    # 1. Entity Category Check
    ec_result = check_entity_category(entity_type, category, rules=rules)
    ec_passed = ec_result['allowed']
    ec_details = {
        "allowed": ec_passed,
        "reasons": ec_result['reasons'],
        "suggestion": ec_result['suggestion']
    }
    
    # 2. Deep Synthesis Check
    ds_result = check_deep_synthesis_allowed(entity_type, features, keywords=keywords)
    ds_passed = ds_result['allowed']
    ds_details = {
        "allowed": ds_passed,
        "is_deep_synthesis": ds_result['is_deep_synthesis'],
        "reasons": ds_result['reasons'],
        "suggestion": ds_result['suggestion']
    }
    
    # 3. Privacy Manifest Check
    pm_result = check_privacy_manifest(privacy_manifest)
    pm_passed = pm_result['complete']
    pm_details = {
        "complete": pm_passed,
        "missing_fields": pm_result['missing_fields'],
        "empty_fields": pm_result['empty_fields'],
        "mismatches": pm_result['mismatches'],
        "suggestions": pm_result['suggestions']
    }
    
    checks = [
        {
            "name": "entity_category",
            "passed": ec_passed,
            "details": ec_details
        },
        {
            "name": "deep_synthesis",
            "passed": ds_passed,
            "details": ds_details
        },
        {
            "name": "privacy_manifest",
            "passed": pm_passed,
            "details": pm_details
        }
    ]
    
    blockers = []
    warnings = []
    
    # Collect blockers from failed hard checks (entity_category, deep_synthesis)
    if not ec_passed:
        for reason in ec_result['reasons']:
            blockers.append(f"Entity/Category: {reason}")
    if not ds_passed:
        for reason in ds_result['reasons']:
            blockers.append(f"Deep Synthesis: {reason}")
            
    # Collect warnings from privacy suggestions (and privacy failures if they are warnings? 
    # Prompt says: "warnings collect privacy suggestions")
    # Also, if privacy fails, is it a blocker? 
    # Prompt: "verdict 'not_ready' if entity_category or deep_synthesis fails; 'needs_review' if only privacy fails."
    # This implies privacy failure is NOT a hard blocker for 'not_ready', but prevents 'ready'.
    # Blockers are for "failed hard checks". Privacy is handled as needs_review.
    # So privacy reasons go to warnings? Or just suggestions?
    # "warnings collect privacy suggestions".
    for sug in pm_result['suggestions']:
        warnings.append(f"Privacy: {sug}")
        
    # Edge case: if privacy manifest is completely invalid/missing, it might be a blocker for submission
    # but strictly following "needs_review if only privacy fails", we treat it as review.
    
    overall_ready = ec_passed and ds_passed and pm_passed
    
    if not ec_passed or not ds_passed:
        verdict = "not_ready"
    elif not pm_passed:
        verdict = "needs_review"
    else:
        verdict = "ready"
        
    if verdict == "ready":
        summary = "Submission is ready for review."
    elif verdict == "not_ready":
        summary = "Submission is not ready: critical entity or deep synthesis requirements failed."
    else:
        summary = "Submission requires review: privacy manifest issues detected."
        
    return {
        "overall_ready": overall_ready,
        "verdict": verdict,
        "checks": checks,
        "blockers": blockers,
        "warnings": warnings,
        "summary": summary
    }


def render_checklist_markdown(report):
    """
    Renders the checklist report as a Markdown string.

    Args:
        report (dict): The report generated by generate_checklist.

    Returns:
        str: Markdown formatted checklist.
    """
    if not report:
        return "No report data."
        
    lines = []
    lines.append("# Submission Readiness Checklist")
    lines.append("")
    lines.append(f"**Verdict:** {report.get('verdict', 'unknown')}")
    lines.append("")
    lines.append("## Checks")
    lines.append("")
    
    for check in report.get('checks', []):
        name = check.get('name', 'unknown').replace('_', ' ').title()
        passed = check.get('passed', False)
        status = "[x]" if passed else "[ ]"
        lines.append(f"- {status} {name}")
        
    lines.append("")
    
    blockers = report.get('blockers', [])
    if blockers:
        lines.append("## Blockers")
        lines.append("")
        for b in blockers:
            lines.append(f"- {b}")
        lines.append("")
        
    warnings = report.get('warnings', [])
    if warnings:
        lines.append("## Warnings / Suggestions")
        lines.append("")
        for w in warnings:
            lines.append(f"- {w}")
        lines.append("")
        
    lines.append(f"**Summary:** {report.get('summary', '')}")
    
    return "\n".join(lines)
