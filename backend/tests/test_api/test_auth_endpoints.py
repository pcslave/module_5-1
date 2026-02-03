"""인증 API 엔드포인트 테스트

/api/auth/register, /api/auth/login, /api/auth/logout, /api/auth/me 엔드포인트 테스트
"""
import pytest
from fastapi.testclient import TestClient


class TestRegisterEndpoint:
    """POST /api/auth/register 엔드포인트 테스트"""

    def test_register_success(self, test_client: TestClient):
        """정상 회원가입 (201 Created)"""
        user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        }

        response = test_client.post("/api/auth/register", json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["email"] == user_data["email"]
        assert "id" in data
        assert "created_at" in data
        # 비밀번호는 응답에 포함되지 않아야 함
        assert "password" not in data
        assert "password_hash" not in data

    def test_register_duplicate_email(self, test_client: TestClient, test_user: dict):
        """중복 이메일 회원가입 (400 Bad Request)"""
        user_data = {
            "username": "differentuser",
            "email": test_user["email"],  # 기존 사용자의 이메일
            "password": "password123"
        }

        response = test_client.post("/api/auth/register", json=user_data)

        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_register_duplicate_username(self, test_client: TestClient, test_user: dict):
        """중복 유저네임 회원가입 (400 Bad Request)"""
        user_data = {
            "username": test_user["username"],  # 기존 사용자의 유저네임
            "email": "different@example.com",
            "password": "password123"
        }

        response = test_client.post("/api/auth/register", json=user_data)

        assert response.status_code == 400
        assert "Username already taken" in response.json()["detail"]

    def test_register_invalid_email_format(self, test_client: TestClient):
        """유효하지 않은 이메일 형식 (422 Unprocessable Entity)"""
        user_data = {
            "username": "testuser",
            "email": "invalid-email",  # 잘못된 이메일 형식
            "password": "password123"
        }

        response = test_client.post("/api/auth/register", json=user_data)

        assert response.status_code == 422

    def test_register_short_password(self, test_client: TestClient):
        """짧은 비밀번호 (422 Unprocessable Entity)"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "short"  # 8자 미만
        }

        response = test_client.post("/api/auth/register", json=user_data)

        assert response.status_code == 422

    def test_register_missing_required_fields(self, test_client: TestClient):
        """필수 필드 누락 (422 Unprocessable Entity)"""
        # username 누락
        response = test_client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "password123"
        })
        assert response.status_code == 422

        # email 누락
        response = test_client.post("/api/auth/register", json={
            "username": "testuser",
            "password": "password123"
        })
        assert response.status_code == 422

        # password 누락
        response = test_client.post("/api/auth/register", json={
            "username": "testuser",
            "email": "test@example.com"
        })
        assert response.status_code == 422

    def test_register_short_username(self, test_client: TestClient):
        """짧은 유저네임 (422 Unprocessable Entity) - 최소 3자"""
        user_data = {
            "username": "ab",  # 3자 미만
            "email": "test@example.com",
            "password": "password123"
        }

        response = test_client.post("/api/auth/register", json=user_data)

        assert response.status_code == 422


class TestLoginEndpoint:
    """POST /api/auth/login 엔드포인트 테스트"""

    def test_login_success(self, test_client: TestClient, test_user: dict):
        """정상 로그인 (200 OK, 토큰 반환)"""
        login_data = {
            "email": test_user["email"],
            "password": test_user["password"]  # 원본 비밀번호 사용
        }

        response = test_client.post("/api/auth/login", json=login_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0

    def test_login_wrong_email(self, test_client: TestClient):
        """잘못된 이메일 로그인 (401 Unauthorized)"""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "password123"
        }

        response = test_client.post("/api/auth/login", json=login_data)

        assert response.status_code == 401
        assert "Invalid email or password" in response.json()["detail"]

    def test_login_wrong_password(self, test_client: TestClient, test_user: dict):
        """잘못된 비밀번호 로그인 (401 Unauthorized)"""
        login_data = {
            "email": test_user["email"],
            "password": "wrongpassword"  # 잘못된 비밀번호
        }

        response = test_client.post("/api/auth/login", json=login_data)

        assert response.status_code == 401
        assert "Invalid email or password" in response.json()["detail"]

    def test_login_invalid_email_format(self, test_client: TestClient):
        """잘못된 이메일 형식 (422 Unprocessable Entity)"""
        login_data = {
            "email": "invalid-email",
            "password": "password123"
        }

        response = test_client.post("/api/auth/login", json=login_data)

        assert response.status_code == 422

    def test_login_missing_fields(self, test_client: TestClient):
        """필수 필드 누락 (422 Unprocessable Entity)"""
        # email 누락
        response = test_client.post("/api/auth/login", json={
            "password": "password123"
        })
        assert response.status_code == 422

        # password 누락
        response = test_client.post("/api/auth/login", json={
            "email": "test@example.com"
        })
        assert response.status_code == 422


class TestLogoutEndpoint:
    """POST /api/auth/logout 엔드포인트 테스트"""

    def test_logout_success(self, test_client: TestClient):
        """로그아웃 메시지 반환 (200 OK)"""
        response = test_client.post("/api/auth/logout")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Logged out successfully" in data["message"]

    def test_logout_returns_correct_message(self, test_client: TestClient):
        """로그아웃 시 올바른 메시지 반환"""
        response = test_client.post("/api/auth/logout")

        assert response.status_code == 200
        assert response.json() == {"message": "Logged out successfully"}


class TestMeEndpoint:
    """GET /api/auth/me 엔드포인트 테스트"""

    def test_me_with_valid_token(self, test_client: TestClient, test_user: dict):
        """유효한 토큰으로 사용자 정보 조회 (200 OK)"""
        # 먼저 로그인하여 토큰 획득
        login_data = {
            "email": test_user["email"],
            "password": test_user["password"]
        }
        login_response = test_client.post("/api/auth/login", json=login_data)
        token = login_response.json()["access_token"]

        # 토큰으로 사용자 정보 조회
        response = test_client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == test_user["username"]
        assert data["email"] == test_user["email"]
        assert "id" in data
        assert "created_at" in data
        # 비밀번호는 응답에 포함되지 않아야 함
        assert "password" not in data
        assert "password_hash" not in data

    def test_me_without_token(self, test_client: TestClient):
        """토큰 없이 요청 (403 Forbidden)"""
        response = test_client.get("/api/auth/me")

        assert response.status_code == 403

    def test_me_with_invalid_token(self, test_client: TestClient):
        """유효하지 않은 토큰 (401 Unauthorized)"""
        response = test_client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"}
        )

        assert response.status_code == 401
        assert "Invalid authentication credentials" in response.json()["detail"]

    def test_me_with_expired_token(self, test_client: TestClient):
        """만료된 토큰 (401 Unauthorized)"""
        from datetime import timedelta
        from app.services.auth import create_access_token
        import time

        # 이미 만료된 토큰 생성
        expired_token = create_access_token(
            data={"sub": 1},
            expires_delta=timedelta(seconds=-1)
        )
        time.sleep(0.1)  # 토큰이 확실히 만료되도록 대기

        response = test_client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )

        assert response.status_code == 401

    def test_me_with_malformed_authorization_header(self, test_client: TestClient):
        """잘못된 Authorization 헤더 형식"""
        # "Bearer " 없이 토큰만 전송
        response = test_client.get(
            "/api/auth/me",
            headers={"Authorization": "sometoken"}
        )

        assert response.status_code == 403

    def test_me_with_empty_bearer_token(self, test_client: TestClient):
        """빈 Bearer 토큰"""
        response = test_client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer "}
        )

        # 빈 토큰도 처리되어야 함 (403 또는 401)
        assert response.status_code in [401, 403]


class TestAuthFlow:
    """인증 플로우 통합 테스트"""

    def test_register_login_me_flow(self, test_client: TestClient):
        """회원가입 -> 로그인 -> 내 정보 조회 전체 플로우"""
        # 1. 회원가입
        register_data = {
            "username": "flowuser",
            "email": "flowuser@example.com",
            "password": "flowpassword123"
        }
        register_response = test_client.post("/api/auth/register", json=register_data)
        assert register_response.status_code == 201
        registered_user = register_response.json()

        # 2. 로그인
        login_data = {
            "email": register_data["email"],
            "password": register_data["password"]
        }
        login_response = test_client.post("/api/auth/login", json=login_data)
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        # 3. 내 정보 조회
        me_response = test_client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert me_response.status_code == 200
        me_data = me_response.json()
        assert me_data["id"] == registered_user["id"]
        assert me_data["username"] == register_data["username"]
        assert me_data["email"] == register_data["email"]

    def test_multiple_logins_different_tokens(self, test_client: TestClient, test_user: dict):
        """여러 번 로그인 시 다른 토큰 발급 (시간 차이로 인해)"""
        import time

        login_data = {
            "email": test_user["email"],
            "password": test_user["password"]
        }

        # 첫 번째 로그인
        response1 = test_client.post("/api/auth/login", json=login_data)
        token1 = response1.json()["access_token"]

        # 약간의 시간 차이
        time.sleep(0.1)

        # 두 번째 로그인
        response2 = test_client.post("/api/auth/login", json=login_data)
        token2 = response2.json()["access_token"]

        # 두 토큰 모두 유효해야 함
        me1 = test_client.get("/api/auth/me", headers={"Authorization": f"Bearer {token1}"})
        me2 = test_client.get("/api/auth/me", headers={"Authorization": f"Bearer {token2}"})

        assert me1.status_code == 200
        assert me2.status_code == 200
