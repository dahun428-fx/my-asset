from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter
from openpyxl.chart import PieChart, Reference
from copy import copy

wb = Workbook()

# ── Style definitions ──
HEADER_FONT = Font(name='Arial', bold=True, color='FFFFFF', size=11)
HEADER_FILL = PatternFill('solid', fgColor='1F4E79')
SUB_HEADER_FONT = Font(name='Arial', bold=True, size=11)
SUB_HEADER_FILL = PatternFill('solid', fgColor='D6E4F0')
NORMAL_FONT = Font(name='Arial', size=10)
INPUT_FONT = Font(name='Arial', size=10, color='0000FF')
LINK_FONT = Font(name='Arial', size=10, color='008000')
CURRENCY_FMT = '#,##0;(#,##0);"-"'
PCT_FMT = '0.0%'
DATE_FMT = 'YYYY-MM-DD'
THIN_BORDER = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9'),
)
ALT_FILL = PatternFill('solid', fgColor='F2F7FB')
YELLOW_FILL = PatternFill('solid', fgColor='FFFF00')
TOTAL_FILL = PatternFill('solid', fgColor='E2EFDA')
TOTAL_FONT = Font(name='Arial', bold=True, size=11)
NEGATIVE_FONT = Font(name='Arial', size=10, color='FF0000')
POSITIVE_FONT = Font(name='Arial', size=10, color='0000FF')


def style_header_row(ws, row, max_col):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = THIN_BORDER


def style_data_rows(ws, start_row, end_row, max_col, currency_cols=None, pct_cols=None, date_cols=None):
    currency_cols = currency_cols or []
    pct_cols = pct_cols or []
    date_cols = date_cols or []
    for r in range(start_row, end_row + 1):
        fill = ALT_FILL if (r - start_row) % 2 == 1 else PatternFill()
        for c in range(1, max_col + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = NORMAL_FONT
            cell.border = THIN_BORDER
            cell.fill = fill
            if c in currency_cols:
                cell.number_format = CURRENCY_FMT
            elif c in pct_cols:
                cell.number_format = PCT_FMT
            elif c in date_cols:
                cell.number_format = DATE_FMT


def style_sub_header(ws, row, max_col, text=None):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = SUB_HEADER_FONT
        cell.fill = SUB_HEADER_FILL
        cell.border = THIN_BORDER


def auto_width(ws, max_col, min_width=12, max_width=22):
    for col in range(1, max_col + 1):
        ws.column_dimensions[get_column_letter(col)].width = min_width


def add_total_row(ws, row, label_col, label, sum_cols, start_data, end_data, max_col):
    ws.cell(row=row, column=label_col, value=label)
    for c in range(1, max_col + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = TOTAL_FONT
        cell.fill = TOTAL_FILL
        cell.border = THIN_BORDER
    for c in sum_cols:
        col_letter = get_column_letter(c)
        ws.cell(row=row, column=c, value=f'=SUM({col_letter}{start_data}:{col_letter}{end_data})')
        ws.cell(row=row, column=c).number_format = CURRENCY_FMT


# ════════════════════════════════════════════
# Sheet 1: 자산현황 (Dashboard)
# ════════════════════════════════════════════
ws1 = wb.active
ws1.title = '자산현황'

ws1.merge_cells('A1:F1')
ws1.cell(row=1, column=1, value='종합 자산현황 대시보드')
ws1['A1'].font = Font(name='Arial', bold=True, size=16, color='1F4E79')
ws1['A1'].alignment = Alignment(horizontal='center')

headers = ['자산구분', '평가금액(₩)', '비중(%)', '전월대비 증감(₩)', '전월대비 증감(%)', '메모']
for c, h in enumerate(headers, 1):
    ws1.cell(row=3, column=c, value=h)
style_header_row(ws1, 3, 6)

categories = [
    ('예적금/현금', "='예적금'!H7", '', '', '', ''),
    ('부동산', "='부동산'!F7", '', '', '', ''),
    ('주식/펀드/ETF', "='투자자산'!H7", '', '', '', ''),
]
for i, cat in enumerate(categories):
    r = 4 + i
    ws1.cell(row=r, column=1, value=cat[0])
    ws1.cell(row=r, column=2, value=cat[1])
    ws1.cell(row=r, column=2).font = LINK_FONT
    ws1.cell(row=r, column=3, value=f'=IF(B8=0,0,B{r}/B8)')

style_data_rows(ws1, 4, 6, 6, currency_cols=[2, 4], pct_cols=[3, 5])

# Total Assets row
ws1.cell(row=7, column=1, value='총 자산')
ws1.cell(row=7, column=2, value='=SUM(B4:B6)')
ws1.cell(row=7, column=3, value=1)
for c in range(1, 7):
    cell = ws1.cell(row=7, column=c)
    cell.font = TOTAL_FONT
    cell.fill = TOTAL_FILL
    cell.border = THIN_BORDER
ws1.cell(row=7, column=2).number_format = CURRENCY_FMT
ws1.cell(row=7, column=3).number_format = PCT_FMT

# Liabilities
ws1.cell(row=9, column=1, value='부채구분')
ws1.cell(row=9, column=2, value='잔액(₩)')
ws1.cell(row=9, column=3, value='비중(%)')
for c in range(1, 7):
    ws1.cell(row=9, column=c).font = HEADER_FONT
    ws1.cell(row=9, column=c).fill = PatternFill('solid', fgColor='C00000')
    ws1.cell(row=9, column=c).border = THIN_BORDER
    ws1.cell(row=9, column=c).alignment = Alignment(horizontal='center')

ws1.cell(row=10, column=1, value='대출/부채')
ws1.cell(row=10, column=2, value="='대출부채'!D7")
ws1.cell(row=10, column=2).font = LINK_FONT
ws1.cell(row=10, column=2).number_format = CURRENCY_FMT

ws1.cell(row=11, column=1, value='총 부채')
ws1.cell(row=11, column=2, value='=B10')
for c in range(1, 7):
    ws1.cell(row=11, column=c).font = TOTAL_FONT
    ws1.cell(row=11, column=c).fill = PatternFill('solid', fgColor='FCE4D6')
    ws1.cell(row=11, column=c).border = THIN_BORDER
ws1.cell(row=11, column=2).number_format = CURRENCY_FMT

# Net Worth
ws1.merge_cells('A13:B13')
ws1.cell(row=13, column=1, value='순자산 (Net Worth)')
ws1['A13'].font = Font(name='Arial', bold=True, size=14, color='1F4E79')
ws1.cell(row=13, column=3, value='=B7-B11')
ws1.cell(row=13, column=3).font = Font(name='Arial', bold=True, size=14, color='0000FF')
ws1.cell(row=13, column=3).number_format = CURRENCY_FMT
ws1.cell(row=13, column=3).border = Border(bottom=Side(style='double', color='1F4E79'))

auto_width(ws1, 6, min_width=18)
ws1.freeze_panes = 'A4'

# ════════════════════════════════════════════
# Sheet 2: 예적금 (Savings)
# ════════════════════════════════════════════
ws2 = wb.create_sheet('예적금')
headers2 = ['구분', '금융기관', '상품명', '예치금액(₩)', '이자율(%)', '예치일', '만기일', '현재평가액(₩)', '월이자수입(₩)', '메모']
for c, h in enumerate(headers2, 1):
    ws2.cell(row=1, column=c, value=h)
style_header_row(ws2, 1, 10)

sample_savings = [
    ['보통예금', '', '', 0, 0, '', '', '', '', '입출금 자유'],
    ['정기예금', '', '', 0, 0, '', '', '', '', ''],
    ['적금', '', '', 0, 0, '', '', '', '', ''],
    ['CMA', '', '', 0, 0, '', '', '', '', ''],
]
for i, row in enumerate(sample_savings):
    r = 2 + i
    for c, val in enumerate(row, 1):
        cell = ws2.cell(row=r, column=c, value=val)
        if c in [4, 8, 9]:
            cell.font = INPUT_FONT
    # 현재평가액 formula (간단히 예치금액 그대로, 사용자가 수정)
    ws2.cell(row=r, column=8, value=f'=D{r}')
    ws2.cell(row=r, column=8).font = Font(name='Arial', size=10, color='000000')
    # 월이자수입 = 예치금액 * 이자율 / 12
    ws2.cell(row=r, column=9, value=f'=IF(E{r}=0,0,D{r}*E{r}/12)')
    ws2.cell(row=r, column=9).font = Font(name='Arial', size=10, color='000000')

style_data_rows(ws2, 2, 5, 10, currency_cols=[4, 8, 9], pct_cols=[5], date_cols=[6, 7])

# Total
ws2.cell(row=7, column=1, value='합계')
ws2.cell(row=7, column=4, value='=SUM(D2:D6)')
ws2.cell(row=7, column=8, value='=SUM(H2:H6)')
ws2.cell(row=7, column=9, value='=SUM(I2:I6)')
for c in range(1, 11):
    cell = ws2.cell(row=7, column=c)
    cell.font = TOTAL_FONT
    cell.fill = TOTAL_FILL
    cell.border = THIN_BORDER
ws2.cell(row=7, column=4).number_format = CURRENCY_FMT
ws2.cell(row=7, column=8).number_format = CURRENCY_FMT
ws2.cell(row=7, column=9).number_format = CURRENCY_FMT

auto_width(ws2, 10, min_width=14)
ws2.freeze_panes = 'A2'

# ════════════════════════════════════════════
# Sheet 3: 부동산 (Real Estate)
# ════════════════════════════════════════════
ws3 = wb.create_sheet('부동산')
headers3 = ['구분', '소재지', '취득일', '취득가(₩)', '현재시가(₩)', '순자산가치(₩)', '전세/보증금(₩)', '월세수입(₩)', '관련대출잔액(₩)', '메모']
for c, h in enumerate(headers3, 1):
    ws3.cell(row=1, column=c, value=h)
style_header_row(ws3, 1, 10)

sample_re = [
    ['아파트', '', '', 0, 0, '', 0, 0, 0, ''],
    ['오피스텔', '', '', 0, 0, '', 0, 0, 0, ''],
    ['토지', '', '', 0, 0, '', 0, 0, 0, ''],
]
for i, row in enumerate(sample_re):
    r = 2 + i
    for c, val in enumerate(row, 1):
        cell = ws3.cell(row=r, column=c, value=val)
        if c in [4, 5, 7, 8, 9]:
            cell.font = INPUT_FONT
    # 순자산가치 = 현재시가 - 관련대출잔액
    ws3.cell(row=r, column=6, value=f'=E{r}-I{r}')
    ws3.cell(row=r, column=6).font = Font(name='Arial', size=10, color='000000')

style_data_rows(ws3, 2, 4, 10, currency_cols=[4, 5, 6, 7, 8, 9], date_cols=[3])

ws3.cell(row=7, column=1, value='합계')
for sc in [4, 5, 6, 7, 8, 9]:
    col_l = get_column_letter(sc)
    ws3.cell(row=7, column=sc, value=f'=SUM({col_l}2:{col_l}6)')
    ws3.cell(row=7, column=sc).number_format = CURRENCY_FMT
for c in range(1, 11):
    ws3.cell(row=7, column=c).font = TOTAL_FONT
    ws3.cell(row=7, column=c).fill = TOTAL_FILL
    ws3.cell(row=7, column=c).border = THIN_BORDER

auto_width(ws3, 10, min_width=14)
ws3.freeze_panes = 'A2'

# ════════════════════════════════════════════
# Sheet 4: 투자자산 (Investments)
# ════════════════════════════════════════════
ws4 = wb.create_sheet('투자자산')
headers4 = ['구분', '종목명', '매수일', '매수단가(₩)', '수량', '매수금액(₩)', '현재가(₩)', '평가금액(₩)', '수익률(%)', '배당수익(₩)', '메모']
for c, h in enumerate(headers4, 1):
    ws4.cell(row=1, column=c, value=h)
style_header_row(ws4, 1, 11)

sample_inv = [
    ['주식', '', '', 0, 0, '', 0, '', '', 0, ''],
    ['ETF', '', '', 0, 0, '', 0, '', '', 0, ''],
    ['펀드', '', '', 0, 0, '', 0, '', '', 0, ''],
]
for i, row in enumerate(sample_inv):
    r = 2 + i
    for c, val in enumerate(row, 1):
        cell = ws4.cell(row=r, column=c, value=val)
        if c in [4, 5, 7, 10]:
            cell.font = INPUT_FONT
    # 매수금액 = 매수단가 * 수량
    ws4.cell(row=r, column=6, value=f'=D{r}*E{r}')
    ws4.cell(row=r, column=6).font = Font(name='Arial', size=10, color='000000')
    # 평가금액 = 현재가 * 수량
    ws4.cell(row=r, column=8, value=f'=G{r}*E{r}')
    ws4.cell(row=r, column=8).font = Font(name='Arial', size=10, color='000000')
    # 수익률 = (평가금액 - 매수금액) / 매수금액
    ws4.cell(row=r, column=9, value=f'=IF(F{r}=0,0,(H{r}-F{r})/F{r})')
    ws4.cell(row=r, column=9).font = Font(name='Arial', size=10, color='000000')

style_data_rows(ws4, 2, 4, 11, currency_cols=[4, 6, 7, 8, 10], pct_cols=[9], date_cols=[3])

ws4.cell(row=7, column=1, value='합계')
for sc in [6, 8, 10]:
    col_l = get_column_letter(sc)
    ws4.cell(row=7, column=sc, value=f'=SUM({col_l}2:{col_l}6)')
    ws4.cell(row=7, column=sc).number_format = CURRENCY_FMT
# 전체 수익률
ws4.cell(row=7, column=9, value='=IF(F7=0,0,(H7-F7)/F7)')
ws4.cell(row=7, column=9).number_format = PCT_FMT
for c in range(1, 12):
    ws4.cell(row=7, column=c).font = TOTAL_FONT
    ws4.cell(row=7, column=c).fill = TOTAL_FILL
    ws4.cell(row=7, column=c).border = THIN_BORDER

auto_width(ws4, 11, min_width=14)
ws4.freeze_panes = 'A2'

# ════════════════════════════════════════════
# Sheet 5: 대출/부채 (Loans)
# ════════════════════════════════════════════
ws5 = wb.create_sheet('대출부채')
headers5 = ['구분', '금융기관', '대출금액(₩)', '잔액(₩)', '이자율(%)', '월상환액(₩)', '상환방식', '만기일', '관련자산', '메모']
for c, h in enumerate(headers5, 1):
    ws5.cell(row=1, column=c, value=h)
style_header_row(ws5, 1, 10)

sample_loans = [
    ['주택담보대출', '', 0, 0, 0, 0, '원리금균등', '', '아파트', ''],
    ['신용대출', '', 0, 0, 0, 0, '원리금균등', '', '', ''],
    ['전세대출', '', 0, 0, 0, 0, '만기일시', '', '', ''],
]
for i, row in enumerate(sample_loans):
    r = 2 + i
    for c, val in enumerate(row, 1):
        cell = ws5.cell(row=r, column=c, value=val)
        if c in [3, 4, 5, 6]:
            cell.font = INPUT_FONT

style_data_rows(ws5, 2, 4, 10, currency_cols=[3, 4, 6], pct_cols=[5], date_cols=[8])

from openpyxl.worksheet.datavalidation import DataValidation
dv_repay = DataValidation(type='list', formula1='"원리금균등,원금균등,만기일시"', allow_blank=True)
dv_repay.error = '원리금균등, 원금균등, 만기일시 중 선택하세요'
ws5.add_data_validation(dv_repay)
for r in range(2, 7):
    dv_repay.add(ws5.cell(row=r, column=7))

ws5.cell(row=7, column=1, value='합계')
for sc in [3, 4, 6]:
    col_l = get_column_letter(sc)
    ws5.cell(row=7, column=sc, value=f'=SUM({col_l}2:{col_l}6)')
    ws5.cell(row=7, column=sc).number_format = CURRENCY_FMT
for c in range(1, 11):
    ws5.cell(row=7, column=c).font = TOTAL_FONT
    ws5.cell(row=7, column=c).fill = TOTAL_FILL
    ws5.cell(row=7, column=c).border = THIN_BORDER

auto_width(ws5, 10, min_width=14)
ws5.freeze_panes = 'A2'

# ════════════════════════════════════════════
# Sheet 6: 월별현금흐름 (Monthly Cash Flow)
# ════════════════════════════════════════════
ws6 = wb.create_sheet('월별현금흐름')

months = [f'2026년 {m}월' for m in range(1, 13)]

ws6.cell(row=1, column=1, value='항목')
ws6.cell(row=1, column=1).font = HEADER_FONT
ws6.cell(row=1, column=1).fill = HEADER_FILL
for i, m in enumerate(months):
    ws6.cell(row=1, column=2 + i, value=m)
ws6.cell(row=1, column=14, value='연간합계')
style_header_row(ws6, 1, 14)

# Income section
income_items = ['급여', '부업/사업소득', '이자수입', '배당수입', '월세수입', '기타수입']
ws6.cell(row=2, column=1, value='【 수입 】')
style_sub_header(ws6, 2, 14)

for i, item in enumerate(income_items):
    r = 3 + i
    ws6.cell(row=r, column=1, value=item)
    ws6.cell(row=r, column=1).font = NORMAL_FONT
    for c in range(2, 14):
        ws6.cell(row=r, column=c, value=0)
        ws6.cell(row=r, column=c).font = INPUT_FONT
        ws6.cell(row=r, column=c).number_format = CURRENCY_FMT
        ws6.cell(row=r, column=c).border = THIN_BORDER
    # 연간합계
    col_end = get_column_letter(13)
    ws6.cell(row=r, column=14, value=f'=SUM(B{r}:M{r})')
    ws6.cell(row=r, column=14).number_format = CURRENCY_FMT
    ws6.cell(row=r, column=14).font = Font(name='Arial', size=10, color='000000')
    ws6.cell(row=r, column=14).border = THIN_BORDER

# Total Income row
total_income_row = 9
ws6.cell(row=total_income_row, column=1, value='총수입')
for c in range(1, 15):
    ws6.cell(row=total_income_row, column=c).font = TOTAL_FONT
    ws6.cell(row=total_income_row, column=c).fill = PatternFill('solid', fgColor='DAEEF3')
    ws6.cell(row=total_income_row, column=c).border = THIN_BORDER
for c in range(2, 15):
    col_l = get_column_letter(c)
    ws6.cell(row=total_income_row, column=c, value=f'=SUM({col_l}3:{col_l}8)')
    ws6.cell(row=total_income_row, column=c).number_format = CURRENCY_FMT

# Expense section
ws6.cell(row=11, column=1, value='【 지출 】')
style_sub_header(ws6, 11, 14)

expense_items = ['주거비', '식비', '교통비', '통신비', '보험료', '대출상환', '투자', '저축', '기타지출']
for i, item in enumerate(expense_items):
    r = 12 + i
    ws6.cell(row=r, column=1, value=item)
    ws6.cell(row=r, column=1).font = NORMAL_FONT
    for c in range(2, 14):
        ws6.cell(row=r, column=c, value=0)
        ws6.cell(row=r, column=c).font = INPUT_FONT
        ws6.cell(row=r, column=c).number_format = CURRENCY_FMT
        ws6.cell(row=r, column=c).border = THIN_BORDER
    ws6.cell(row=r, column=14, value=f'=SUM(B{r}:M{r})')
    ws6.cell(row=r, column=14).number_format = CURRENCY_FMT
    ws6.cell(row=r, column=14).font = Font(name='Arial', size=10, color='000000')
    ws6.cell(row=r, column=14).border = THIN_BORDER

# Total Expense row
total_expense_row = 21
ws6.cell(row=total_expense_row, column=1, value='총지출')
for c in range(1, 15):
    ws6.cell(row=total_expense_row, column=c).font = TOTAL_FONT
    ws6.cell(row=total_expense_row, column=c).fill = PatternFill('solid', fgColor='FCE4D6')
    ws6.cell(row=total_expense_row, column=c).border = THIN_BORDER
for c in range(2, 15):
    col_l = get_column_letter(c)
    ws6.cell(row=total_expense_row, column=c, value=f'=SUM({col_l}12:{col_l}20)')
    ws6.cell(row=total_expense_row, column=c).number_format = CURRENCY_FMT

# Monthly surplus
ws6.cell(row=23, column=1, value='월별 흑자/적자')
for c in range(1, 15):
    ws6.cell(row=23, column=c).font = Font(name='Arial', bold=True, size=11)
    ws6.cell(row=23, column=c).fill = PatternFill('solid', fgColor='E2EFDA')
    ws6.cell(row=23, column=c).border = THIN_BORDER
for c in range(2, 15):
    col_l = get_column_letter(c)
    ws6.cell(row=23, column=c, value=f'={col_l}{total_income_row}-{col_l}{total_expense_row}')
    ws6.cell(row=23, column=c).number_format = CURRENCY_FMT

# Cumulative surplus
ws6.cell(row=24, column=1, value='누적 흑자/적자')
ws6.cell(row=24, column=1).font = Font(name='Arial', bold=True, size=10)
ws6.cell(row=24, column=2, value='=B23')
ws6.cell(row=24, column=2).number_format = CURRENCY_FMT
ws6.cell(row=24, column=2).border = THIN_BORDER
for c in range(3, 14):
    prev_l = get_column_letter(c - 1)
    col_l = get_column_letter(c)
    ws6.cell(row=24, column=c, value=f'={prev_l}24+{col_l}23')
    ws6.cell(row=24, column=c).number_format = CURRENCY_FMT
    ws6.cell(row=24, column=c).border = THIN_BORDER
ws6.cell(row=24, column=14, value='=M24')
ws6.cell(row=24, column=14).number_format = CURRENCY_FMT
ws6.cell(row=24, column=14).border = THIN_BORDER

ws6.column_dimensions['A'].width = 16
for c in range(2, 15):
    ws6.column_dimensions[get_column_letter(c)].width = 14
ws6.freeze_panes = 'B2'

# ════════════════════════════════════════════
# Sheet 7: 자산시뮬레이션 (Simulation)
# ════════════════════════════════════════════
ws7 = wb.create_sheet('자산시뮬레이션')

ws7.merge_cells('A1:G1')
ws7.cell(row=1, column=1, value='자산 성장 시뮬레이션 (20년)')
ws7['A1'].font = Font(name='Arial', bold=True, size=14, color='1F4E79')

# Input parameters
params = [
    ('시뮬레이션 입력값', None),
    ('현재 예적금/현금', "='자산현황'!B4"),
    ('현재 투자자산', "='자산현황'!B6"),
    ('현재 부동산(순)', "='부동산'!F7"),
    ('현재 대출잔액', "='자산현황'!B10"),
    ('월 저축액', 0),
    ('월 투자액', 0),
    ('예적금 연수익률', 0.035),
    ('투자자산 연수익률', 0.07),
    ('부동산 연상승률', 0.03),
    ('물가상승률', 0.025),
]
for i, (label, val) in enumerate(params):
    r = 3 + i
    ws7.cell(row=r, column=1, value=label)
    ws7.cell(row=r, column=1).font = NORMAL_FONT
    ws7.cell(row=r, column=1).border = THIN_BORDER
    if i == 0:
        ws7.cell(row=r, column=1).font = SUB_HEADER_FONT
        ws7.cell(row=r, column=1).fill = SUB_HEADER_FILL
        ws7.cell(row=r, column=2).fill = SUB_HEADER_FILL
        continue
    ws7.cell(row=r, column=2, value=val)
    ws7.cell(row=r, column=2).border = THIN_BORDER
    if isinstance(val, str) and val.startswith('='):
        ws7.cell(row=r, column=2).font = LINK_FONT
    else:
        ws7.cell(row=r, column=2).font = INPUT_FONT
    if i in [1, 2, 3, 4, 5, 6]:
        ws7.cell(row=r, column=2).number_format = CURRENCY_FMT
    if i in [7, 8, 9, 10]:
        ws7.cell(row=r, column=2).number_format = PCT_FMT
        ws7.cell(row=r, column=2).fill = YELLOW_FILL

# Projection table
proj_headers = ['연도', '예적금(₩)', '투자자산(₩)', '부동산(₩)', '총자산(₩)', '대출잔액(₩)', '순자산(₩)', '실질순자산(₩)']
proj_row = 16
for c, h in enumerate(proj_headers, 1):
    ws7.cell(row=proj_row, column=c, value=h)
style_header_row(ws7, proj_row, 8)

# Year 0 (current)
r = proj_row + 1
ws7.cell(row=r, column=1, value=2026)
ws7.cell(row=r, column=1).number_format = '0'
ws7.cell(row=r, column=2, value='=B4')  # 예적금
ws7.cell(row=r, column=3, value='=B5')  # 투자자산
ws7.cell(row=r, column=4, value='=B6')  # 부동산
ws7.cell(row=r, column=5, value=f'=B{r}+C{r}+D{r}')  # 총자산
ws7.cell(row=r, column=6, value='=B7')  # 대출잔액
ws7.cell(row=r, column=7, value=f'=E{r}-F{r}')  # 순자산
ws7.cell(row=r, column=8, value=f'=G{r}')  # 실질순자산 (year 0)

# Years 1-20
for y in range(1, 21):
    r = proj_row + 1 + y
    prev = r - 1
    ws7.cell(row=r, column=1, value=2026 + y)
    ws7.cell(row=r, column=1).number_format = '0'
    # 예적금 = 전년예적금*(1+수익률) + 월저축*12
    ws7.cell(row=r, column=2, value=f'=B{prev}*(1+$B$10)+$B$8*12')
    # 투자자산 = 전년투자*(1+수익률) + 월투자*12
    ws7.cell(row=r, column=3, value=f'=C{prev}*(1+$B$11)+$B$9*12')
    # 부동산 = 전년부동산*(1+상승률)
    ws7.cell(row=r, column=4, value=f'=D{prev}*(1+$B$12)')
    # 총자산
    ws7.cell(row=r, column=5, value=f'=B{r}+C{r}+D{r}')
    # 대출잔액 (간단히 매년 감소, 사용자가 조정)
    ws7.cell(row=r, column=6, value=f'=MAX(0,F{prev}-$B$7*12*0.3)')
    # 순자산
    ws7.cell(row=r, column=7, value=f'=E{r}-F{r}')
    # 실질순자산 (물가상승률 반영)
    ws7.cell(row=r, column=8, value=f'=G{r}/((1+$B$13)^{y})')

style_data_rows(ws7, proj_row + 1, proj_row + 21, 8, currency_cols=[2, 3, 4, 5, 6, 7, 8])

ws7.column_dimensions['A'].width = 20
for c in range(2, 9):
    ws7.column_dimensions[get_column_letter(c)].width = 18
ws7.freeze_panes = f'A{proj_row + 1}'

# ════════════════════════════════════════════
# Sheet 8: 목표관리 (Goal Tracking)
# ════════════════════════════════════════════
ws8 = wb.create_sheet('목표관리')

ws8.merge_cells('A1:H1')
ws8.cell(row=1, column=1, value='재무 목표 관리')
ws8['A1'].font = Font(name='Arial', bold=True, size=14, color='1F4E79')

headers8 = ['목표명', '목표금액(₩)', '현재금액(₩)', '달성률(%)', '월저축액(₩)', '예상달성일', '목표일', '상태']
for c, h in enumerate(headers8, 1):
    ws8.cell(row=3, column=c, value=h)
style_header_row(ws8, 3, 8)

goals = [
    ['비상금 마련', 10000000, 0, '', 0, '', '2027-06-30', ''],
    ['주택 구입 자금', 100000000, 0, '', 0, '', '2030-12-31', ''],
    ['은퇴자금', 500000000, 0, '', 0, '', '2050-12-31', ''],
    ['자녀교육비', 50000000, 0, '', 0, '', '2040-06-30', ''],
]

for i, goal in enumerate(goals):
    r = 4 + i
    ws8.cell(row=r, column=1, value=goal[0])
    ws8.cell(row=r, column=2, value=goal[1])
    ws8.cell(row=r, column=2).font = INPUT_FONT
    ws8.cell(row=r, column=3, value=goal[2])
    ws8.cell(row=r, column=3).font = INPUT_FONT
    # 달성률
    ws8.cell(row=r, column=4, value=f'=IF(B{r}=0,0,C{r}/B{r})')
    # 월저축액
    ws8.cell(row=r, column=5, value=goal[4])
    ws8.cell(row=r, column=5).font = INPUT_FONT
    # 예상달성일: 남은금액/월저축액 = 남은 개월수
    ws8.cell(row=r, column=6, value=f'=IF(E{r}=0,"저축액 입력필요",IF(C{r}>=B{r},"달성완료",DATE(2026,5,27)+((B{r}-C{r})/E{r})*30))')
    ws8.cell(row=r, column=6).number_format = DATE_FMT
    ws8.cell(row=r, column=7, value=goal[6])
    ws8.cell(row=r, column=7).number_format = DATE_FMT
    # 상태
    ws8.cell(row=r, column=8, value=f'=IF(D{r}>=1,"달성",IF(AND(E{r}>0,F{r}<=G{r}),"진행중","지연"))')

style_data_rows(ws8, 4, 7, 8, currency_cols=[2, 3, 5], pct_cols=[4], date_cols=[6, 7])

auto_width(ws8, 8, min_width=16)
ws8.freeze_panes = 'A4'

# ── Save ──
output_path = '/Users/2302-n0214/Documents/workspaces8/my-asset/my-asset-manager.xlsx'
wb.save(output_path)
print(f'Saved to {output_path}')
