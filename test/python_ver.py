#!/usr/bin/env python3
"""
Financial Loan Analyzer — Python reference version
Mirrors legacy COBOL logic for migration validation.
"""

import math

INPUT_FILE = "INPUT.DAT"
OUTPUT_FILE = "EXPECTED_OUTPUT.DAT"


def parse_record(line: str):
    parts = line.strip().split()
    if len(parts) != 9:
        raise ValueError(f"Invalid input line: {line}")
    return {
        "CLIENT_ID": parts[0],
        "MONTHLY_INCOME": float(parts[1]),
        "LOAN_AMOUNT": float(parts[2]),
        "LOAN_TERM_MONTHS": int(parts[3]),
        "INTEREST_RATE": float(parts[4]),
        "INSURANCE_RATE": float(parts[5]),
        "EXISTING_DEBTS": float(parts[6]),
        "AGE": int(parts[7]),
        "CREDIT_SCORE": int(parts[8]),
    }


def calculate(record):
    loan_amount = record["LOAN_AMOUNT"]
    rate = record["INTEREST_RATE"]
    months = record["LOAN_TERM_MONTHS"]
    insurance_rate = record["INSURANCE_RATE"]
    income = record["MONTHLY_INCOME"]
    debts = record["EXISTING_DEBTS"]
    age = record["AGE"]
    score = record["CREDIT_SCORE"]

    # Monthly interest rate
    r = rate / 12 / 100

    # Payment formula
    if rate == 0:
        p = loan_amount / months
    else:
        temp1 = math.pow(1 + r, months)
        temp2 = temp1 - 1
        p = loan_amount * (r * temp1) / temp2

    # Insurance
    ins_payment = loan_amount * insurance_rate / 100
    p = p + ins_payment

    total_paid = p * months
    total_interest = total_paid - loan_amount
    dti = (p + debts) / income

    # Risk logic
    if dti > 0.6:
        risk = "HIGH"
        recommendation = "Loan declined due to high debt ratio"
    elif score < 500 or age < 21 or age > 65:
        risk = "MEDIUM"
        recommendation = "Loan requires manual review"
    else:
        risk = "LOW"
        recommendation = "Loan approved"

    return {
        "CLIENT_ID": record["CLIENT_ID"],
        "MONTHLY_PAYMENT": p,
        "TOTAL_PAID": total_paid,
        "TOTAL_INTEREST": total_interest,
        "DTI": dti,
        "RISK": risk,
        "RECOMMENDATION": recommendation,
    }


def format_output(rec):
    # Выведем точные значения для диагностики
    print(f"DEBUG {rec['CLIENT_ID']}:")
    print(f"  MONTHLY_PAYMENT exact: {rec['MONTHLY_PAYMENT']}")
    print(f"  TOTAL_PAID exact: {rec['TOTAL_PAID']}")
    print(f"  TOTAL_INTEREST exact: {rec['TOTAL_INTEREST']}")
    print(f"  DTI exact: {rec['DTI']}")
    
    return (
        f"{rec['CLIENT_ID']};"
        f"{rec['MONTHLY_PAYMENT']:.2f};"
        f"{rec['TOTAL_PAID']:.2f};"
        f"{rec['TOTAL_INTEREST']:.2f};"
        f"{rec['DTI']:.2f};"
        f"{rec['RISK']};"
        f"{rec['RECOMMENDATION']}"
    )


def main():
    with open(INPUT_FILE) as fin, open(OUTPUT_FILE, "w") as fout:
        for line in fin:
            if not line.strip():
                continue
            record = parse_record(line)
            result = calculate(record)
            out_line = format_output(result)
            print(out_line)
            fout.write(out_line + "\n")


if __name__ == "__main__":
    main()
