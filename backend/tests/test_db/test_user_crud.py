"""User CRUD 함수 테스트

User CRUD 함수의 정상 동작 및 예외 케이스 테스트
"""
import pytest
from sqlalchemy.exc import IntegrityError
from app.crud.user import (
    create_user,
    get_user_by_email,
    get_user_by_username,
    get_user_by_id,
)


class TestCreateUser:
    """create_user 함수 테스트 클래스"""

    def test_create_user_success(self, db_session, sample_user_data):
        """create_user() 정상 동작 테스트"""
        user = create_user(
            db=db_session,
            username=sample_user_data["username"],
            email=sample_user_data["email"],
            password_hash=sample_user_data["password_hash"],
        )

        # 반환된 사용자 객체 확인
        assert user is not None
        assert user.id is not None
        assert user.username == sample_user_data["username"]
        assert user.email == sample_user_data["email"]
        assert user.password_hash == sample_user_data["password_hash"]
        assert user.created_at is not None

    def test_create_user_duplicate_username(self, db_session, sample_user_data, another_user_data):
        """create_user() 중복 username 에러 테스트"""
        # 첫 번째 사용자 생성
        create_user(
            db=db_session,
            username=sample_user_data["username"],
            email=sample_user_data["email"],
            password_hash=sample_user_data["password_hash"],
        )

        # 동일한 username으로 두 번째 사용자 생성 시도
        with pytest.raises(IntegrityError):
            create_user(
                db=db_session,
                username=sample_user_data["username"],  # 중복 username
                email=another_user_data["email"],
                password_hash=another_user_data["password_hash"],
            )

    def test_create_user_duplicate_email(self, db_session, sample_user_data, another_user_data):
        """create_user() 중복 email 에러 테스트"""
        # 첫 번째 사용자 생성
        create_user(
            db=db_session,
            username=sample_user_data["username"],
            email=sample_user_data["email"],
            password_hash=sample_user_data["password_hash"],
        )

        # 동일한 email로 두 번째 사용자 생성 시도
        with pytest.raises(IntegrityError):
            create_user(
                db=db_session,
                username=another_user_data["username"],
                email=sample_user_data["email"],  # 중복 email
                password_hash=another_user_data["password_hash"],
            )


class TestGetUserByEmail:
    """get_user_by_email 함수 테스트 클래스"""

    def test_get_user_by_email_success(self, db_session, sample_user_data):
        """get_user_by_email() 조회 테스트"""
        # 사용자 생성
        created_user = create_user(
            db=db_session,
            username=sample_user_data["username"],
            email=sample_user_data["email"],
            password_hash=sample_user_data["password_hash"],
        )

        # 이메일로 조회
        found_user = get_user_by_email(db=db_session, email=sample_user_data["email"])

        # 조회 결과 확인
        assert found_user is not None
        assert found_user.id == created_user.id
        assert found_user.username == created_user.username
        assert found_user.email == created_user.email

    def test_get_user_by_email_not_found(self, db_session):
        """get_user_by_email() 없는 사용자 조회 시 None 반환 테스트"""
        # 존재하지 않는 이메일로 조회
        result = get_user_by_email(db=db_session, email="nonexistent@example.com")

        # None 반환 확인
        assert result is None


class TestGetUserByUsername:
    """get_user_by_username 함수 테스트 클래스"""

    def test_get_user_by_username_success(self, db_session, sample_user_data):
        """get_user_by_username() 조회 테스트"""
        # 사용자 생성
        created_user = create_user(
            db=db_session,
            username=sample_user_data["username"],
            email=sample_user_data["email"],
            password_hash=sample_user_data["password_hash"],
        )

        # 유저네임으로 조회
        found_user = get_user_by_username(db=db_session, username=sample_user_data["username"])

        # 조회 결과 확인
        assert found_user is not None
        assert found_user.id == created_user.id
        assert found_user.username == created_user.username
        assert found_user.email == created_user.email

    def test_get_user_by_username_not_found(self, db_session):
        """get_user_by_username() 없는 사용자 조회 시 None 반환 테스트"""
        # 존재하지 않는 유저네임으로 조회
        result = get_user_by_username(db=db_session, username="nonexistentuser")

        # None 반환 확인
        assert result is None


class TestGetUserById:
    """get_user_by_id 함수 테스트 클래스"""

    def test_get_user_by_id_success(self, db_session, sample_user_data):
        """get_user_by_id() 조회 테스트"""
        # 사용자 생성
        created_user = create_user(
            db=db_session,
            username=sample_user_data["username"],
            email=sample_user_data["email"],
            password_hash=sample_user_data["password_hash"],
        )

        # ID로 조회
        found_user = get_user_by_id(db=db_session, user_id=created_user.id)

        # 조회 결과 확인
        assert found_user is not None
        assert found_user.id == created_user.id
        assert found_user.username == created_user.username
        assert found_user.email == created_user.email

    def test_get_user_by_id_not_found(self, db_session):
        """get_user_by_id() 없는 사용자 조회 시 None 반환 테스트"""
        # 존재하지 않는 ID로 조회
        result = get_user_by_id(db=db_session, user_id=99999)

        # None 반환 확인
        assert result is None


class TestMultipleUsers:
    """여러 사용자 관련 테스트"""

    def test_create_multiple_users(self, db_session):
        """여러 사용자 생성 테스트"""
        users_data = [
            {"username": "user1", "email": "user1@test.com", "password_hash": "hash1"},
            {"username": "user2", "email": "user2@test.com", "password_hash": "hash2"},
            {"username": "user3", "email": "user3@test.com", "password_hash": "hash3"},
        ]

        created_users = []
        for data in users_data:
            user = create_user(
                db=db_session,
                username=data["username"],
                email=data["email"],
                password_hash=data["password_hash"],
            )
            created_users.append(user)

        # 모든 사용자가 고유한 ID를 가지는지 확인
        ids = [user.id for user in created_users]
        assert len(ids) == len(set(ids))  # 모든 ID가 고유함

        # 각 사용자를 개별적으로 조회 가능한지 확인
        for i, data in enumerate(users_data):
            found_by_email = get_user_by_email(db=db_session, email=data["email"])
            found_by_username = get_user_by_username(db=db_session, username=data["username"])
            found_by_id = get_user_by_id(db=db_session, user_id=created_users[i].id)

            assert found_by_email is not None
            assert found_by_username is not None
            assert found_by_id is not None
            assert found_by_email.id == found_by_username.id == found_by_id.id
