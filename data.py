"""Immutable reference data; this is not an authoritative lender registry."""

KNOWN_NAMES = (
    "SBI", "HDFC Bank", "ICICI Bank", "Axis Bank", "Kotak",
    "Bajaj Finance", "Tata Capital", "Muthoot", "Mahindra Finance",
    "Shriram Finance",
)
PERMISSION_POINTS = {"contacts": 10, "photos": 8, "sms": 4, "accessibility": 3}
KEYWORD_POINTS = {
    "5 minute": 8, "bina documents": 6, "100% approval": 6,
    "instant approval": 5, "guaranteed loan": 6, "quick disbursal": 3,
}
CHARGE_POINTS = {"clear": 0, "partial": 8, "unclear": 15, "upfront_fee": 15}
SAFETY_GUIDE = (
    "Bank/NBFC ki official website par lender/app ka link khud verify karein.",
    "Interest rate, processing fee aur charges pehle samjhein.",
    "Unnecessary contacts, photos, SMS aur accessibility permissions se bachein.",
    "Unrealistic loan claims par bharosa na karein; unknown accounts ko advance fee na bhejein.",
    "Recovery policy padhein; threats aur harassment ko red flag samjhein.",
)
DISCLAIMER = (
    "LoanGuard sirf risk indicator hai. Ye RBI ki official verification nahi hai. "
    "Loan lene se pehle bank/NBFC ki official website par khud verify karein."
)
