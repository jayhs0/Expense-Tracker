import re
from dataclasses import dataclass


@dataclass
class Rule:
    """Stand-in for a category_rules row. Used for testing without a database."""
    pattern: str
    match_type: str
    category_id: int
    priority: int = 100


def sort_rules(rules):
    # lowest priority number first, on a tie, the longer (more specific) pattern first
    return sorted(rules, key=lambda r: (r.priority, -len(r.pattern)))


def rule_matches(rule, description):
    if not rule.pattern.strip():
        return False  # an empty pattern would match everything

    if rule.match_type == "contains":
        return rule.pattern.strip().upper() in description

    if rule.match_type == "starts_with":
        return description.startswith(rule.pattern.strip().upper())

    if rule.match_type == "regex":
        try:
            return re.search(rule.pattern, description, re.IGNORECASE) is not None
        except re.error:
            return False  # a broken regex shouldn't break the whole import

    return False  # unknown match type


def find_category(description, sorted_rules):
    description = description.upper()
    for rule in sorted_rules:
        if rule_matches(rule, description):
            return rule.category_id
    return None