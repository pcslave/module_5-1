# 로그인/회원가입 시스템 구현 계획

## 프로젝트 개요

풀스택 웹 애플리케이션에 JWT 기반 인증 시스템을 구축합니다.
- **Backend**: FastAPI + SQLAlchemy + SQLite
- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS
- **인증 방식**: JWT 토큰 (localStorage 저장)

## 현재 상태

### Backend
- 기본 CRUD 구조만 존재 (Example 모델)
- User 모델 및 인증 로직 없음
- 인증 패키지 미설치

### Frontend
- 홈페이지만 존재
- 로그인/회원가입 페이지 없음
- Auth Context 및 보호된 라우트 없음

## 구현 순서

### Phase 1: Database Layer (db-agent)

**목적**: User 모델 및 CRUD 함수 구현

**필요 패키지 설치**:
```bash
cd backend
.venv\Scripts\activate
pip install passlib[bcrypt]==1.7.4 python-jose[cryptography]==3.3.0 bcrypt==4.1.2
pip freeze > requirements.txt
```

**생성할 파일**:
1. `backend/app/models/user.py`
   - User 테이블: id, username (unique), email (unique), password_hash, created_at
   - SQLAlchemy ORM 모델 정의

2. `backend/app/crud/` 디렉토리 생성

3. `backend/app/crud/__init__.py`

4. `backend/app/crud/user.py`
   - `create_user(db, username, email, password_hash)` - 사용자 생성
   - `get_user_by_email(db, email)` - 이메일로 조회
   - `get_user_by_username(db, username)` - 유저네임으로 조회
   - `get_user_by_id(db, user_id)` - ID로 조회

**수정할 파일**:
- `backend/app/models/__init__.py` - User 모델 export 추가

**검증 방법**:
- 백엔드 서버 실행 후 `app.db`에 `users` 테이블 생성 확인
- 유니크 제약조건 (username, email) 동작 확인

---

### Phase 2: Backend API Layer (be-agent)

**목적**: 인증 API 엔드포인트 및 보안 기능 구현

**생성할 파일**:

1. `backend/app/schemas/auth.py`
   - `UserCreate`: 회원가입 요청 (username, email, password)
   - `UserLogin`: 로그인 요청 (email, password)
   - `UserResponse`: 사용자 정보 응답 (id, username, email, created_at)
   - `Token`: JWT 토큰 응답 (access_token, token_type)
   - `TokenData`: 토큰 페이로드 (user_id)

2. `backend/app/services/` 디렉토리 생성

3. `backend/app/services/__init__.py`

4. `backend/app/services/auth.py`
   - `hash_password(password)` - bcrypt로 비밀번호 해싱
   - `verify_password(plain, hashed)` - 비밀번호 검증
   - `create_access_token(data, expires_delta)` - JWT 생성
   - `decode_access_token(token)` - JWT 검증/디코딩
   - 설정: SECRET_KEY, ALGORITHM (HS256), ACCESS_TOKEN_EXPIRE_MINUTES (30)

5. `backend/app/dependencies/` 디렉토리 생성

6. `backend/app/dependencies/__init__.py`

7. `backend/app/dependencies/auth.py`
   - `get_current_user(credentials, db)` - JWT 토큰에서 현재 사용자 추출
   - HTTPBearer 인증 스키마 사용

8. `backend/app/routers/auth.py`
   - `POST /api/auth/register` - 회원가입
     - 중복 이메일/유저네임 검증
     - 비밀번호 해싱 후 사용자 생성
     - UserResponse 반환
   - `POST /api/auth/login` - 로그인
     - 이메일/비밀번호 검증
     - JWT 토큰 발급
     - Token 반환
   - `POST /api/auth/logout` - 로그아웃
     - 클라이언트 측에서 토큰 제거 (서버는 메시지만 반환)
   - `GET /api/auth/me` - 현재 사용자 정보
     - Bearer 토큰 필요
     - UserResponse 반환

**수정할 파일**:
- `backend/app/main.py` - auth 라우터 등록
  ```python
  from app.routers import examples, auth
  app.include_router(auth.router)
  ```

**보안 설정**:
- JWT 토큰: HS256 알고리즘, 30분 만료
- 비밀번호: bcrypt 해싱 (cost factor: 12)
- SECRET_KEY: 개발용 하드코딩 (프로덕션에서는 .env 파일 사용 권장)

**검증 방법**:
- Swagger UI (`http://localhost:8000/docs`) 접속
- POST /api/auth/register로 사용자 생성
- POST /api/auth/login으로 토큰 획득
- GET /api/auth/me에 Bearer 토큰으로 사용자 정보 조회
- 에러 케이스 테스트: 중복 이메일, 잘못된 비밀번호, 유효하지 않은 토큰

---

### Phase 3: Frontend Layer (fe-agent)

**목적**: 로그인/회원가입 UI 및 인증 상태 관리 구현

**필요 패키지 설치**:
```bash
cd frontend
npm install jwt-decode
```

**생성할 디렉토리**:
- `frontend/src/components/` (이미 있으면 스킵)
- `frontend/src/components/auth/`
- `frontend/src/components/layout/`
- `frontend/src/contexts/`
- `frontend/src/lib/`
- `frontend/src/types/`

**생성할 파일**:

1. `frontend/src/types/auth.ts`
   - User, LoginCredentials, RegisterData, AuthResponse 인터페이스

2. `frontend/src/lib/api.ts`
   - `registerUser(data)` - POST /api/auth/register
   - `loginUser(credentials)` - POST /api/auth/login
   - `getCurrentUser(token)` - GET /api/auth/me
   - API_BASE = '/api' 사용

3. `frontend/src/contexts/AuthContext.tsx`
   - AuthProvider 컴포넌트
   - useAuth 훅
   - 상태: user, loading, isAuthenticated
   - 함수: login, register, logout
   - localStorage에서 토큰 관리
   - 초기 마운트 시 토큰 검증 및 자동 로그인

4. `frontend/src/components/auth/RegisterForm.tsx`
   - 회원가입 폼 (username, email, password)
   - 프론트엔드 유효성 검증 (minLength)
   - 에러 메시지 표시
   - 등록 성공 시 자동 로그인 후 /dashboard로 리다이렉트

5. `frontend/src/components/auth/LoginForm.tsx`
   - 로그인 폼 (email, password)
   - 에러 메시지 표시
   - 로그인 성공 시 /dashboard로 리다이렉트

6. `frontend/src/components/auth/ProtectedRoute.tsx`
   - 인증되지 않은 사용자를 /login으로 리다이렉트
   - 로딩 중 표시
   - children 렌더링

7. `frontend/src/components/layout/Navbar.tsx`
   - 로고 (왼쪽)
   - 로그인 상태에 따라:
     - 비로그인: Login, Register 버튼
     - 로그인: 사용자 이름, Logout 버튼

8. `frontend/src/app/register/page.tsx`
   - RegisterForm 컴포넌트 사용
   - "Already have an account? Sign in" 링크

9. `frontend/src/app/login/page.tsx`
   - LoginForm 컴포넌트 사용
   - "Don't have an account? Register" 링크

10. `frontend/src/app/dashboard/page.tsx`
    - ProtectedRoute로 감싼 대시보드 페이지
    - 인증된 사용자만 접근 가능

**수정할 파일**:
- `frontend/src/app/layout.tsx`
  - AuthProvider로 children 감싸기
  - Navbar 컴포넌트 추가

**검증 방법**:
1. `/register` 페이지에서 새 계정 생성
2. 자동 로그인 및 /dashboard로 리다이렉트 확인
3. localStorage에 토큰 저장 확인 (DevTools > Application > Local Storage)
4. 로그아웃 후 토큰 삭제 확인
5. `/login` 페이지에서 로그인
6. 페이지 새로고침 후 로그인 상태 유지 확인
7. 비로그인 상태에서 /dashboard 접근 시 /login으로 리다이렉트 확인
8. Navbar의 사용자 이름 표시 및 로그아웃 버튼 동작 확인

---

## 중요 파일 목록

### Backend (순서대로 구현)
1. `backend/app/models/user.py` - User 모델
2. `backend/app/crud/user.py` - CRUD 함수
3. `backend/app/schemas/auth.py` - Pydantic 스키마
4. `backend/app/services/auth.py` - 비밀번호 해싱, JWT 생성/검증
5. `backend/app/dependencies/auth.py` - 인증 미들웨어
6. `backend/app/routers/auth.py` - API 엔드포인트
7. `backend/app/main.py` - 라우터 등록

### Frontend (순서대로 구현)
1. `frontend/src/types/auth.ts` - TypeScript 타입
2. `frontend/src/lib/api.ts` - API 클라이언트
3. `frontend/src/contexts/AuthContext.tsx` - 인증 상태 관리
4. `frontend/src/components/auth/RegisterForm.tsx` - 회원가입 폼
5. `frontend/src/components/auth/LoginForm.tsx` - 로그인 폼
6. `frontend/src/components/auth/ProtectedRoute.tsx` - 라우트 보호
7. `frontend/src/components/layout/Navbar.tsx` - 네비게이션
8. `frontend/src/app/register/page.tsx` - 회원가입 페이지
9. `frontend/src/app/login/page.tsx` - 로그인 페이지
10. `frontend/src/app/dashboard/page.tsx` - 보호된 페이지 예시
11. `frontend/src/app/layout.tsx` - AuthProvider 추가

---

## 에이전트 역할 분담

### db-agent
- **Skills**: DB-model, DB-crud
- **작업**: User 모델, CRUD 함수
- **파일**:
  - `backend/app/models/user.py`
  - `backend/app/crud/user.py`
  - `backend/app/models/__init__.py` (수정)
- **의존성**: 없음 (즉시 시작 가능)

### be-agent
- **Skills**: BE-endpoint
- **작업**: 스키마, 서비스, 미들웨어, API 엔드포인트
- **파일**:
  - `backend/app/schemas/auth.py`
  - `backend/app/services/auth.py`
  - `backend/app/dependencies/auth.py`
  - `backend/app/routers/auth.py`
  - `backend/app/main.py` (수정)
  - `backend/requirements.txt` (수정)
- **의존성**: db-agent 완료 필요 (User 모델, CRUD 함수)

### fe-agent
- **Skills**: FE-page, FE-api
- **작업**: 페이지, 컴포넌트, API 연동, 인증 상태 관리
- **파일**:
  - `frontend/src/types/auth.ts`
  - `frontend/src/lib/api.ts`
  - `frontend/src/contexts/AuthContext.tsx`
  - `frontend/src/components/auth/*`
  - `frontend/src/components/layout/Navbar.tsx`
  - `frontend/src/app/register/page.tsx`
  - `frontend/src/app/login/page.tsx`
  - `frontend/src/app/dashboard/page.tsx`
  - `frontend/src/app/layout.tsx` (수정)
  - `frontend/package.json` (수정)
- **의존성**: be-agent 완료 필요 (API 엔드포인트)

---

## End-to-End 검증 방법

### 1. 개발 환경 실행
```bash
# Terminal 1: Backend
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

### 2. 회원가입 플로우
1. 브라우저에서 `http://localhost:3000/register` 접속
2. 폼 작성:
   - Username: testuser
   - Email: test@example.com
   - Password: password123
3. "Register" 버튼 클릭
4. **예상 결과**:
   - /dashboard로 자동 리다이렉트
   - Navbar에 "Hello, testuser" 표시
   - localStorage에 토큰 저장

### 3. 로그아웃 플로우
1. Navbar에서 "Logout" 버튼 클릭
2. **예상 결과**:
   - 홈페이지로 리다이렉트
   - Navbar에 "Login", "Register" 버튼 표시
   - localStorage에서 토큰 삭제

### 4. 로그인 플로우
1. `http://localhost:3000/login` 접속
2. 폼 작성:
   - Email: test@example.com
   - Password: password123
3. "Login" 버튼 클릭
4. **예상 결과**:
   - /dashboard로 리다이렉트
   - 로그인 상태 복원

### 5. 보호된 라우트 테스트
1. 로그아웃 상태에서 `http://localhost:3000/dashboard` 직접 접속
2. **예상 결과**:
   - /login으로 자동 리다이렉트

### 6. 페이지 새로고침 테스트
1. 로그인 상태에서 페이지 새로고침 (F5)
2. **예상 결과**:
   - 로그인 상태 유지
   - 사용자 정보 표시 유지

### 7. API 직접 테스트 (Swagger UI)
1. `http://localhost:8000/docs` 접속
2. POST /api/auth/register 테스트
3. POST /api/auth/login으로 토큰 획득
4. "Authorize" 버튼 클릭 후 토큰 입력
5. GET /api/auth/me 테스트

---

## 보안 고려사항

### 개발 단계
- JWT SECRET_KEY: 하드코딩 (임시)
- 토큰 저장: localStorage
- HTTPS: 불필요 (localhost)
- 토큰 만료: 30분

### 프로덕션 권장사항
1. **환경 변수**: SECRET_KEY를 .env 파일로 분리
2. **HTTPS**: 강제 적용
3. **토큰 저장**: httpOnly cookie 고려
4. **Rate Limiting**: 로그인/회원가입 엔드포인트에 추가
5. **비밀번호 정책**: 최소 8자, 대소문자/숫자/특수문자 조합
6. **이메일 검증**: 회원가입 시 이메일 인증 추가
7. **리프레시 토큰**: 장기 세션 유지를 위해 구현
8. **로깅**: 인증 시도 로그 기록

---

## 예상 이슈 및 해결방안

### 이슈 1: CORS 에러
- **증상**: 브라우저에서 API 요청 차단
- **해결**: backend/app/main.py에 이미 설정됨 (localhost:3000 허용)

### 이슈 2: 토큰 만료
- **증상**: 30분 후 자동 로그아웃
- **해결**:
  - 토큰 만료 시간 연장 (ACCESS_TOKEN_EXPIRE_MINUTES)
  - 리프레시 토큰 구현 (향후 개선)

### 이슈 3: 중복 이메일/유저네임
- **증상**: SQLAlchemy IntegrityError
- **해결**: auth.py 라우터에서 사전 검증 (이미 구현 예정)

### 이슈 4: 비밀번호 해싱 실패
- **증상**: passlib 또는 bcrypt 설치 오류
- **해결**: `pip install passlib[bcrypt] bcrypt` 재설치

### 이슈 5: JWT 디코딩 실패
- **증상**: "Invalid authentication credentials" 에러
- **해결**:
  - 토큰 형식 확인 (Bearer [token])
  - SECRET_KEY 일치 확인
  - 토큰 만료 시간 확인

### 이슈 6: 프론트엔드 빌드 에러
- **증상**: TypeScript 타입 오류
- **해결**:
  - `npm install --save-dev @types/node`
  - tsconfig.json 확인

---

## 구현 완료 기준

각 Phase별 완료 조건:

### Phase 1 (DB) 완료
- [ ] User 모델 생성 및 테이블 생성 확인
- [ ] CRUD 함수 동작 확인
- [ ] 유니크 제약조건 테스트 통과

### Phase 2 (BE) 완료
- [ ] 인증 패키지 설치 완료
- [ ] 4개 엔드포인트 정상 동작 (/register, /login, /logout, /me)
- [ ] Swagger UI 테스트 통과
- [ ] JWT 토큰 생성/검증 동작 확인

### Phase 3 (FE) 완료
- [ ] jwt-decode 패키지 설치 완료
- [ ] 회원가입 페이지 동작
- [ ] 로그인 페이지 동작
- [ ] AuthContext 상태 관리 정상 동작
- [ ] 보호된 라우트 리다이렉트 동작
- [ ] Navbar 로그인/로그아웃 버튼 동작
- [ ] localStorage 토큰 저장/삭제 확인

### 전체 시스템 완료
- [ ] End-to-End 검증 플로우 모두 통과
- [ ] 페이지 새로고침 시 로그인 상태 유지
- [ ] 에러 핸들링 정상 동작 (중복 이메일, 잘못된 비밀번호 등)
- [ ] 두 터미널 (backend, frontend) 모두 에러 없이 실행

---

## 개발 시작 명령

```bash
# 1. db-agent 호출
"db-agent를 호출하여 User 모델과 CRUD 함수를 구현해주세요."

# 2. be-agent 호출 (db-agent 완료 후)
"be-agent를 호출하여 인증 API 엔드포인트를 구현해주세요."

# 3. fe-agent 호출 (be-agent 완료 후)
"fe-agent를 호출하여 로그인/회원가입 페이지를 구현해주세요."
```
