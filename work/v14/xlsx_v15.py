import openpyxl, json
from openpyxl.styles import Font, PatternFill, Alignment
src = '/mnt/user-data/attachments/dc4dd740-f8ae-5fd2-a05b-bf1a959759fb/1a28971b-2026-11-28_HORS-SUJET-Multilingue_V14.xlsx'
out = '/home/claude/livrables/2026-11-29_HORS-SUJET-Multilingue_V15.xlsx'
fx = json.load(open('/home/claude/hs-work/v14/fr_fixed.json'))
fixes = {f[0]: f for f in fx['fixes']}
wb = openpyxl.load_workbook(src)
ws = wb['Banque complète']
hl = PatternFill('solid', start_color='FFF4CC')
n = 0
for row in ws.iter_rows(min_row=2):
    f = fixes.get(row[0].value)
    if f:
        row[3].value, row[4].value = f[4], f[5]
        for c in (row[3], row[4]):
            c.fill = hl
        n += 1
c = wb.create_sheet('Corrections FR', 2)
c.append(['ID', 'Pack', 'Question A (avant)', 'Question B (avant)', 'Question A (corrigée)', 'Question B (corrigée)'])
for cell in c[1]:
    cell.font = Font(bold=True, color='FFFFFF'); cell.fill = PatternFill('solid', start_color='3B2E7E')
for f in fx['fixes']:
    c.append(f)
for col, w in zip('ABCDEF', (14, 24, 60, 60, 60, 60)):
    c.column_dimensions[col].width = w
for row in c.iter_rows(min_row=2):
    for cell in row[2:]:
        cell.alignment = Alignment(wrap_text=True, vertical='top')
c.freeze_panes = 'A2'
wb.save(out)
print('corrigées', n, '->', out)
