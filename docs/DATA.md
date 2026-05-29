# Data Schemas

## `data.json` — 현재 자산 스냅샷

8개 최상위 키. 모두 필수. 누락 시 `DEFAULT_DATA`로 보완됨.

### 1) `savings: []` — 예적금/청약
```jsonc
{
  "type": "정기예금|보통예금|적금|CMA|외화예금",
  "institution": "신한은행",
  "product": "청년도약계좌",
  "amount": 11200000,           // ₩ 원
  "interest_rate": 6.0,          // %
  "maturity_date": "2030-12-31", // YYYY-MM-DD or ""
  "note": "비과세 / 정부기여금"
}
```

### 2) `real_estate: []` — 부동산
```jsonc
{
  "type": "아파트|오피스텔|단독주택|상가|토지|기타",
  "location": "수도권",
  "acquired_date": "2019-01-01",
  "purchase_price": 270000000,
  "market_value": 480000000,
  "deposit_received": 0,         // 받은 보증금 (월세 임대 시)
  "monthly_rent": 0,             // 월세 수입
  "loan_balance": 187917517,     // 이 부동산에 묶인 대출 잔액
  "note": "거주중 (자가)"
}
```

### 3) `investments: []` — 주식/펀드/ETF
```jsonc
{
  "type": "주식|ETF|펀드|채권|암호화폐|기타",
  "name": "KODEX 200",
  "purchase_date": "2024-03-01",
  "purchase_price": 35000,       // 매수단가
  "quantity": 200,
  "current_price": 38000,
  "annual_dividend": 150000,
  "note": ""
}
```

### 4) `pension: []` — 연금자산 (신규 카테고리)
```jsonc
{
  "type": "개인형 IRP|회사 퇴직연금(DC)|회사 퇴직연금(DB)|연금저축펀드|연금저축보험|국민연금(예상수령)|기타",
  "institution": "",
  "product": "개인형 IRP 계좌",
  "balance": 13351541,           // 현재 평가금액
  "monthly_contribution": 0,     // 월 납입액
  "expected_payout_age": 65,
  "note": "현재 평가금액"
}
```

### 5) `loans: []` — 대출/부채
```jsonc
{
  "type": "주택담보대출|신용대출|전세대출|마이너스통장|카드론|기타",
  "institution": "",
  "principal": 0,
  "balance": 187917517,
  "interest_rate": 3.8,
  "monthly_payment": 770594,
  "repayment_type": "원리금균등|원금균등|만기일시|거치식",
  "maturity_date": "",
  "note": ""
}
```

### 6) `cashflow: {}` — 월별 현금흐름

```jsonc
{
  "income": {
    "급여": 3200000,
    "부업/사업소득": 0,
    "이자수입": 60000,
    "배당수입": 0,
    "월세수입": 0,
    "기타수입": 0
  },
  "expense": {
    "주거비(관리비+가스)": 150000,
    "생활비": 500000,
    "교통비": 90000,
    "통신비(인터넷+핸드폰)": 114000,
    "구독료(넷플릭스/유튜브/쿠팡/신세계/배민)": 39000,
    "보험료": 75190,
    "부모님 용돈": 200000,
    "교육/자기계발(AI 등)": 200000,
    "대출상환": 970594,
    "투자": 0,
    "저축": 700000,
    "일반소비": 200000
  }
}
```

**Note**: dict 키는 자유. UI는 `cf["expense"].keys()`를 iterate해서 동적 렌더링.

### 7) `simulation: {}` — 자산 시뮬레이션 가정값
```jsonc
{
  "savings_return": 3.5,             // 예적금 수익률 (%)
  "investment_return": 7.0,
  "real_estate_appreciation": 3.0,
  "inflation": 2.5,
  "years": 30                         // 시뮬 기간
}
```

### 8) `goals: []` — 재무 목표
```jsonc
{
  "name": "은퇴자금 마련",
  "target_amount": 1000000000,
  "current_amount": 16551541,
  "monthly_contribution": 700000,
  "target_date": "2056-12-31"
}
```

---

## `history.json` — 연말정산 6년 이력

연도(`"2020"~"2025"`)를 키로 하는 dict.

### 연도별 schema
```jsonc
{
  "<year>": {
    "company": "주식회사 대웅",
    "period": "2025.01.01~12.31",
    "income": {
      "salary": 37067838,         // 급여
      "bonus": 5625000,            // 상여
      "tax_free_meal": 1000000,    // 비과세 식대
      "total": 43692838            // 합계 (salary + bonus + meal)
    },
    "deductions": {
      "national_pension": 1665330,
      "health_insurance": 1757990,
      "employment_insurance": 384180
    },
    "spending": {
      "credit_card": 35863001,
      "debit_card": 0,
      "cash_receipt": 0,
      "total": 35863001
    },
    "expenses": {
      "insurance_premium": 967840,  // 보장성 보험료
      "medical": 608425,             // 의료비 사용액(실손 차감 전)
      "donation": 100000             // 기부금
    },
    "tax": {
      "determined": 508430,          // 결정세액
      "refund_amount": 517190,       // 환급액 (음수면 추징)
      "smb_youth_reduction": 0       // 중소기업청년감면 (절세액)
    },
    "note": "메모"
  }
}
```

### 데이터 출처

`/Users/2302-n0214/Documents/연말/` 폴더의 PDF 파일들:
- `2020_연말정산.pdf` ~ `2024_연말정산.pdf` — 근로소득 원천징수영수증 (3쪽)
- `정다훈(910429)-2020년도자료.pdf` ~ `2024년도자료.pdf` — 홈택스 소득·세액공제 증명서류 (9~10쪽)
- `6467d324-4bf8-4098-afbb-a04c87e0ee66.pdf` — 2025년 원천징수영수증

### 추출 매핑 (영수증 → JSON)

| 영수증 필드 | JSON 경로 |
|-----------|---------|
| (16) 계 / 총급여 | `income.salary` + `income.bonus` |
| (18-40) 비과세 식대 | `income.tax_free_meal` |
| (31) 국민연금보험료 | `deductions.national_pension` |
| (33) 건강보험료 | `deductions.health_insurance` |
| (33) 고용보험료 | `deductions.employment_insurance` |
| 신용카드 사용액 (3쪽) | `spending.credit_card` |
| 직불카드 사용액 (3쪽) | `spending.debit_card` |
| 현금영수증 사용액 (3쪽) | `spending.cash_receipt` |
| (61/60) 보장성 보험료 공제대상금액 | `expenses.insurance_premium` |
| (62/61) 의료비 공제대상금액 | `expenses.medical` |
| (64/65) 기부금 공제대상금액 | `expenses.donation` |
| (72/71) 결정세액 | `tax.determined` |
| (77/76) 차감징수세액 (양수=환급) | `tax.refund_amount` |
| (52/53) 중소기업청년감면 세액감면 | `tax.smb_youth_reduction` |

## 안전 규칙

- `data.json`은 **사용자가 "저장" 누를 때만** 쓰기. 외부 편집 후 브라우저 새로고침 필요.
- `history.json`은 **읽기 전용**. UI에서 수정 안 됨.
- 둘 다 **개인정보 포함** — 절대 commit/공개 금지.
