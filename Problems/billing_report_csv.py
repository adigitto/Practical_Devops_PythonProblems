'''
GPU-hours billing report
Finance needs yesterday's GPU-hours per tenant. The usage exporter writes this CSV:
tenant,sku,gpu_count,start,end
acme,h100,8,2026-11-30T00:00:00,2026-11-30T06:00:00
acme,h100,4,2026-11-30T10:00:00,2026-11-30T12:30:00
acme,a100,2,2026-11-30T00:00:00,2026-11-30T03:00:00
globex,h100,16,2026-11-30T08:00:00,2026-11-30T09:15:00
globex,l40s,1,2026-11-30T00:00:00,2026-11-30T24:00:00
initech,h100,eight,2026-11-30T00:00:00,2026-11-30T01:00:00
initech,a100,4,2026-11-30T05:00:00,2026-11-30T04:00:00
globex,h100,8,2026-11-30T20:00:00,2026-12-01T02:00:00
Acme ,H100,2,2026-11-30T13:00:00,2026-11-30T14:00:00

Set the arguments to usage.csv --out summary.csv.
python billing_report.py usage.csv --out summary.csv [--tenant acme]

Requirements:
1.GPU-hours = gpu_count × duration in hours.
2. Normalize tenant and SKU: strip whitespace and lowercase, so Acme and H100 count as acme and h100.
3. Skip malformed rows without crashing: a bad timestamp, a non-integer gpu_count, or an end before its start. 
Print one line per skipped row to stderr with the line number and the reason.
4. Write --out with csv.DictWriter. Columns are tenant,sku,gpu_hours, sorted by tenant then SKU, with hours rounded to 2 decimals.
5. Print per-tenant totals to stdout, sorted by hours descending.
6. --tenant is optional and limits the output to one tenant.
7. Exit codes: 1 if the input file is missing, 0 otherwise.

Expected result:
tenant	sku	  gpu_hours
acme	a100	6.00
acme	h100	60.00
globex	h100	68.00

stdout shows globex 68.00, then acme 66.00.
stderr shows 3 skipped rows: lines 6, 7 and 8 of the file, counting the header as line 1.

The IDE doesn't show files your script writes. To check summary.csv, read it back and print it at the end of your script while testing.
'''

import csv
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import argparse

def main():
    pass

if "__init__" == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=str)
    parser
    main()