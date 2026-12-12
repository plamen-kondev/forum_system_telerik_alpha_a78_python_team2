
import pytest
from app.models.topic import Topic, TopicCreate, TopicDetail, TopicUpdate
from app.models.user import Role
from app.models.home import TopicPreview
from app.services import topic_service
from app.repositories import topic_repository, reply_repository
from app.common.exceptions import BadRequestError, NotFoundError, AppError, ForbiddenError
from datetime import datetime
from app.common.auth import User
from app.repositories import tag_repository
from app.models.reply import Reply

@pytest.fixture
def best_reply_spies(monkeypatch):
    calls = []
    notification_calls = []

    def fake_set_best_reply(topic_id, reply_id):
        calls.append((topic_id, reply_id))
        return 1

    def fake_notify_best_reply(topic, reply, user):
        notification_calls.append((topic, reply, user))

    monkeypatch.setattr(
        topic_repository,
        'set_best_reply',
        fake_set_best_reply
    )

    monkeypatch.setattr(
        topic_service,
        '_notify_best_reply',
        fake_notify_best_reply
    )

    return calls, notification_calls    

@pytest.fixture
def topic_reply(public_topic, regular_user):
    return Reply(
        id=10,
        topic_id = public_topic.id,
        author_id = regular_user.id,
        content='Pineapple does not belong on pizza.',
        created_at=datetime.now()
    )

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
def updated_public_topic(public_topic):
    return public_topic.model_copy(update={
        'title': 'An updated title',
        'content': 'Updated content used for unit testing'
    })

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
        category_id=999,
    tag_ids=[1]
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
        category_id=1,
        tag_ids=[1]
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

    monkeypatch.setattr(
    tag_repository,
    'get_tags_by_ids',
    lambda tag_ids: [object()]
)

    monkeypatch.setattr(
    topic_repository,
    'set_topic_tags',
    lambda topic_id, tag_ids: None
)

    with pytest.raises(AppError):
        topic_service.create_topic(data, 1)


def test_create_topic_success(monkeypatch):
    data = TopicCreate(
        title='This is a valid test title',
        content='There is enough stuff for a valid test content',
        category_id=1,
        tag_ids=[1]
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

    monkeypatch.setattr(
    tag_repository,
    'get_tags_by_ids',
    lambda tag_ids: [object()]
)

    monkeypatch.setattr(
    topic_repository,
    'set_topic_tags',
    lambda topic_id, tag_ids: None
)

    result = topic_service.create_topic(data, 1)

    assert result == expected_topic


def test_create_topic_without_tags(monkeypatch):
    data = TopicCreate(
        title='This is a valid test title',
        content='There is enough stuff for a valid test content',
        category_id=1
    )

    expected_topic = Topic(
        id=42,
        author_id=1,
        category_id=data.category_id,
        title=data.title,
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

    monkeypatch.setattr(
        tag_repository,
        'get_tags_by_ids',
        lambda tag_ids: []
    )

    monkeypatch.setattr(
        topic_repository,
        'set_topic_tags',
        lambda topic_id, tag_ids: None
    )

    result = topic_service.create_topic(data, 1)

    assert data.tag_ids == []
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




def test_update_topic_success(monkeypatch, public_topic, topic_author, updated_public_topic):

    data = TopicUpdate(
        title = 'An updated title',
        content = 'Updated content used for unit testing'
    )

    topics = iter([public_topic, updated_public_topic])

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: next(topics)
    )


    monkeypatch.setattr(
        topic_repository,
        'update_topic',
        lambda topic_id, title, content: 1
    )


    result = topic_service.update_topic(public_topic.id, data, topic_author)

    assert result == updated_public_topic


def test_update_topic_remove_all_tags(
    monkeypatch, public_topic, topic_author
):
    data = TopicUpdate(tag_ids=[])

    calls = []

    monkeypatch.setattr(
        topic_service,
        'get_editable_topic',
        lambda topic_id, user: public_topic
    )

    monkeypatch.setattr(
        tag_repository,
        'get_tags_by_ids',
        lambda tag_ids: []
    )

    monkeypatch.setattr(
        topic_repository,
        'set_topic_tags',
        lambda topic_id, tag_ids: calls.append((topic_id, tag_ids))
    )

    monkeypatch.setattr(
        topic_repository,
        'update_topic',
        lambda topic_id, title, content: 1
    )

    monkeypatch.setattr(
        topic_service,
        'get_topic_by_id',
        lambda topic_id, user: public_topic
    )

    result = topic_service.update_topic(
        public_topic.id, data, topic_author
    )

    assert result == public_topic
    assert calls == [(public_topic.id, [])]


def test_update_topic_not_found(monkeypatch, topic_author):

    data = TopicUpdate(
        title = 'An updated title',
        content = 'Updated content used for unit testing'
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: None
    )

    with pytest.raises(NotFoundError):
        topic_service.update_topic(5000, data, topic_author)



def test_update_topic_not_author(monkeypatch, public_topic, regular_user):

    data = TopicUpdate(
        title = 'An updated title',
        content = 'Updated content used for unit testing'
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    with pytest.raises(ForbiddenError):
        topic_service.update_topic(public_topic.id, data, regular_user)


def test_update_locked_topic(monkeypatch, public_topic, topic_author):

    data = TopicUpdate(
        title = 'An updated title',
        content = 'Updated content used for unit testing'
    )

    locked_public_topic = public_topic.model_copy(update={"is_locked": True})

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: locked_public_topic
    )

    with pytest.raises(ForbiddenError):
        topic_service.update_topic(locked_public_topic.id, data, topic_author)


def test_update_no_fields(monkeypatch, public_topic, topic_author):
    data = TopicUpdate(
        title =  None,
        content = None
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    with pytest.raises(BadRequestError):
        topic_service.update_topic(public_topic.id, data, topic_author)


def test_delete_topic_as_author(monkeypatch, public_topic, topic_author):
    deleted_ids = []
    def fake_delete_topic(topic_id):
        deleted_ids.append(topic_id)
        return 1
    
    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    monkeypatch.setattr(
        topic_repository,
        'delete_topic',
        fake_delete_topic
    )



    topic_service.delete_topic(public_topic.id, topic_author)

    assert deleted_ids == [public_topic.id]


def test_delete_topic_as_admin(monkeypatch, public_topic, admin_user):
    deleted_ids = []
    def fake_delete_topic(topic_id):
        deleted_ids.append(topic_id)
        return 1
    
    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    monkeypatch.setattr(
        topic_repository,
        'delete_topic',
        fake_delete_topic
    )



    topic_service.delete_topic(public_topic.id, admin_user)

    assert deleted_ids == [public_topic.id]

def test_delete_topic_access_denied(monkeypatch, public_topic, regular_user):
    
    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    with pytest.raises(ForbiddenError):
        topic_service.delete_topic(public_topic.id, regular_user)


def test_delete_topic_not_found(monkeypatch, topic_author):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: None
    )

    with pytest.raises(NotFoundError):
        topic_service.delete_topic(5000, topic_author)


def test_get_public_topic_previews(monkeypatch):

    data = TopicPreview(
        id=  1,
        title=  'Pineapple belongs on pizza',
        author_username=  'testuser',
        category_name=  'Food',
        created_at= datetime.now(),
        reply_count= 3,
        is_private=  False,
        is_locked= False
    )

    monkeypatch.setattr(
        topic_repository,
        'get_public_previews',
        lambda search, category_id, sort_order, sort_by, tag_id=None: [data]
    )   

    result = topic_service.get_public_topic_previews()

    assert result == [data]

def test_get_topic_detail_success(monkeypatch, public_topic, topic_author):

    expected = TopicDetail(
        **public_topic.model_dump(),
        author_username='jsmith',
        category_name='Food'
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_detail',
        lambda topic_id: expected
    )

    result = topic_service.get_topic_detail(public_topic.id, topic_author)

    assert result == expected

def test_get_topic_detail_not_found(monkeypatch, public_topic, topic_author):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_detail',
        lambda topic_id: None
    )

    with pytest.raises(NotFoundError):
        topic_service.get_topic_detail(public_topic.id, topic_author)

def test_get_topic_detail_access_denied(monkeypatch, private_topic):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: private_topic
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_detail',
        lambda topic_id: pytest.fail("Repository should not be called")
    )

    with pytest.raises(ForbiddenError):
        topic_service.get_topic_detail(private_topic.id, None)


def test_lock_topic_as_admin(monkeypatch, public_topic, admin_user):

    calls = []

    def fake_set_topic_locked(topic_id, is_locked):
        calls.append((topic_id, is_locked))
        return 1


    locked_topic = public_topic.model_copy(
        update={'is_locked': True}
    )

    topics = iter([public_topic, locked_topic])

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: next(topics)
    )

    monkeypatch.setattr(
        topic_repository,
        'set_topic_locked',
        fake_set_topic_locked
    )

    result = topic_service.set_topic_locked(
        public_topic.id, True, admin_user
    )
    assert result.is_locked is True
    assert calls == [(public_topic.id, True)]

def test_unlock_topic_as_admin(monkeypatch, public_topic, admin_user):

    calls = []
    
    def fake_set_topic_locked(topic_id, is_locked):
        calls.append((topic_id, is_locked))
        return 1
    

    locked_topic = public_topic.model_copy(
        update={'is_locked': True}
    )

    topics = iter([locked_topic, public_topic])

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: next(topics)
    )

    monkeypatch.setattr(
        topic_repository,
        'set_topic_locked',
        fake_set_topic_locked
    )

    result = topic_service.set_topic_locked(
        public_topic.id, False, admin_user
    )
    assert result.is_locked is False
    assert calls == [(public_topic.id, False)]

@pytest.mark.parametrize('is_locked', [True, False], ids=['lock', 'unlock'])
def test_set_topic_locked_as_regular_user(monkeypatch, public_topic, regular_user, is_locked):

    calls = []
    
    def fake_set_topic_locked(topic_id, is_locked):
        calls.append((topic_id, is_locked))
        return 1

    monkeypatch.setattr(
        topic_repository,
        'set_topic_locked',
        fake_set_topic_locked
    )

    with pytest.raises(ForbiddenError):
        topic_service.set_topic_locked(public_topic.id, is_locked, regular_user)

    assert calls == []

def test_lock_topic_not_found(monkeypatch, admin_user):

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: None
    )

    calls = []
    
    def fake_set_topic_locked(topic_id, is_locked):
        calls.append((topic_id, is_locked))
        return 1

    monkeypatch.setattr(
        topic_repository,
        'set_topic_locked',
        fake_set_topic_locked
    )

    with pytest.raises(NotFoundError):
        topic_service.set_topic_locked(999, True, admin_user)

    assert calls == []

def test_set_best_reply_success(
        monkeypatch, public_topic, topic_author,topic_reply, best_reply_spies
):
    updated_topic = public_topic.model_copy(
        update={'best_reply_id': topic_reply.id}
    )

    topics = iter([public_topic, updated_topic])

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: next(topics)
    )

    monkeypatch.setattr(
        reply_repository,
        'get_by_id',
        lambda reply_id: topic_reply
    )

    calls, notification_calls = best_reply_spies
    
    result = topic_service.set_best_reply(
        public_topic.id,
        topic_reply.id,
        topic_author
    )

    assert result.best_reply_id == topic_reply.id
    assert calls == [(public_topic.id, topic_reply.id)]
    assert notification_calls == [(public_topic, topic_reply, topic_author)]


def test_change_best_reply_success(
        monkeypatch, public_topic, topic_author, topic_reply, best_reply_spies
):
    existing_topic = public_topic.model_copy(
        update={'best_reply_id': 99}
    )

    updated_topic = existing_topic.model_copy(
        update={'best_reply_id': topic_reply.id}
    )

    topics = iter([existing_topic, updated_topic])

    
    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: next(topics)
    )

    monkeypatch.setattr(
        reply_repository,
        'get_by_id',
        lambda reply_id: topic_reply
    )

    calls, notification_calls = best_reply_spies

    result = topic_service.set_best_reply(
        public_topic.id,
        topic_reply.id,
        topic_author
    )

    assert result.best_reply_id == updated_topic.best_reply_id
    assert calls == [(public_topic.id, topic_reply.id)]
    assert notification_calls == [(existing_topic, topic_reply, topic_author)]

def test_remove_best_reply_success(
        monkeypatch, public_topic, topic_author, topic_reply, best_reply_spies
):
    existing_topic = public_topic.model_copy(
        update = {'best_reply_id': topic_reply.id}
    )

    updated_topic = existing_topic.model_copy(
        update={'best_reply_id': None}
    )

    topics = iter([existing_topic, updated_topic])
    monkeypatch.setattr(
            topic_repository,
            'get_topic_by_id',
            lambda topic_id: next(topics)
        )

    calls, notification_calls = best_reply_spies

    result = topic_service.set_best_reply(
        public_topic.id,
        None,
        topic_author
    )

    assert result.best_reply_id is None
    assert calls == [(public_topic.id, None)]
    assert notification_calls == []

def test_set_same_best_reply(
        monkeypatch, public_topic, topic_author, topic_reply, best_reply_spies
):
    existing_topic = public_topic.model_copy(
        update={'best_reply_id' : topic_reply.id}
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: existing_topic
    )

    monkeypatch.setattr(
        reply_repository,
        'get_by_id',
        lambda reply_id: topic_reply
    )

    calls, notification_calls = best_reply_spies


    result = topic_service.set_best_reply(
        public_topic.id,
        topic_reply.id,
        topic_author
    )

    assert result.best_reply_id == topic_reply.id
    assert calls == [(public_topic.id, topic_reply.id)]
    assert notification_calls == []

def test_set_best_reply_nonexistent_reply(
        monkeypatch, public_topic, topic_author, best_reply_spies
):
    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    monkeypatch.setattr(
        reply_repository,
        'get_by_id',
        lambda reply_id: None
    )

    calls, notification_calls = best_reply_spies

    with pytest.raises(NotFoundError):
        topic_service.set_best_reply(
            public_topic.id,
            999,
            topic_author
    )

    assert calls == []
    assert notification_calls == []

def test_set_best_reply_from_another_topic(
    monkeypatch, public_topic, topic_author,
    topic_reply, best_reply_spies
):
    calls, notification_calls = best_reply_spies

    unrelated_reply = topic_reply.model_copy(
        update={'topic_id': 999}
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    monkeypatch.setattr(
        reply_repository,
        'get_by_id',
        lambda reply_id: unrelated_reply
    )

    with pytest.raises(BadRequestError):
        topic_service.set_best_reply(
            public_topic.id,
            unrelated_reply.id,
            topic_author
        )

    assert calls == []
    assert notification_calls == []

def test_set_best_reply_as_non_author(
    monkeypatch, public_topic, regular_user,
    topic_reply, best_reply_spies
):
    calls, notification_calls = best_reply_spies

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    with pytest.raises(ForbiddenError):
        topic_service.set_best_reply(
            public_topic.id,
            topic_reply.id,
            regular_user
    )

    assert calls == []
    assert notification_calls == []

def test_set_best_reply_on_locked_topic(
    monkeypatch, public_topic, topic_author,
    topic_reply, best_reply_spies
):
    calls, notification_calls = best_reply_spies

    locked_topic = public_topic.model_copy(
        update={'is_locked': True}
    )

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: locked_topic
    )

    with pytest.raises(ForbiddenError):
        topic_service.set_best_reply(
            public_topic.id,
            topic_reply.id,
            topic_author
    )

    assert calls == []
    assert notification_calls == []

def test_best_reply_notification_failure(
    monkeypatch, public_topic, topic_author, topic_reply
):
    updated_topic = public_topic.model_copy(
        update={'best_reply_id': topic_reply.id}
    )


    topics = iter([public_topic, updated_topic])

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: next(topics)
    )

    monkeypatch.setattr(
        reply_repository,
        'get_by_id',
        lambda reply_id: topic_reply
    )

    monkeypatch.setattr(
        topic_repository,
        'set_best_reply',
        lambda topic_id, reply_id: 1
    )

    def fake_notify_best_reply(topic, reply, user):
        raise RuntimeError('Notification failed')

    monkeypatch.setattr(
        topic_service.notification_service,
        'notify_best_reply',
        fake_notify_best_reply
    )

    result = topic_service.set_best_reply(
        public_topic.id,
        topic_reply.id,
        topic_author
    )

    assert result.best_reply_id == topic_reply.id

def test_create_topic_with_nonexistent_tags(monkeypatch):
    data = TopicCreate(
        title='This is a valid test title',
        content='There is enough stuff for a valid test content',
        category_id=1,
        tag_ids=[999]
    )

    monkeypatch.setattr(
        topic_repository,
        'category_exists',
        lambda category_id: True
    )

    monkeypatch.setattr(
        tag_repository,
        'get_tags_by_ids',
        lambda tag_ids: []
    )

    with pytest.raises(BadRequestError):
        topic_service.create_topic(data, 1)

def test_update_topic_with_nonexistent_tags(
    monkeypatch, public_topic, topic_author
):
    data = TopicUpdate(tag_ids=[999])

    monkeypatch.setattr(
        topic_repository,
        'get_topic_by_id',
        lambda topic_id: public_topic
    )

    monkeypatch.setattr(
        tag_repository,
        'get_tags_by_ids',
        lambda tag_ids: []
    )

    with pytest.raises(BadRequestError):
        topic_service.update_topic(
            public_topic.id,
            data,
            topic_author
        )