from datetime import date
from decimal import Decimal

from chase_credit_card_parser import parse_chase_card_csv, ParseError

HEADER = "Transaction Date,Post Date,Description,Category,Type,Amount,Memo\n"

SAMPLE = HEADER + "\n".join([
    "11/24/2026,11/26/2026,PIZZA HUT 004794,Food & Drink,Sale,-14.82,",
    "11/19/2026,11/20/2026,Offer:Little Caesars,Fees & Adjustments,Adjustment,1.07,",
    "11/20/2026,11/21/2026,PAYMENT THANK YOU - WEB,,Payment,150.00,",
    "11/21/2026,11/22/2026,MYSTERY CHARGE,Misc,Surprise,-5.00,",
    "11/21/2026,11/22/2026,LATE FEE,Fees,Fee,-25.00,",
    "11/20/2026,11/21/2026,\"ACME, INC 4412\",Shopping,Sale,-9.99,",
    "11/20/2026,11/21/2026,SHORT ROW OK,Shopping,Sale,-3.00",   # Memo missing: allowed
    "",                                                         # blank line
    "11/11/26,11/12/26,BAD DATE STORE,Shopping,Sale,-1.00,",    # 2-digit year
    "11/20/2026,11/21/2026,BAD AMOUNT,Shopping,Sale,abc,",
    "11/19/2026,11/20/2026,SUNOCO 0402205900  QPS,Gas,Sale,-45.92,11/18/2026,11/19/2026,WENDY'S #13030,Food & Drink,Sale,-11.63,",
    "",
])

failures = 0


def check(label, got, expected):
    global failures
    ok = got == expected
    if not ok:
        failures += 1
    print(f"{'PASS' if ok else 'FAIL'}  {label} -> {got!r} (expected {expected!r})")


result = parse_chase_card_csv(SAMPLE.encode("utf-8"))
tx = {t.raw_description: t for t in result.transactions}

check("good rows", len(result.transactions), 7)
check("rejected rows", len(result.rejected), 3)
check("rows_in_file", result.rows_in_file, 10)

sale = tx["PIZZA HUT 004794"]
check("sale date", sale.posted_date, date(2026, 11, 26))
check("sale amount", sale.amount, Decimal("-14.82"))
check("sale amount is Decimal", type(sale.amount).__name__, "Decimal")
check("sale cleaned", sale.description, "PIZZA HUT")
check("sale flags", (sale.is_transfer, sale.needs_review), (False, False))

offer = tx["Offer:Little Caesars"]
check("offer cleaned", offer.description, "LITTLE CAESARS")
check("offer positive", offer.amount, Decimal("1.07"))

pay = tx["PAYMENT THANK YOU - WEB"]
check("payment is_transfer", pay.is_transfer, True)

check("unknown type needs_review", tx["MYSTERY CHARGE"].needs_review, True)
check("fee needs_review", tx["LATE FEE"].needs_review, True)
check("quoted comma kept", tx["ACME, INC 4412"].description, "ACME, INC")
check("missing memo allowed", "SHORT ROW OK" in tx, True)

reasons = sorted(r.reason.split(":")[0] for r in result.rejected)
check("reject reasons", reasons, ["Bad Amount", "Bad Post Date", "Too many fields in this row"])

# whole-file problems
try:
    parse_chase_card_csv("Date,Desc\n1,2\n")
    check("bad header raises", "no error", "ParseError")
except ParseError:
    check("bad header raises", "ParseError", "ParseError")

try:
    parse_chase_card_csv("")
    check("empty file raises", "no error", "ParseError")
except ParseError:
    check("empty file raises", "ParseError", "ParseError")

# BOM at the start of the file
bom = ("\ufeff" + HEADER + "11/24/2026,11/26/2026,PIZZA HUT 004794,Food & Drink,Sale,-14.82,\n").encode("utf-8")
check("BOM file parses", len(parse_chase_card_csv(bom).transactions), 1)

# header with padded names + different column order
shuffled = "Amount, Type ,Description,Post Date\n-2.00,Sale,TEST SHOP 99,11/05/2026\n"
r = parse_chase_card_csv(shuffled)
check("column order/padding", (len(r.transactions), r.transactions[0].amount), (1, Decimal("-2.00")))

print()
print("All tests passed." if failures == 0 else f"{failures} test(s) failed.")