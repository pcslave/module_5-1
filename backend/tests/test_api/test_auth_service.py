"""인증 서비스 테스트

hash_password, verify_password, create_access_token, decode_access_token 함수 테스트
"""
import time
from datetime import timedelta

import pytest

from app.services.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM,
)


class TestHashPassword:
    """비밀번호 해싱 테스트"""

    def test_hash_password_returns_hashed_string(self):
        """hash_password()가 해싱된 문자열을 반환하는지 테스트"""
        password = "testpassword123"
        hashed = hash_password(password)

        assert hashed is not None
        assert isinstance(hashed, str)
        assert hashed != password  # 원본과 다른 값
        assert len(hashed) > 0

    def test_hash_password_with_salt_produces_different_hashes(self):
        """같은 비밀번호가 다른 해시값을 생성하는지 테스트 (salt 적용 확인)"""
        password = "samepassword123"

        hash1 = hash_password(password)
        hash2 = hash_password(password)

        # 같은 비밀번호라도 salt로 인해 다른 해시값 생성
        assert hash1 != hash2

    def test_hash_password_with_empty_string(self):
        """빈 문자열도 해싱 가능한지 테스트"""
        hashed = hash_password("")

        assert hashed is not None
        assert isinstance(hashed, str)

    def test_hash_password_with_special_characters(self):
        """특수문자 포함 비밀번호 해싱 테스트"""
        password = "P@ssw0rd!#$%^&*()"
        hashed = hash_password(password)

        assert hashed is not None
        assert hashed != password


class TestVerifyPassword:
    """비밀번호 검증 테스트"""

    def test_verify_password_correct(self):
        """올바른 비밀번호 검증 테스트"""
        password = "correctpassword123"
        hashed = hash_password(password)

        result = verify_password(password, hashed)

        assert result is True

    def test_verify_password_incorrect(self):
        """잘못된 비밀번호 검증 실패 테스트"""
        password = "correctpassword123"
        wrong_password = "wrongpassword456"
        hashed = hash_password(password)

        result = verify_password(wrong_password, hashed)

        assert result is False

    def test_verify_password_case_sensitive(self):
        """비밀번호 대소문자 구분 테스트"""
        password = "CaseSensitive"
        hashed = hash_password(password)

        # 대소문자가 다르면 검증 실패
        assert verify_password("casesensitive", hashed) is False
        assert verify_password("CASESENSITIVE", hashed) is False
        assert verify_password("CaseSensitive", hashed) is True

    def test_verify_password_with_special_characters(self):
        """특수문자 포함 비밀번호 검증 테스트"""
        password = "P@ssw0rd!#$%"
        hashed = hash_password(password)

        assert verify_password(password, hashed) is True
        assert verify_password("P@ssw0rd!#$", hashed) is False  # 다른 특수문자


class TestCreateAccessToken:
    """JWT 토큰 생성 테스트"""

    def test_create_access_token_basic(self):
        """기본 JWT 토큰 생성 테스트"""
        data = {"sub": 1}
        token = create_access_token(data)

        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
        # JWT 형식 확인 (header.payload.signature)
        parts = token.split(".")
        assert len(parts) == 3

    def test_create_access_token_contains_user_id(self):
        """토큰에 user_id(sub)가 포함되는지 확인"""
        from jose import jwt
        user_id = 42
        data = {"sub": user_id}
        token = create_access_token(data)

        # 직접 JWT 디코딩하여 sub 값 확인 (options로 sub 검증 비활성화)
        payload = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM],
            options={"verify_sub": False}
        )

        assert "sub" in payload
        assert payload["sub"] == user_id

    def test_create_access_token_with_custom_expiry(self):
        """커스텀 만료 시간 설정 확인"""
        from jose import jwt
        from datetime import datetime, timezone

        data = {"sub": 1}
        expires_delta = timedelta(hours=2)
        token = create_access_token(data, expires_delta=expires_delta)

        assert token is not None
        # 직접 디코딩하여 만료 시간 확인 (options로 sub 검증 비활성화)
        payload = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM],
            options={"verify_sub": False}
        )
        assert "exp" in payload
        # 만료 시간이 현재 시간보다 미래인지 확인
        exp_time = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        assert exp_time > datetime.now(timezone.utc)

    def test_create_access_token_default_expiry(self):
        """기본 만료 시간 설정 테스트 (expires_delta 미지정)"""
        from jose import jwt
        from datetime import datetime, timezone

        data = {"sub": 1}
        token = create_access_token(data)  # expires_delta 없이 호출

        assert token is not None
        # 토큰이 유효한지 확인 (만료되지 않음, options로 sub 검증 비활성화)
        payload = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM],
            options={"verify_sub": False}
        )
        assert "exp" in payload
        exp_time = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        assert exp_time > datetime.now(timezone.utc)

    def test_create_access_token_with_additional_data(self):
        """추가 데이터가 있는 토큰 생성 테스트"""
        data = {"sub": 1, "role": "admin", "extra": "data"}
        token = create_access_token(data)

        # 토큰이 생성되어야 함
        assert token is not None
        assert isinstance(token, str)


class TestDecodeAccessToken:
    """JWT 토큰 디코딩 테스트"""

    def test_decode_access_token_valid(self):
        """유효한 토큰 디코딩 테스트"""
        user_id = 123
        # decode_access_token은 내부적으로 sub 값을 정수로 처리
        # 실제 서비스에서 사용하는 방식으로 테스트
        data = {"sub": user_id}
        token = create_access_token(data)

        token_data = decode_access_token(token)

        assert token_data is not None
        # user_id가 정수형으로 반환되는지 확인
        assert token_data.user_id == user_id

    def test_decode_access_token_invalid(self):
        """유효하지 않은 토큰 디코딩 시 None 반환 테스트"""
        invalid_token = "invalid.token.here"

        result = decode_access_token(invalid_token)

        assert result is None

    def test_decode_access_token_tampered(self):
        """변조된 토큰 디코딩 시 None 반환 테스트"""
        # 유효한 토큰 생성
        data = {"sub": 1}
        token = create_access_token(data)

        # 토큰 변조 - 서명 부분을 완전히 변경
        parts = token.split(".")
        if len(parts) == 3:
            # 서명 부분을 무효한 값으로 대체
            tampered_token = f"{parts[0]}.{parts[1]}.invalidSignature123"
        else:
            tampered_token = "invalid.token.format"

        result = decode_access_token(tampered_token)

        assert result is None

    def test_decode_access_token_expired(self):
        """만료된 토큰 디코딩 시 None 반환 테스트"""
        data = {"sub": 1}
        # 음수 timedelta로 이미 만료된 토큰 생성
        expires_delta = timedelta(seconds=-1)
        token = create_access_token(data, expires_delta=expires_delta)

        # 약간의 시간 대기 (토큰이 확실히 만료되도록)
        time.sleep(0.1)

        result = decode_access_token(token)

        assert result is None

    def test_decode_access_token_empty_string(self):
        """빈 문자열 토큰 디코딩 테스트"""
        result = decode_access_token("")

        assert result is None

    def test_decode_access_token_missing_sub(self):
        """sub 필드가 없는 토큰 디코딩 테스트"""
        from jose import jwt

        # sub 없이 토큰 생성
        data = {"other": "data"}
        from datetime import datetime, timezone
        expire = datetime.now(timezone.utc) + timedelta(minutes=30)
        data["exp"] = expire
        token = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

        result = decode_access_token(token)

        # sub가 None이면 None 반환
        assert result is None

    def test_decode_access_token_wrong_algorithm(self):
        """다른 알고리즘으로 서명된 토큰 테스트"""
        from jose import jwt
        from datetime import datetime, timezone

        data = {"sub": 1}
        expire = datetime.now(timezone.utc) + timedelta(minutes=30)
        data["exp"] = expire

        # 다른 알고리즘으로 서명 (HS384)
        token = jwt.encode(data, SECRET_KEY, algorithm="HS384")

        result = decode_access_token(token)

        # 알고리즘이 다르면 디코딩 실패
        assert result is None
