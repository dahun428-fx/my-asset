# MongoDB Atlas 셋업 + 마이그레이션 가이드

## 1단계 ─ MongoDB Atlas 무료 클러스터 생성 (5분)

### 1.1 회원가입
[**https://www.mongodb.com/cloud/atlas/register**](https://www.mongodb.com/cloud/atlas/register) 에서 가입
- Google 계정으로 가입 가능 (가장 빠름)

### 1.2 무료 클러스터 만들기
1. "Build a Database" 클릭
2. **M0 FREE** 선택 (512MB, 영구 무료)
3. Provider: **AWS** / Region: **Seoul (ap-northeast-2)** 권장
4. Cluster Name: `Cluster0` (기본값 그대로)
5. "Create" — 약 1~3분 대기

### 1.3 데이터베이스 사용자 생성
- 좌측 메뉴 → **Database Access** → "Add New Database User"
- Authentication Method: **Password**
- Username: `myasset` (또는 원하는 이름)
- Password: **자동 생성** 클릭 → 안전한 곳에 복사해두기
- Built-in Role: **Read and write to any database**
- "Add User"

### 1.4 네트워크 접근 허용
- 좌측 메뉴 → **Network Access** → "Add IP Address"
- 옵션 A (편함): **Allow Access from Anywhere** (`0.0.0.0/0`)
- 옵션 B (안전): **Add Current IP Address** (현재 IP만)
- "Confirm"

### 1.5 연결 URI 받기
- Database 페이지 → Cluster0 → **Connect** → "Drivers"
- Driver: **Python** / Version: **3.12 or later**
- 표시되는 URI 복사 (예시):
  ```
  mongodb+srv://myasset:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
  ```
- `<password>`를 1.3에서 받은 비밀번호로 치환
- 끝부분에 `/myasset` 추가 (DB 이름 명시):
  ```
  mongodb+srv://myasset:실제비밀번호@cluster0.xxxxx.mongodb.net/myasset?retryWrites=true&w=majority&appName=Cluster0
  ```

---

## 2단계 ─ 환경 변수 설정

프로젝트 루트에 `.env` 파일 생성:

```bash
cp .env.example .env
```

`.env` 파일 편집해서 `MONGODB_URI`에 1.5에서 만든 URI 붙여넣기:

```bash
MONGODB_URI=mongodb+srv://myasset:실제비밀번호@cluster0.xxxxx.mongodb.net/myasset?retryWrites=true&w=majority&appName=Cluster0
MONGODB_DB=myasset
USER_NAME=정다훈
```

> ⚠️ `.env`는 `.gitignore`에 있어 commit 안 됩니다. 그래도 안전한 곳에 백업해두세요.

---

## 3단계 ─ 마이그레이션 실행

```bash
cd /Users/2302-n0214/Documents/workspaces8/my-asset
uv run python migrate.py
```

### 정상 출력 예시
```
🔧 Migration starting
   DB:       myasset
   userId:   u_a1b2c3d4_5e6f7g8h9i0j
   period:   2026-05

✅ MongoDB 연결 성공

→ users
→ assets (savings + real_estate + investment + pension)
→ liabilities
→ cashflowSnapshots [2026-05]
→ simulations (active version)
→ goals
→ taxHistory (6 years)
→ assetSnapshots [2026-05]

→ creating indexes

✅ Migration complete

   userId:        u_a1b2c3d4_5e6f7g8h9i0j
   period:        2026-05
   total assets:  ₩517,171,541
   total liab:    ₩224,300,035
   net worth:     ₩292,871,506
   debt ratio:    43.38%

   ── 컬렉션 문서 수 ──
   users                      1
   assets                     8
   liabilities                3
   cashflowSnapshots          1
   simulations                1
   goals                      3
   taxHistory                 6
   assetSnapshots             1
```

---

## 4단계 ─ Atlas에서 데이터 확인

1. Atlas 콘솔 → Database → Cluster0 → **Browse Collections**
2. 좌측에 `myasset` 데이터베이스가 보이고, 8개 컬렉션이 나열됨
3. 각 컬렉션 클릭해서 문서 확인 가능

또는 MongoDB Compass (무료 GUI) 다운로드:
- [https://www.mongodb.com/products/compass](https://www.mongodb.com/products/compass)
- 위 URI로 연결

---

## 트러블슈팅

### `MongoDB 연결 실패`
- IP가 Network Access에 등록되어 있는지 확인 (1.4 단계)
- 비밀번호가 URI에 정확히 들어갔는지 (`<password>` 그대로면 안 됨)
- 비밀번호에 `@`, `:`, `/` 같은 특수문자가 있다면 URL 인코딩 필요

### `pymongo.errors.OperationFailure: bad auth`
- Database User의 Role이 `readWrite` 이상인지 확인 (1.3 단계)

### `재실행 시 중복 데이터 생기지 않나?`
- 안 생깁니다. `userId`가 deterministic이라 같은 이름 → 같은 ID
- `replace_one(upsert=True)` / `delete_many` 패턴이라 idempotent

### `userId 변경하고 싶음`
- `.env`의 `USER_NAME` 변경 후 다시 실행 — 새 userId로 새 데이터셋 생성됨
- 이전 데이터는 그대로 남음 (수동 삭제 필요)

---

## 마이그레이션 이후

### 옵션 A — 즉시 `app.py`를 DB로 전환
`load_data()` / `save_data()`를 pymongo 호출로 교체. 별도 작업 필요.

### 옵션 B — `data.json` 유지 + DB는 백업/분석용
앱은 그대로 JSON 쓰고, DB는 시계열 누적용. 매월 마이그레이션 재실행.

### 옵션 C — 점진적 전환
일부 페이지만 DB로 (예: 연도별 이력은 DB, 나머지는 JSON).

→ 어느 방향이 좋을지는 마이그레이션 검증 후 결정.

---

## 백업 권장

Atlas M0도 일 1회 자동 스냅샷을 제공하지만, 수동 백업도 추천:

```bash
# mongodump 설치 (homebrew)
brew install mongodb-database-tools

# 백업 (Atlas → 로컬 디렉토리)
mongodump --uri="$MONGODB_URI" --out=./backup/$(date +%Y%m%d)

# 복원
mongorestore --uri="$MONGODB_URI" ./backup/20260528
```
