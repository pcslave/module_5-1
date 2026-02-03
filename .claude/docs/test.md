# 테스트 항목 및 체크리스트

## Database (DB) 테스트

### User 모델 테스트
- [ ] User 테이블이 올바르게 생성되는지 확인
- [ ] username 필드에 unique 제약조건이 적용되는지 확인
- [ ] email 필드에 unique 제약조건이 적용되는지 확인
- [ ] created_at 필드가 자동으로 설정되는지 확인

### User CRUD 함수 테스트
- [ ] `create_user()` - 사용자 생성이 정상 동작하는지 확인
- [ ] `create_user()` - 중복 username 입력 시 에러 발생 확인
- [ ] `create_user()` - 중복 email 입력 시 에러 발생 확인
- [ ] `get_user_by_email()` - 이메일로 사용자 조회 확인
- [ ] `get_user_by_email()` - 존재하지 않는 이메일 조회 시 None 반환 확인
- [ ] `get_user_by_username()` - 유저네임으로 사용자 조회 확인
- [ ] `get_user_by_username()` - 존재하지 않는 유저네임 조회 시 None 반환 확인
- [ ] `get_user_by_id()` - ID로 사용자 조회 확인
- [ ] `get_user_by_id()` - 존재하지 않는 ID 조회 시 None 반환 확인

---

## Backend (BE) 테스트

### 인증 서비스 테스트
- [ ] `hash_password()` - 비밀번호 해싱이 정상 동작하는지 확인
- [ ] `hash_password()` - 같은 비밀번호가 다른 해시값을 생성하는지 확인 (salt)
- [ ] `verify_password()` - 올바른 비밀번호 검증 확인
- [ ] `verify_password()` - 잘못된 비밀번호 검증 실패 확인
- [ ] `create_access_token()` - JWT 토큰 생성 확인
- [ ] `create_access_token()` - 토큰에 user_id가 포함되는지 확인
- [ ] `create_access_token()` - 토큰 만료 시간이 설정되는지 확인
- [ ] `decode_access_token()` - 유효한 토큰 디코딩 확인
- [ ] `decode_access_token()` - 유효하지 않은 토큰 디코딩 시 None 반환 확인
- [ ] `decode_access_token()` - 만료된 토큰 디코딩 시 None 반환 확인

### API 엔드포인트 테스트
- [ ] `POST /api/auth/register` - 정상 회원가입 확인 (201 Created)
- [ ] `POST /api/auth/register` - 중복 이메일 회원가입 시 400 에러 확인
- [ ] `POST /api/auth/register` - 중복 유저네임 회원가입 시 400 에러 확인
- [ ] `POST /api/auth/register` - 유효하지 않은 이메일 형식 시 422 에러 확인
- [ ] `POST /api/auth/register` - 짧은 비밀번호 입력 시 422 에러 확인
- [ ] `POST /api/auth/login` - 정상 로그인 확인 (200 OK, 토큰 반환)
- [ ] `POST /api/auth/login` - 잘못된 이메일 로그인 시 401 에러 확인
- [ ] `POST /api/auth/login` - 잘못된 비밀번호 로그인 시 401 에러 확인
- [ ] `POST /api/auth/logout` - 로그아웃 메시지 반환 확인 (200 OK)
- [ ] `GET /api/auth/me` - 유효한 토큰으로 사용자 정보 조회 확인 (200 OK)
- [ ] `GET /api/auth/me` - 토큰 없이 요청 시 403 에러 확인
- [ ] `GET /api/auth/me` - 유효하지 않은 토큰 요청 시 401 에러 확인

---

## Frontend (FE) 테스트

### API 클라이언트 테스트
- [ ] `registerUser()` - 회원가입 API 호출 확인
- [ ] `registerUser()` - 에러 발생 시 예외 처리 확인
- [ ] `loginUser()` - 로그인 API 호출 확인
- [ ] `loginUser()` - 에러 발생 시 예외 처리 확인
- [ ] `getCurrentUser()` - 사용자 정보 조회 API 호출 확인
- [ ] `getCurrentUser()` - 에러 발생 시 예외 처리 확인

### AuthContext 테스트
- [ ] AuthProvider가 children을 렌더링하는지 확인
- [ ] useAuth 훅이 context 값을 반환하는지 확인
- [ ] useAuth 훅이 Provider 밖에서 에러를 발생시키는지 확인
- [ ] login 함수가 토큰을 localStorage에 저장하는지 확인
- [ ] login 함수가 사용자 정보를 상태에 설정하는지 확인
- [ ] register 함수가 자동 로그인을 수행하는지 확인
- [ ] logout 함수가 localStorage에서 토큰을 삭제하는지 확인
- [ ] logout 함수가 사용자 상태를 null로 설정하는지 확인
- [ ] 초기 마운트 시 localStorage의 토큰으로 자동 로그인 확인

### 컴포넌트 테스트

#### RegisterForm 컴포넌트
- [ ] 폼이 렌더링되는지 확인
- [ ] username, email, password 입력 필드가 있는지 확인
- [ ] Register 버튼이 있는지 확인
- [ ] 폼 입력 시 상태가 업데이트되는지 확인
- [ ] 폼 제출 시 register 함수가 호출되는지 확인
- [ ] 로딩 중 버튼이 비활성화되는지 확인
- [ ] 에러 발생 시 에러 메시지가 표시되는지 확인

#### LoginForm 컴포넌트
- [ ] 폼이 렌더링되는지 확인
- [ ] email, password 입력 필드가 있는지 확인
- [ ] Login 버튼이 있는지 확인
- [ ] 폼 입력 시 상태가 업데이트되는지 확인
- [ ] 폼 제출 시 login 함수가 호출되는지 확인
- [ ] 로딩 중 버튼이 비활성화되는지 확인
- [ ] 에러 발생 시 에러 메시지가 표시되는지 확인

#### ProtectedRoute 컴포넌트
- [ ] 인증된 사용자에게 children을 렌더링하는지 확인
- [ ] 비인증 사용자를 /login으로 리다이렉트하는지 확인
- [ ] 로딩 중 "Loading..." 메시지를 표시하는지 확인

#### Navbar 컴포넌트
- [ ] Navbar가 렌더링되는지 확인
- [ ] 로고/제목이 표시되는지 확인
- [ ] 비로그인 상태에서 Login, Register 링크가 표시되는지 확인
- [ ] 로그인 상태에서 사용자 이름이 표시되는지 확인
- [ ] 로그인 상태에서 Logout 버튼이 표시되는지 확인
- [ ] Logout 버튼 클릭 시 logout 함수가 호출되는지 확인

### 페이지 테스트
- [ ] /register 페이지가 렌더링되는지 확인
- [ ] /register 페이지에 RegisterForm이 있는지 확인
- [ ] /register 페이지에 로그인 링크가 있는지 확인
- [ ] /login 페이지가 렌더링되는지 확인
- [ ] /login 페이지에 LoginForm이 있는지 확인
- [ ] /login 페이지에 회원가입 링크가 있는지 확인
- [ ] /dashboard 페이지가 ProtectedRoute로 감싸져 있는지 확인

---

## End-to-End (E2E) 테스트

### 회원가입 플로우
- [ ] 회원가입 페이지 접속 확인
- [ ] 회원가입 폼 작성 및 제출 확인
- [ ] 자동 로그인 및 대시보드 리다이렉트 확인
- [ ] localStorage에 토큰 저장 확인
- [ ] Navbar에 사용자 이름 표시 확인

### 로그인 플로우
- [ ] 로그인 페이지 접속 확인
- [ ] 로그인 폼 작성 및 제출 확인
- [ ] 대시보드로 리다이렉트 확인
- [ ] localStorage에 토큰 저장 확인

### 로그아웃 플로우
- [ ] 로그아웃 버튼 클릭 확인
- [ ] 홈페이지로 리다이렉트 확인
- [ ] localStorage에서 토큰 삭제 확인
- [ ] Navbar가 비로그인 상태로 변경 확인

### 보호된 라우트 테스트
- [ ] 비로그인 상태에서 /dashboard 접근 시 /login으로 리다이렉트 확인
- [ ] 로그인 상태에서 /dashboard 접근 가능 확인

### 세션 지속성 테스트
- [ ] 페이지 새로고침 후 로그인 상태 유지 확인
- [ ] 브라우저 닫았다 열어도 로그인 상태 유지 확인 (localStorage)

---

## 테스트 실행 방법

### Database 테스트
```bash
cd backend
pytest tests/test_db/ -v
```

### Backend 테스트
```bash
cd backend
pytest tests/test_api/ -v
```

### Frontend 테스트
```bash
cd frontend
npm test
```

### 전체 테스트 실행
```bash
# Backend
cd backend && pytest -v

# Frontend
cd frontend && npm test
```
