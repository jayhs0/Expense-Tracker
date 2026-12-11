from clean_csv import clean_description

tests = {
    # your real descriptions
    "PIZZA HUT 004794": "PIZZA HUT",
    "JIMMY JOHNS - 2014 - E": "JIMMY JOHNS",
    "Offer:Little Caesars": "LITTLE CAESARS",
    "SUNOCO 0402205900  QPS": "SUNOCO QPS",
    "WENDY'S #13030": "WENDY'S",
    "GRUBHUB CAMPUS DINING": "GRUBHUB CAMPUS DINING",
    "LITTLE CAESARS 1629-00": "LITTLE CAESARS",
    "DD *DOORDASH CHECKERSR": "DOORDASH CHECKERSR",
    # edge cases
    "7-ELEVEN 12345": "7-ELEVEN",
    "CHICK-FIL-A #01234": "CHICK-FIL-A",
    "76 GAS 5521": "76 GAS",
    "offer: Pizza Hut": "PIZZA HUT",
    "1234": "1234",
}

failures = 0
for raw, expected in tests.items():
    result = clean_description(raw)
    status = "PASS" if result == expected else "FAIL"
    if result != expected:
        failures += 1
    print(f"{status}  {raw!r} -> {result!r}  (expected {expected!r})")

print()
print("All tests passed." if failures == 0 else f"{failures} test(s) failed.")