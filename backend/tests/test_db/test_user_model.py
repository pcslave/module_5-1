"""User 모델 테스트

User 테이블 생성 및 제약조건 테스트
"""
import pytest
from sqlalchemy.exc import IntegrityError
from app.models.user import User


class TestUserModel:
    """User 모델 테스트 클래스"""

    def test_user_table_exists(self, db_session):
        """User 테이블 생성 확인 테스트"""
        # 테이블 이름 확인
        assert User.__tablename__ == "users"

        # 테이블에 데이터 삽입 가능 여부 확인
        user = User(
            username="tabletest",
            email="table@test.com",
            password_hash="testhash"
        )
        db_session.add(user)
        db_session.commit()

        # 데이터 조회 확인
        result = db_session.query(User).filter(User.username == "tabletest").first()
        assert result is not None
        assert result.username == "tabletest"

    def test_username_unique_constraint(self, db_session, sample_user_data):
        """username unique 제약조건 테스트"""
        # 첫 번째 사용자 생성
        user1 = User(**sample_user_data)
        db_session.add(user1)
        db_session.commit()

        # 동일한 username으로 두 번째 사용자 생성 시도
        user2 = User(
            username=sample_user_data["username"],  # 중복 username
            email="different@example.com",
            password_hash="different_hash"
        )
        db_session.add(user2)

        # IntegrityError 발생 확인
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_email_unique_constraint(self, db_session, sample_user_data):
        """email unique 제약조건 테스트"""
        # 첫 번째 사용자 생성
        user1 = User(**sample_user_data)
        db_session.add(user1)
        db_session.commit()

        # 동일한 email로 두 번째 사용자 생성 시도
        user2 = User(
            username="differentuser",
            email=sample_user_data["email"],  # 중복 email
            password_hash="different_hash"
        )
        db_session.add(user2)

        # IntegrityError 발생 확인
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_created_at_auto_set(self, db_session, sample_user_data):
        """created_at 자동 설정 테스트"""
        # created_at을 명시하지 않고 사용자 생성
        user = User(**sample_user_data)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        # created_at이 자동으로 설정되었는지 확인
        assert user.created_at is not None

    def test_user_repr(self, db_session, sample_user_data):
        """User 모델 __repr__ 테스트"""
        user = User(**sample_user_data)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        # __repr__ 문자열 확인
        repr_str = repr(user)
        assert "User" in repr_str
        assert sample_user_data["username"] in repr_str
        assert sample_user_data["email"] in repr_str

    def test_username_nullable_false(self, db_session):
        """username NOT NULL 제약조건 테스트"""
        # username 없이 사용자 생성 시도
        user = User(
            username=None,
            email="nonull@test.com",
            password_hash="testhash"
        )
        db_session.add(user)

        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_email_nullable_false(self, db_session):
        """email NOT NULL 제약조건 테스트"""
        # email 없이 사용자 생성 시도
        user = User(
            username="nonulltest",
            email=None,
            password_hash="testhash"
        )
        db_session.add(user)

        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_password_hash_nullable_false(self, db_session):
        """password_hash NOT NULL 제약조건 테스트"""
        # password_hash 없이 사용자 생성 시도
        user = User(
            username="nonulltest",
            email="nonull@test.com",
            password_hash=None
        )
        db_session.add(user)

        with pytest.raises(IntegrityError):
            db_session.commit()
