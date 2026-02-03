"""pytest 설정 및 공통 fixture"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
# 모델 import하여 Base.metadata에 등록되도록 함
from app.models import User, Example  # noqa: F401


# 테스트용 파일 기반 SQLite 데이터베이스 (인메모리는 연결 간 공유 문제가 있음)
TEST_DATABASE_URL = "sqlite:///./test_app.db"


@pytest.fixture(scope="function")
def db_engine():
    """테스트용 DB 엔진 생성"""
    import os

    # 기존 테스트 DB 파일 삭제
    test_db_path = "./test_app.db"
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    # 모든 테이블 생성 (모델이 import되어 있어야 함)
    Base.metadata.create_all(bind=engine)

    yield engine

    # 테스트 후 정리
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

    # 테스트 DB 파일 삭제
    if os.path.exists(test_db_path):
        os.remove(test_db_path)


@pytest.fixture(scope="function")
def db_session(db_engine):
    """테스트용 DB 세션 생성

    각 테스트 함수마다 새로운 세션을 제공하고,
    테스트 완료 후 롤백하여 데이터를 정리합니다.
    """
    Session = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = Session()

    yield session

    # 테스트 후 롤백 및 세션 종료
    session.rollback()
    session.close()


@pytest.fixture(scope="function")
def test_client(db_engine):
    """FastAPI TestClient fixture

    테스트용 데이터베이스를 사용하는 TestClient를 제공합니다.
    각 테스트마다 새로운 데이터베이스가 생성됩니다.
    """
    # 테스트용 세션 팩토리
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

    def override_get_db():
        """테스트용 DB 세션을 제공하는 의존성 오버라이드"""
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    # get_db 의존성을 테스트용으로 오버라이드
    app.dependency_overrides[get_db] = override_get_db

    # TestClient 생성
    with TestClient(app) as client:
        yield client

    # 오버라이드 정리
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_user(test_client: TestClient):
    """테스트용 사용자 생성 fixture

    회원가입 API를 통해 테스트용 사용자를 생성하고,
    원본 비밀번호와 함께 사용자 정보를 반환합니다.
    """
    user_data = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "testpassword123"
    }

    # 회원가입 API 호출
    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 201, f"Failed to create test user: {response.json()}"

    # 원본 비밀번호도 함께 반환 (로그인 테스트용)
    created_user = response.json()
    created_user["password"] = user_data["password"]

    return created_user


@pytest.fixture
def sample_user_data():
    """테스트용 샘플 사용자 데이터"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password_hash": "hashed_password_123"
    }


@pytest.fixture
def another_user_data():
    """두 번째 테스트용 사용자 데이터"""
    return {
        "username": "anotheruser",
        "email": "another@example.com",
        "password_hash": "hashed_password_456"
    }
