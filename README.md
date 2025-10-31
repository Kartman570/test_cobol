# Financial Loan Analyzer (COBOL Test Project)

### Description
Legacy COBOL program that reads client financial data from a text file,
calculates monthly loan payments, interest, insurance, and evaluates
risk/recommendation levels.  
Used as a migration benchmark for neural code transformation systems.

---

### Prerequisites
- **GnuCOBOL** 3.x+

macOS (Homebrew):
```bash
brew install gnucobol
```

### Build
```bash
cobc -x LOANCALC.cbl -o loan_calc
```

### Run
```bash
./loan_calc
```

Program reads from `INPUT.DAT` and writes to `OUTPUT.DAT` in the project root.

### Verify against reference output
```bash
diff -u test/EXPECTED_OUTPUT.DAT OUTPUT.DAT || true
```

Expected sample output format (space-separated):
```
CLIENT_ID MONTHLY_PAYMENT TOTAL_PAID TOTAL_INTEREST DTI RISK  RECOMMENDATION
```