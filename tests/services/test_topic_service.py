
import pytest
from app.models.topic import Topic, TopicCreate
from app.models.user import Role
from app.services import topic_service
from app.repositories import topic_repository
from app.common.exceptions import NotFoundError, AppError, ForbiddenError
from datetime import datetime
from app.common.auth import User

@pytest.fixture
def public_topic():
    return Topic (
        id=1,
        author_id=1,
        category_id=1,
        title='Pineapple belongs on pizza',
        content='Pineapple is objectively one of the best pizza toppings.',
        is_locked=False,
        is_private=False,
        created_at=datetime.now()
    )

@pytest.fixture
def private_topic(public_topic):
    return public_topic.model_copy(update={"is_private": True})

@pytest.fixture
def topic_author():
    return User (
        id= 1,
        first_name= 'John',
        last_name= 'Smith',
        email= 'johnsmith@gmail.com',
        username= 'jsmith',
        password_hash= 'passwordhash',
        role= Role.USER,
        is_blocked= False,
        created_at= datetime.now()
    )


@pytest.fixture
def admin_user(topic_author):
    return topic_author.model_copy(update={'id': 2, 'role': Role.ADMIN})

@pytest.fixture
def regular_user(topic_author):
    return topic_author.model_copy(update={'id': 3})

def test_create_topic_category_not_found(monkeypatch):

    data = TopicCreate(
        title='This is a valid test title',
        content='There is enough stuff for a valid test content',
        category_id=999
    )

    monkeypatch.setattr(
        topic_repository,
        'category_exists',
        lambda category_id: False
    )

    with pytest.raises(NotFoundError):
        topic_service.create_topic(data,1)


def test_create_topic_retrieval_failed(monkeypatch):

    data = TopicCreate(
        title='This is a valid test title',
        content='There is enough stuff for a valid test content',
        category_id=1
    )

    monkeypatch.setattr(
        topic_repository,
        'category_exists',
        lambda category_id: True
    )

    monkeypatch.setattr(
        topic_repository,
        'create_topic',
        lambda author_id, category_id, title, content: 42
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: None
    )

    with pytest.raises(AppError):
        topic_service.create_topic(data, 1)


def test_create_topic_success(monkeypatch):
    data = TopicCreate(
        title='This is a valid test title',
        content='There is enough stuff for a valid test content',
        category_id=1
    )

    expected_topic = Topic(
        id = 42,
        author_id = 1,
        category_id=data.category_id,
        title = data.title,
        content=data.content,
        is_locked=False,
        is_private=False,
        created_at=datetime.now()
    )
    monkeypatch.setattr(
        topic_repository,
        'category_exists',
        lambda category_id: True
    )

    monkeypatch.setattr(
        topic_repository,
        'create_topic',
        lambda author_id, category_id, title, content: 42
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: expected_topic
    )
    result = topic_service.create_topic(data, 1)

    assert result == expected_topic


def test_topic_not_found(monkeypatch):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: None
    )

    with pytest.raises(NotFoundError):
        topic_service.get_topic_by_id(90, None)

def test_get_public_topic_anonymous(monkeypatch, public_topic):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )
    result = topic_service.get_topic_by_id(1, None)
    assert result == public_topic

def test_get_private_topic_anonymous(monkeypatch, private_topic):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: private_topic
    )

    with pytest.raises(ForbiddenError):
        topic_service.get_topic_by_id(1, None)

def test_get_private_topic_as_author(monkeypatch, private_topic, topic_author):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: private_topic
    )

    result = topic_service.get_topic_by_id(1, topic_author)

    assert result == private_topic
    assert private_topic.author_id == topic_author.id

def test_get_private_topic_as_admin(monkeypatch, private_topic, admin_user):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: private_topic
    )

    result = topic_service.get_topic_by_id(1, admin_user)
    assert result == private_topic

def test_get_private_topic_as_member(monkeypatch, private_topic, regular_user):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: private_topic
    )

    monkeypatch.setattr(
        topic_repository,
        'is_topic_member',
        lambda topic_id, user_id: True
    )

    result = topic_service.get_topic_by_id(1, regular_user)

    assert result == private_topic


def test_get_private_topic_access_denied(monkeypatch, private_topic, regular_user):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: private_topic
    )

    monkeypatch.setattr(
        topic_repository,
        'is_topic_member',
        lambda topic_id, user_id: False
    )

    with pytest.raises(ForbiddenError):
        topic_service.get_topic_by_id(1, regular_user)

def test_get_public_topics(monkeypatch, public_topic):

    monkeypatch.setattr(
        topic_repository,
        'get_public_topics',
        lambda search, category_id, sort_order, sort_by: [public_topic]
    )

    result = topic_service.get_public_topics()

    assert result == [public_topic]


def test_get_public_topics_empty(monkeypatch):

    monkeypatch.setattr(
        topic_repository,
        'get_public_topics',
        lambda search, category_id, sort_order, sort_by: []
    )

    result = topic_service.get_public_topics()

    assert result == []


def test_get_public_topics_with_filters(monkeypatch, public_topic):

    def fake_get_public_topics(search, category_id, sort_order, sort_by):
        assert search == 'pizza'
        assert category_id == 1
        assert sort_order == 'asc'
        assert sort_by == 'reply_count'

        return [public_topic]

    monkeypatch.setattr(
        topic_repository,
        'get_public_topics',
        fake_get_public_topics
    )

    result = topic_service.get_public_topics(
        search='pizza',
        category_id=1,
        sort_order='asc',
        sort_by='reply_count'
    )

    assert result == [public_topic]