# MongoDB Schema (Finalized)

> Decision: MongoDB Atlas (M0) + local MongoDB Community. 컬렉션 **8개** 통합 구조.

## 공통 규칙

| 규칙 | 내용 |
|------|------|
| 데이터베이스명 | `myasset` |
| 모든 문서 공통 필드 | `userId` (string), `createdAt` (ISODate), `updatedAt` (ISODate) |
| ID 전략 | `_id`는 MongoDB ObjectId 기본 사용. 외부 노출용은 `userId` 같은 string |
| 멀티유저 준비 | 모든 컬렉션에 `userId` 필드 + 인덱스 포함 |
| 날짜 표현 | ISODate (epoch ms) — 한국 시간대(UTC+9)로 입력 |
| 통화 단위 | 모든 금액 필드는 `Number` (₩ 원), 소수점 없음 |

## 컬렉션 목록

| # | Collection | 설명 | 카디널리티 (단일 사용자 기준) |
|---|-----------|------|---------------------------|
| 1 | `users` | 사용자 프로필 | 1 |
| 2 | `assets` | 자산 통합 (savings/real_estate/investment/pension) | 5~20 |
| 3 | `liabilities` | 부채 (loan/credit/minus_account) | 1~5 |
| 4 | `cashflowSnapshots` | 월별 현금흐름 (시계열) | 월 1건씩 누적 |
| 5 | `simulations` | 시뮬레이션 가정값 (버전 관리) | 1~수십 |
| 6 | `goals` | 재무 목표 | 1~10 |
| 7 | `taxHistory` | 연말정산 이력 (연 1건) | 매년 1건씩 |
| 8 | `assetSnapshots` | 자산 스냅샷 (월말 자동) | 월 1건씩 누적 |

---

## 1) `users`

```js
{
  _id: ObjectId("..."),
  userId: "user_jdh_001",                    // unique
  name: "정다훈",
  birthDate: ISODate("1991-04-29T00:00:00+09:00"),
  email: "rubcustomer@gmail.com",
  household: {
    dependents: 0,                            // 부양가족 수
    isHouseholder: true                       // 세대주 여부
  },
  company: {
    name: "주식회사 대웅",
    joinedAt: ISODate("2025-07-01T00:00:00+09:00"),
    annualSalary: 45000000,
    role: ""
  },
  preferences: {
    primaryGoal: "은퇴자금 마련",
    riskTolerance: "moderate"
  },
  createdAt: ISODate(),
  updatedAt: ISODate()
}
```

**Indexes**
- `{ userId: 1 }` unique

---

## 2) `assets` — 통합 자산

`category` 필드로 4종 구분. 카테고리별 sparse 필드 사용.

### 공통 필드
```js
{
  _id: ObjectId,
  userId: "user_jdh_001",
  category: "savings" | "real_estate" | "investment" | "pension",
  subType: String,                            // 카테고리별 세부 종류
  institution: String,
  name: String,                                // 상품명/종목명/소재지
  amount: Number,                              // 기본 평가금액 (현재가)
  note: String,
  createdAt: ISODate,
  updatedAt: ISODate
}
```

### 카테고리별 추가 필드

**`category: "savings"`** (예적금/청약)
```js
subType: "보통예금" | "정기예금" | "적금" | "CMA" | "외화예금" | "청약저축",
interestRate: 6.0,
maturityDate: ISODate or null
```

**`category: "real_estate"`** (부동산)
```js
subType: "아파트" | "오피스텔" | "단독주택" | "상가" | "토지" | "기타",
location: "수도권",
acquiredDate: ISODate,
purchasePrice: 270000000,
marketValue: 480000000,         // = amount 와 동일하게 유지
depositReceived: 0,
monthlyRent: 0
```

**`category: "investment"`** (주식/ETF/펀드/암호화폐)
```js
subType: "주식" | "ETF" | "펀드" | "채권" | "암호화폐" | "기타",
ticker: "069500",                // KODEX 200
purchaseDate: ISODate,
purchasePrice: 35000,            // 매수단가
quantity: 200,
currentPrice: 38000,             // (currentPrice × quantity = amount)
annualDividend: 150000
```

**`category: "pension"`** (연금자산)
```js
subType: "개인형 IRP" | "회사 퇴직연금(DC)" | "회사 퇴직연금(DB)"
       | "연금저축펀드" | "연금저축보험" | "국민연금(예상수령)" | "기타",
monthlyContribution: 312500,
expectedPayoutAge: 65,
expectedMonthlyPayout: 1167000   // 국민연금 같은 경우 사용
```

**Indexes**
- `{ userId: 1, category: 1 }`
- `{ userId: 1, updatedAt: -1 }`

---

## 3) `liabilities` — 부채

```js
{
  _id: ObjectId,
  userId: "user_jdh_001",
  type: "주택담보대출" | "신용대출" | "전세대출" | "마이너스통장" | "카드론" | "기타",
  institution: String,
  principal: 0,                                // 원금
  balance: 187917517,                          // 현재 잔액
  interestRate: 3.8,
  monthlyPayment: 770594,
  repaymentType: "원리금균등" | "원금균등" | "만기일시" | "거치식",
  maturityDate: ISODate,
  linkedAssetId: ObjectId or null,             // 주담대 → 부동산 연결
  note: "",
  createdAt: ISODate,
  updatedAt: ISODate
}
```

**Indexes**
- `{ userId: 1 }`
- `{ userId: 1, type: 1 }`

---

## 4) `cashflowSnapshots` — 월별 현금흐름 (이력 보존)

매월 1건씩 누적. `period`로 조회.

```js
{
  _id: ObjectId,
  userId: "user_jdh_001",
  period: "2026-05",                            // YYYY-MM
  income: {
    급여: 3200000,
    "부업/사업소득": 0,
    이자수입: 60000,
    배당수입: 0,
    월세수입: 0,
    기타수입: 0
  },
  expense: {
    "주거비(관리비+가스)": 150000,
    생활비: 500000,
    교통비: 90000,
    "통신비(인터넷+핸드폰)": 114000,
    "구독료(넷플릭스/유튜브/쿠팡/신세계/배민)": 39000,
    보험료: 75190,
    "부모님 용돈": 200000,
    "교육/자기계발(AI 등)": 200000,
    대출상환: 970594,
    투자: 0,
    저축: 700000,
    일반소비: 200000
  },
  totals: {
    income: 3260000,
    expense: 3238784,
    surplus: 21216,
    savingsRate: 0.65                          // (저축+투자) / 수입
  },
  note: "",
  createdAt: ISODate,
  updatedAt: ISODate
}
```

**Indexes**
- `{ userId: 1, period: -1 }` unique
- (선택) 향후 Time Series Collection 전환 가능 (`timeField: "createdAt"`, `metaField: "userId"`)

---

## 5) `simulations` — 시뮬레이션 가정값 (버전 관리)

```js
{
  _id: ObjectId,
  userId: "user_jdh_001",
  version: 3,
  active: true,                                 // 현재 사용 중 (한 번에 1개만 true)
  assumptions: {
    savingsReturn: 3.5,                        // %
    investmentReturn: 7.0,
    realEstateAppreciation: 3.0,
    inflation: 2.5,
    years: 30
  },
  label: "2026 보수적 시나리오",
  createdAt: ISODate
}
```

**Indexes**
- `{ userId: 1, active: 1 }` (filter: `active: true`)
- `{ userId: 1, version: -1 }`

---

## 6) `goals`

```js
{
  _id: ObjectId,
  userId: "user_jdh_001",
  name: "은퇴자금 마련",
  targetAmount: 1000000000,
  currentAmount: 16551541,
  monthlyContribution: 700000,
  targetDate: ISODate("2056-12-31"),
  status: "active" | "achieved" | "paused" | "abandoned",
  priority: 1,                                  // 우선순위 (낮을수록 중요)
  note: "",
  createdAt: ISODate,
  updatedAt: ISODate
}
```

**Indexes**
- `{ userId: 1, status: 1, priority: 1 }`

---

## 7) `taxHistory` — 연말정산 이력

```js
{
  _id: ObjectId,
  userId: "user_jdh_001",
  year: 2025,
  company: "1~6월 이전직장 / 7~12월 대웅",
  period: "2025.01.01~12.31",
  income: {
    salary: 37067838,
    bonus: 5625000,
    taxFreeMeal: 1000000,
    total: 43692838
  },
  deductions: {
    nationalPension: 1665330,
    healthInsurance: 1757990,
    employmentInsurance: 384180
  },
  spending: {
    creditCard: 35863001,
    debitCard: 0,
    cashReceipt: 0,
    total: 35863001
  },
  expenses: {
    insurancePremium: 967840,
    medical: 608425,
    donation: 100000
  },
  tax: {
    determined: 508430,
    refundAmount: 517190,                       // 양수=환급, 음수=추징
    smbYouthReduction: 0
  },
  sourcePdfHash: "sha256:abc123...",            // PDF 추적용 (재추출 시 중복 방지)
  note: "대웅 이직 + 청년감면 종료",
  createdAt: ISODate
}
```

**Indexes**
- `{ userId: 1, year: 1 }` unique

---

## 8) `assetSnapshots` — 자산 스냅샷 (월말 자동)

매월말 자동 생성. 시계열로 자산 추이 분석에 사용.

```js
{
  _id: ObjectId,
  userId: "user_jdh_001",
  snapshotDate: ISODate("2026-05-31T23:59:59+09:00"),
  period: "2026-05",                            // YYYY-MM (조회용)
  totalAssets: 517171541,
  totalLiabilities: 224300035,
  netWorth: 292871506,
  debtRatio: 0.4338,
  breakdown: {
    savings: 17820000,
    realEstate: 480000000,
    investments: 2500000,
    pension: 16851541
  },
  realEstateEquity: 292082483,                  // 시가 - 주담대
  createdAt: ISODate
}
```

**Indexes**
- `{ userId: 1, period: -1 }` unique
- `{ userId: 1, snapshotDate: -1 }`
- (시계열 컬렉션 권장) `db.createCollection("assetSnapshots", { timeseries: { timeField: "snapshotDate", metaField: "userId", granularity: "hours" } })`

---

## JSON ↔ MongoDB 매핑

| 현재 `data.json` 경로 | MongoDB 컬렉션 |
|--------------------|--------------|
| `savings[]` | `assets` (category: "savings") |
| `real_estate[]` | `assets` (category: "real_estate") |
| `investments[]` | `assets` (category: "investment") |
| `pension[]` | `assets` (category: "pension") |
| `loans[]` | `liabilities` |
| `cashflow.{income,expense}` | `cashflowSnapshots` (period 부여) |
| `simulation` | `simulations` (active=true 1건) |
| `goals[]` | `goals` |
| 현재 `history.json` | `taxHistory` (year별 1 문서) |

자산 스냅샷(`assetSnapshots`)은 신규 — 마이그레이션 시 현재값 1건 생성, 이후 매월말 자동 생성.

---

## 공통 쿼리 예시 (pymongo)

```python
# 현재 사용자의 모든 자산 조회
db.assets.find({"userId": "user_jdh_001"})

# 카테고리별 자산 합계
db.assets.aggregate([
    {"$match": {"userId": "user_jdh_001"}},
    {"$group": {"_id": "$category", "total": {"$sum": "$amount"}}}
])

# 최신 6개월 현금흐름
db.cashflowSnapshots.find(
    {"userId": "user_jdh_001"}
).sort("period", -1).limit(6)

# 활성 시뮬레이션 가정값
db.simulations.find_one({"userId": "user_jdh_001", "active": True})

# 활성 목표만
db.goals.find({"userId": "user_jdh_001", "status": "active"}).sort("priority", 1)

# 자산 추이 (시계열)
db.assetSnapshots.find(
    {"userId": "user_jdh_001"}
).sort("snapshotDate", 1)

# 6년 연말정산 모두
db.taxHistory.find({"userId": "user_jdh_001"}).sort("year", 1)
```

---

## 환경 분리

```bash
# .env (로컬 개발)
MONGODB_URI=mongodb://localhost:27017/myasset
MONGODB_DB=myasset
DEFAULT_USER_ID=user_jdh_001

# .env.production (Atlas)
MONGODB_URI=mongodb+srv://<user>:<pwd>@cluster0.xxxxx.mongodb.net/myasset?retryWrites=true&w=majority
MONGODB_DB=myasset
DEFAULT_USER_ID=user_jdh_001
```

같은 코드가 두 환경 모두에서 동작 (URI만 환경변수로 분기).

---

## 보안 권고

- **민감 필드** (`birthDate`, `email`): 단일 사용자 단계에서는 노출 OK, 멀티유저 전환 시 마스킹/암호화
- **MongoDB Atlas 접근**: IP Allowlist 사용 + Database User 비밀번호 강력하게
- **백업**: Atlas M0도 일 1회 자동 스냅샷, 별도 mongodump 권장 (주 1회 cron)
- **연말정산 PDF**: 별도 안전한 곳에 보관 (S3/iCloud Drive). `sourcePdfHash`로 중복 추출 방지

---

## 마이그레이션 후 정리

1. 마이그레이션 검증 후 `data.json` → `data.json.backup` 백업
2. `app.py`의 `load_data()` / `save_data()` → `pymongo` 호출로 교체
3. 새 로직: `db.cashflowSnapshots.find_one({"period": "2026-05"})` (월별 자동 분리)
4. `history.json` → `taxHistory` 컬렉션 이관 후 파일 보관용
