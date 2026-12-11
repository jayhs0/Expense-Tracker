from rule_matcher import Rule, sort_rules, find_category

# made-up ids for testing: 2 = Transport, 3 = Dining
rules = sort_rules([
    Rule("PIZZA HUT", "contains", 3),
    Rule("JIMMY JOHN", "contains", 3),
    Rule("LITTLE CAESARS", "contains", 3),
    Rule("WENDY", "contains", 3),
    Rule("DOORDASH", "contains", 3),
    Rule("GRUBHUB", "contains", 3),
    Rule("SUNOCO", "contains", 2),
])

tests = [
    ("PIZZA HUT", 3),
    ("JIMMY JOHNS", 3),
    ("LITTLE CAESARS", 3),
    ("WENDY'S", 3),
    ("DOORDASH CHECKERSR", 3),
    ("GRUBHUB CAMPUS DINING", 3),
    ("SUNOCO QPS", 2),
    ("some random store", None),   # no match -> None
    ("sunoco qps", 2),             # lowercase input still matches
]

failures = 0


def check(label, got, expected):
    global failures
    ok = got == expected
    if not ok:
        failures += 1
    print(f"{'PASS' if ok else 'FAIL'}  {label} -> {got!r} (expected {expected!r})")


for desc, expected in tests:
    check(desc, find_category(desc, rules), expected)

# priority conflict: lower number wins
priority_rules = sort_rules([
    Rule("UBER", "contains", 2, priority=100),
    Rule("UBER EATS", "contains", 3, priority=10),
])
check("UBER EATS (priority)", find_category("UBER EATS ORDER", priority_rules), 3)
check("UBER ride (priority)", find_category("UBER TRIP", priority_rules), 2)

# same priority: longer pattern wins
tie_rules = sort_rules([
    Rule("UBER", "contains", 2),
    Rule("UBER EATS", "contains", 3),
])
check("UBER EATS (tie, longer wins)", find_category("UBER EATS ORDER", tie_rules), 3)
check("UBER ride (tie)", find_category("UBER TRIP", tie_rules), 2)

# match types and safety
check("starts_with hit", find_category("SHELL OIL", sort_rules([Rule("SHELL", "starts_with", 2)])), 2)
check("starts_with miss", find_category("THE SHELL OIL", sort_rules([Rule("SHELL", "starts_with", 2)])), None)
check("regex hit", find_category("STORE 123", sort_rules([Rule(r"STORE \d+", "regex", 3)])), 3)
check("bad regex skipped", find_category("ANYTHING", sort_rules([Rule("(", "regex", 3)])), None)
check("empty pattern ignored", find_category("ANYTHING", sort_rules([Rule("  ", "contains", 3)])), None)
check("unknown match type ignored", find_category("ANYTHING", sort_rules([Rule("ANY", "fuzzy", 3)])), None)

print()
print("All tests passed." if failures == 0 else f"{failures} test(s) failed.")