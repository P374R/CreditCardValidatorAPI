from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Card Validator API", description="EDUCATIONAL DEMO ONLY. Use test cards only. API for Credit Card validation and Brand prefix checks.", version="1.0.0")


# Add the website URLs that may call this API from a browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-website.com",     #Replace with the live website URL.
        "http://localhost:3000",        #Replace, delete or keep for local testing.
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class CardRequest(BaseModel):
    card_number: str


BRAND_PREFIXES = [
    ("Mada Only", ("968209", "873646")),
    ("Mada Mastercard", ("529741", "543357")),
    ("Mada Visa", ("422818", "486094")),
    ("Jaywan", ("669010",)),
    ("PayPak", ("220546", "220553")),
    ("UnionPay", ("620108", "621423")),
    ("UATP", ("1354",)),
    ("Maestro", ("5000", "5666")),
    ("Discover", ("6011",)),
    ("JCB", ("3528",)),
    ("Diners Club", ("3012", "3625")),
    ("AMEX", ("34", "37")),
    ("Visa", ("4",)),
    ("Mastercard", ("51", "52", "53", "54", "55", "2223")),
]


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/brands")
def list_brands():
    return {"brands": [brand for brand, _ in BRAND_PREFIXES]}


@app.post("/validate-card-number")
def card_validation(payload: CardRequest):
    card_number = payload.card_number.replace("-", "").replace(" ", "")
    sum_odd_digits = 0
    sum_even_digits = 0
    total = 0

    #Step 1
    if not card_number.isdigit():
        raise HTTPException(status_code=400, detail="NON-NUMERIC CHARACTERS")
    if not (13 <= len(card_number) <= 19):
        raise HTTPException(status_code=400, detail="INVALID LENGTH")
    
    card_number = card_number[::-1]

    #Step 2
    for x in card_number[::2]:
        sum_odd_digits += int(x)


    #Step 3
    for x in card_number[1::2]:
        x = int(x) * 2
        if x >= 10:
            sum_even_digits += (1 + (x % 10))
        else:
            sum_even_digits += x


    #Step 4
    total = sum_odd_digits + sum_even_digits

    #Step 5
    if total % 10 == 0:
        return {"status": "VALID CARD NUMBER"}
    else:
        raise HTTPException(status_code=400, detail="INVALID CARD NUMBER")





@app.post("/check-brand")
def check_brand(payload: CardRequest):
    digits = payload.card_number.replace("-", "").replace(" ", "")

    if not digits.isdigit():
        raise HTTPException(status_code=400, detail="NON-NUMERIC CHARACTERS")
    if not (13 <= len(digits) <= 19):
        raise HTTPException(status_code=400, detail="INVALID LENGTH")

    for brand, prefixes in BRAND_PREFIXES:
        if digits.startswith(prefixes):
            return {"brand": brand}

    return {"brand": "UNKNOWN"}