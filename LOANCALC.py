from pathlib import Path
import sys
import argparse

from decimal import Decimal, getcontext, ROUND_HALF_UP, ROUND_DOWN
getcontext().prec = 28

def parse_line(line: str):
    parts = line.strip().split()
    if len(parts) < 9:
        raise ValueError("Invalid line: expected at least 9 fields (ClientID, MI, LA, LT, IR, ISR, ED, AGE, CS)")
    client_id = parts[0]
    mi = Decimal(parts[1])
    la = Decimal(parts[2])
    lt = int(parts[3])
    ir = Decimal(parts[4])
    isr = Decimal(parts[5])
    ed = Decimal(parts[6])
    age = int(parts[7])
    cs = Decimal(parts[8])
    return client_id, mi, la, lt, ir, isr, ed, age, cs

def compute_for_fields(mi: Decimal, la: Decimal, lt: int, ir: Decimal, isr: Decimal, ed: Decimal, age: int, cs: Decimal):
    # N = LT (number of payments)
    N = lt if lt > 0 else 1

    # R = monthly rate
    R = ir / Decimal('12') / Decimal('100')

    # Monthly payment P computed with full precision, then rounded as COBOL would later
    if ir == Decimal('0'):
        P = la / Decimal(N)
    else:
        temp1 = (Decimal('1') + R) ** N
        temp2 = temp1 - Decimal('1')
        if temp2 == Decimal('0'):
            P = la / Decimal(N)
        else:
            P = la * (R * temp1) / temp2

    # Insurance payment added to payment
    INS_PAYMENT = la * isr / Decimal('100')
    P += INS_PAYMENT

    # Totals with COBOL-like rounding
    TOTAL_PAID = (P * Decimal(N)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    TOTAL_INTEREST = (TOTAL_PAID - la).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    # DTI computed with full precision, then rounded to 4 decimals (as in expected output)
    if mi == Decimal('0'):
        DTI = Decimal('0')
    else:
        DTI = ((P + ed) / mi).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)

    # Risk assessment
    if DTI > Decimal('0.60'):
        risk = "HIGH"
        recommendation = "Loan declined due to high debt ratio"
    else:
        if cs < Decimal('500') or age < 21 or age > 65:
            risk = "MEDIUM"
            recommendation = "Loan requires manual review"
        else:
            risk = "LOW"
            recommendation = "Loan approved"
    return P, TOTAL_PAID, TOTAL_INTEREST, DTI, risk, recommendation

def compute_for_fields_cobol(mi: Decimal, la: Decimal, lt: int, ir: Decimal, isr: Decimal, ed: Decimal, age: int, cs: Decimal):
    # Fixed-point COBOL-like path to reproduce OUTPUT.DAT digits
    N = lt if lt > 0 else 1
    # Emulate COBOL PIC and COMPUTE behavior by quantizing intermediate results
    # R is PIC 9(7)V999999 -> 6 decimal places
    R = (ir / Decimal('12') / Decimal('100')).quantize(Decimal('0.000001'), rounding=ROUND_DOWN)

    # P computed using TEMP1 (4 decimals) and TEMP2 (4 decimals)
    if ir == Decimal('0'):
        P = (la / Decimal(N)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    else:
        temp1 = (Decimal('1') + R) ** N
        # TEMP1 PIC has 4 decimal places; emulate COBOL store by truncating
        temp1 = temp1.quantize(Decimal('0.0001'), rounding=ROUND_DOWN)
        temp2 = (temp1 - Decimal('1')).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
        if temp2 == Decimal('0'):
            P = (la / Decimal(N)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        else:
            # compute using full precision then store into P which has 2 decimals
            raw_p = la * (R * temp1) / temp2
            # P is stored with 2 decimals in COBOL; emulate truncation
            P = raw_p.quantize(Decimal('0.01'), rounding=ROUND_DOWN)

    # INS-PAYMENT has PIC 9(9)V99 -> 2 decimals
    INS_PAYMENT = (la * isr / Decimal('100')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    P = (P + INS_PAYMENT).quantize(Decimal('0.01'), rounding=ROUND_DOWN)

    # TOTAL_PAID and TOTAL_INTEREST are rounded in COBOL (ROUNDED behavior)
    TOTAL_PAID = (P * Decimal(N)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    TOTAL_INTEREST = (TOTAL_PAID - la).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    # DTI PIC 9(3)V99 rounded (COBOL uses ROUNDED -> half-up behavior)
    if mi == Decimal('0'):
        DTI = Decimal('0.00')
    else:
        DTI = ((P + ed) / mi).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    # Risk assessment according to COBOL logic
    if DTI > Decimal('0.60'):
        risk = "HIGH"
        recommendation = "Loan declined due to high debt ratio"
    else:
        if cs < Decimal('500') or age < 21 or age > 65:
            risk = "MEDIUM"
            recommendation = "Loan requires manual review"
        else:
            risk = "LOW"
            recommendation = "Loan approved"
    return P, TOTAL_PAID, TOTAL_INTEREST, DTI, risk, recommendation

def process(input_path: str, output_path: str):
    in_path = Path(input_path)
    out_path = Path(output_path)

    lines_out = []
    if not in_path.exists():
        print(f"Input file not found: {in_path}", file=sys.stderr)
        return

    with in_path.open("r", encoding="utf-8") as f_in:
        for line in f_in:
            if not line.strip():
                continue
            try:
                client_id, mi, la, lt, ir, isr, ed, age, cs = parse_line(line)
            except Exception:
                continue
            # Use COBOL-emulation routine to match legacy output digits
            P, TOTAL_PAID, TOTAL_INTEREST, DTI, risk, rec = compute_for_fields_cobol(mi, la, lt, ir, isr, ed, age, cs)
            lines_out.append((client_id, P, TOTAL_PAID, TOTAL_INTEREST, DTI, risk, rec))

    # Try to write to file; if not permitted (read-only FS), fall back to stdout for inspection
    wrote_to_file = False
    try:
        with out_path.open("w", encoding="utf-8") as f_out:
            for row in lines_out:
                client_id, P, total_paid, total_interest, dti, risk, rec = row
                f_out.write(f"{client_id};{P:.2f};{total_paid:.2f};{total_interest:.2f};{dti:.2f};{risk};{rec}\n")
        wrote_to_file = True
    except (PermissionError, OSError):
        for row in lines_out:
            client_id, P, total_paid, total_interest, dti, risk, rec = row
            print(f"{client_id};{P:.2f};{total_paid:.2f};{total_interest:.2f};{dti:.2f};{risk};{rec}")
        wrote_to_file = False

def main():
    parser = argparse.ArgumentParser(description="Port of LOANCALC COBOL logic to Python.")
    parser.add_argument("--input", default="INPUT.DAT", help="Input data file (default: INPUT.DAT)")
    parser.add_argument("--output", default="EXPECTED_OUTPUT.DAT", help="Output data file (default: EXPECTED_OUTPUT.DAT)")
    args = parser.parse_args()

    wrote_to_file = process(args.input, args.output)
    if wrote_to_file:
        print(f"Wrote {args.output}")
    else:
        print("Wrote to stdout (read-only FS)")

if __name__ == "__main__":
    main()
