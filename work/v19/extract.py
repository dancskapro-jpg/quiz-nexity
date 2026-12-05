import openpyxl, json, sys
f = '/mnt/user-data/attachments/dc4dd740-f8ae-5fd2-a05b-bf1a959759fb/01a0c669-2026-12-05_HORS-SUJET-Multilingue_V19.xlsx'
wb = openpyxl.load_workbook(f, read_only=True)
out = {}
for n in wb.sheetnames:
    ws = wb[n]
    rows = list(ws.iter_rows(values_only=True))
    out[n] = rows
    print(n, len(rows), rows[0][:12] if rows else None, flush=True)
json.dump(out, open('/home/claude/hs-work/v19/raw.json', 'w'), ensure_ascii=False, default=str)
