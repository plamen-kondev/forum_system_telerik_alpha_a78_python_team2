
import pytest
from app.models.topic import Topic, TopicCreate
from app.services import topic_service
from app.repositories import topic_repository
from app.common.exceptions import NotFoundError, AppError
from datetime import datetime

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