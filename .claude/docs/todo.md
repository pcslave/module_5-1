# TODO List

## Feature: 로그인/회원가입 시스템

### DB (db-agent)
- [ ] User 모델 생성
  - [ ] 사용자 테이블 정의 (id, username, email, password_hash, created_at)
  - [ ] 유니크 제약조건 설정 (username, email)
- [ ] User CRUD 함수 구현
  - [ ] 사용자 생성 함수 (create_user)
  - [ ] 이메일/유저네임으로 사용자 조회 (get_user_by_email, get_user_by_username)
  - [ ] 사용자 ID로 조회 (get_user_by_id)

### BE (be-agent)
- [ ] 인증 관련 스키마 정의
  - [ ] UserCreate 스키마 (회원가입 요청)
  - [ ] UserLogin 스키마 (로그인 요청)
  - [ ] UserResponse 스키마 (사용자 정보 응답)
  - [ ] Token 스키마 (JWT 토큰 응답)
- [ ] 인증 API 엔드포인트 구현
  - [ ] POST /api/auth/register (회원가입)
  - [ ] POST /api/auth/login (로그인 - JWT 발급)
  - [ ] POST /api/auth/logout (로그아웃)
  - [ ] GET /api/auth/me (현재 사용자 정보 조회)
- [ ] 보안 기능 구현
  - [ ] 비밀번호 해싱 (bcrypt/passlib)
  - [ ] JWT 토큰 생성/검증
  - [ ] 인증 미들웨어/의존성 구현

### FE (fe-agent)
- [ ] 회원가입 페이지
  - [ ] /register 페이지 생성
  - [ ] 회원가입 폼 컴포넌트 (username, email, password)
  - [ ] 폼 유효성 검증
  - [ ] API 연동 (POST /api/auth/register)
- [ ] 로그인 페이지
  - [ ] /login 페이지 생성
  - [ ] 로그인 폼 컴포넌트 (email/username, password)
  - [ ] API 연동 (POST /api/auth/login)
  - [ ] 토큰 저장 (localStorage/cookie)
- [ ] 인증 상태 관리
  - [ ] Context/Provider 생성 (AuthContext)
  - [ ] 로그인 상태 확인 함수
  - [ ] 로그아웃 함수
  - [ ] 자동 로그인 (토큰 검증)
- [ ] 네비게이션/레이아웃
  - [ ] 로그인/로그아웃 버튼
  - [ ] 사용자 정보 표시
  - [ ] 보호된 라우트 구현 (ProtectedRoute)

---

## 작업 순서 (권장)
1. DB: User 모델 및 CRUD 함수 구현
2. BE: 인증 API 엔드포인트 구현
3. FE: 회원가입/로그인 페이지 구현
4. FE: 인증 상태 관리 및 보호된 라우트 구현
