"""
Miniprogram Audit Readiness Checker
"""

from .entity_category_rules import check_entity_category, load_default_rules
from .deep_synthesis_detector import check_deep_synthesis_allowed, detect_deep_synthesis
from .privacy_manifest_checker import check_privacy_manifest, normalize_manifest
from .checklist_generator import generate_checklist, render_checklist_markdown

__all__ = [
    "check_entity_category",
    "load_default_rules",
    "check_deep_synthesis_allowed",
    "detect_deep_synthesis",
    "check_privacy_manifest",
    "normalize_manifest",
    "generate_checklist",
    "render_checklist_markdown"
]
