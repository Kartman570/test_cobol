       IDENTIFICATION DIVISION.
       PROGRAM-ID. LOANCALC.

       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT INPUT-FILE  ASSIGN TO "INPUT.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT OUTPUT-FILE ASSIGN TO "OUTPUT.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.

       DATA DIVISION.
       FILE SECTION.
       FD  INPUT-FILE.
       01  INPUT-LINE            PIC X(200).
       FD  OUTPUT-FILE.
       01  OUTPUT-LINE           PIC X(200).

       WORKING-STORAGE SECTION.
       77  EOF                   PIC X(3) VALUE "NO".

       01  WS-FIELDS.
           05 WS-CLIENT-ID       PIC X(10).
           05 WS-MI-X            PIC X(32).
           05 WS-LA-X            PIC X(32).
           05 WS-LT-X            PIC X(32).
           05 WS-IR-X            PIC X(32).
           05 WS-ISR-X           PIC X(32).
           05 WS-ED-X            PIC X(32).
           05 WS-AGE-X           PIC X(32).
           05 WS-CS-X            PIC X(32).

       01  WS-NUMS.
           05 WS-MI              PIC 9(7)V99 COMP-3 VALUE 0.
           05 WS-LA              PIC 9(7)V99 COMP-3 VALUE 0.
           05 WS-LT              PIC 9(4)V99 COMP-3 VALUE 0.
           05 WS-IR              PIC 9(4)V99 COMP-3 VALUE 0.
           05 WS-ISR             PIC 9(4)V99 COMP-3 VALUE 0.
           05 WS-ED              PIC 9(7)V99 COMP-3 VALUE 0.
           05 WS-AGE-N           PIC 9(3)V99 COMP-3 VALUE 0.
           05 WS-CS              PIC 9(4)V99 COMP-3 VALUE 0.

       77  R                     PIC 9(7)V999999 COMP-3 VALUE 0.
       77  P                     PIC 9(9)V99     COMP-3 VALUE 0.
       77  N                     PIC 9(5)        COMP-3 VALUE 0.
       77  INS-PAYMENT           PIC 9(9)V99     COMP-3 VALUE 0.
       77  TOTAL-PAID            PIC 9(11)V99    COMP-3 VALUE 0.
       77  TOTAL-INTEREST        PIC 9(11)V99    COMP-3 VALUE 0.
       77  DTI                   PIC 9(3)V99     COMP-3 VALUE 0.
       77  TEMP1                 PIC 9(11)V9999  COMP-3 VALUE 0.
       77  TEMP2                 PIC 9(11)V9999  COMP-3 VALUE 0.

       77  RISK-LEVEL            PIC X(6)  VALUE SPACES.
       77  RECOMMENDATION        PIC X(40) VALUE SPACES.

       01  WS-OUT-DISPLAY.
           05 WS-PAYMENT-ED      PIC Z(7).99.
           05 WS-TOTAL-PAID-ED   PIC Z(7).99.
           05 WS-TOTAL-INT-ED    PIC Z(7).99.
           05 WS-DTI-ED          PIC 9(1).99.

       01  WS-OUT-TEXT.
           05 WS-PAYMENT-TXT     PIC X(16).
           05 WS-TOTAL-PAID-TXT  PIC X(16).
           05 WS-TOTAL-INT-TXT   PIC X(16).
           05 WS-DTI-TXT         PIC X(8).

       77  OUT-LEN               PIC 9(4) VALUE 1.
       77  LEAD                  PIC 9(4) VALUE 0.
       77  TRAIL                 PIC 9(4) VALUE 0.
       77  LEN                   PIC 9(4) VALUE 0.
       77  LEN-PAY               PIC 9(4) VALUE 0.
       77  LEN-TPAID             PIC 9(4) VALUE 0.
       77  LEN-TINT              PIC 9(4) VALUE 0.
       77  LEN-DTI               PIC 9(4) VALUE 0.

       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN INPUT INPUT-FILE
                OUTPUT OUTPUT-FILE
           PERFORM UNTIL EOF = "YES"
               READ INPUT-FILE
                   AT END MOVE "YES" TO EOF
                   NOT AT END PERFORM PROCESS-CLIENT
               END-READ
           END-PERFORM
           CLOSE INPUT-FILE OUTPUT-FILE
           STOP RUN.

       PROCESS-CLIENT.
           PERFORM PARSE-LINE
           COMPUTE R = WS-IR / 12.00 / 100.00
           MOVE WS-LT TO N
           IF WS-IR = 0
               COMPUTE P = WS-LA / N
           ELSE
               COMPUTE TEMP1 = (1.00 + R) ** N
               COMPUTE TEMP2 = TEMP1 - 1.00
               COMPUTE P = WS-LA * (R * TEMP1) / TEMP2
           END-IF
           COMPUTE INS-PAYMENT = WS-LA * WS-ISR / 100.00
           COMPUTE P = P + INS-PAYMENT
           COMPUTE TOTAL-PAID     ROUNDED = P * N
           COMPUTE TOTAL-INTEREST ROUNDED = TOTAL-PAID - WS-LA
           COMPUTE DTI            ROUNDED = (P + WS-ED) / WS-MI
           PERFORM DETERMINE-RISK
           PERFORM WRITE-OUTPUT.

       DETERMINE-RISK.
           IF DTI > 0.6
               MOVE "HIGH  " TO RISK-LEVEL
               MOVE "Loan declined due to high debt ratio"
                    TO RECOMMENDATION
           ELSE
               IF WS-CS < 500 OR WS-AGE-N < 21 OR WS-AGE-N > 65
                   MOVE "MEDIUM" TO RISK-LEVEL
                   MOVE "Loan requires manual review"
                        TO RECOMMENDATION
               ELSE
                   MOVE "LOW   " TO RISK-LEVEL
                   MOVE "Loan approved" TO RECOMMENDATION
               END-IF
           END-IF.

       WRITE-OUTPUT.
           MOVE SPACES TO OUTPUT-LINE
           MOVE 1 TO OUT-LEN
           MOVE P              TO WS-PAYMENT-ED
           MOVE TOTAL-PAID     TO WS-TOTAL-PAID-ED
           MOVE TOTAL-INTEREST TO WS-TOTAL-INT-ED
           MOVE DTI            TO WS-DTI-ED


           MOVE 1 TO OUT-LEN
           STRING FUNCTION TRIM(WS-CLIENT-ID)
                  ";"
                  FUNCTION TRIM(WS-PAYMENT-ED)
                  ";"
                  FUNCTION TRIM(WS-TOTAL-PAID-ED)
                  ";"
                  FUNCTION TRIM(WS-TOTAL-INT-ED)
                  ";"
                  FUNCTION TRIM(WS-DTI-ED)
                  ";"
                  FUNCTION TRIM(RISK-LEVEL)
                  ";"
                  FUNCTION TRIM(RECOMMENDATION)
             DELIMITED BY SIZE
             INTO OUTPUT-LINE
             WITH POINTER OUT-LEN
           END-STRING
           WRITE OUTPUT-LINE
           DISPLAY OUTPUT-LINE.

       PARSE-LINE.
           UNSTRING FUNCTION TRIM(INPUT-LINE)
               DELIMITED BY SPACE
               INTO WS-CLIENT-ID
                    WS-MI-X
                    WS-LA-X
                    WS-LT-X
                    WS-IR-X
                    WS-ISR-X
                    WS-ED-X
                    WS-AGE-X
                    WS-CS-X
           END-UNSTRING
           MOVE FUNCTION NUMVAL(WS-MI-X)  TO WS-MI
           MOVE FUNCTION NUMVAL(WS-LA-X)  TO WS-LA
           MOVE FUNCTION NUMVAL(WS-LT-X)  TO WS-LT
           MOVE FUNCTION NUMVAL(WS-IR-X)  TO WS-IR
           MOVE FUNCTION NUMVAL(WS-ISR-X) TO WS-ISR
           MOVE FUNCTION NUMVAL(WS-ED-X)  TO WS-ED
           MOVE FUNCTION NUMVAL(WS-AGE-X) TO WS-AGE-N
           MOVE FUNCTION NUMVAL(WS-CS-X)  TO WS-CS.
