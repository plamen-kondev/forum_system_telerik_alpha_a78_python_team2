# Database relations

Source of `er-diagram.png`. To regenerate the image, paste the code below into https://mermaid.live and export it as PNG.

```mermaid
erDiagram
    users ||--o{ topics : "writes"
    users ||--o{ replies : "writes"
    categories ||--o{ topics : "contains"
    topics ||--o{ replies : "has"
    topics |o--o| replies : "best reply"
    users ||--o{ reply_votes : "casts"
    replies ||--o{ reply_votes : "receives"
    users ||--o{ topic_members : "is member"
    topics ||--o{ topic_members : "has members"
    tags ||--o{ topic_tags : "labels"
    topics ||--o{ topic_tags : "has"
    users ||--o{ tag_requests : "requests / reviews"
    users ||--o{ notifications : "receives"
    users ||--o| notification_settings : "has"
    users ||--o{ reports : "files / is reported / resolves"

    users {
        int id PK
        varchar(32) first_name
        varchar(32) last_name
        varchar(255) email UK
        varchar(16) username UK
        varchar(255) password_hash
        enum role "user | admin"
        boolean is_blocked
        datetime created_at
    }
    categories {
        int id PK
        varchar(32) name UK
    }
    topics {
        int id PK
        int author_id FK
        int category_id FK
        varchar(128) title
        text content
        boolean is_locked
        boolean is_private
        int best_reply_id FK "nullable"
        datetime created_at
        datetime updated_at "nullable"
    }
    replies {
        int id PK
        int topic_id FK
        int author_id FK
        text content
        datetime created_at
        datetime updated_at "nullable"
    }
    reply_votes {
        int user_id PK,FK
        int reply_id PK,FK
        boolean is_like "true = like, false = dislike"
    }
    topic_members {
        int topic_id PK,FK
        int user_id PK,FK
        datetime added_at
    }
    tags {
        int id PK
        varchar(16) name UK
        datetime created_at
    }
    topic_tags {
        int topic_id PK,FK
        int tag_id PK,FK
    }
    tag_requests {
        int id PK
        varchar(16) name
        int requested_by FK
        enum status "pending | approved | rejected"
        int reviewed_by FK "nullable"
        datetime created_at
        datetime reviewed_at "nullable"
    }
    notifications {
        int id PK
        int user_id FK
        enum type "reply | report"
        varchar(255) message
        varchar(255) link
        boolean is_read
        datetime created_at
    }
    notification_settings {
        int user_id PK,FK
        boolean notify_own_topics
        boolean notify_joined_topics
    }
    reports {
        int id PK
        int reporter_id FK
        enum target_type "topic | reply | user"
        int target_id "not a FK, see target_type"
        int reported_user_id FK
        enum reason "spam | offensive | harassment | off_topic | other"
        varchar(500) comment
        varchar(500) snapshot "copy of the reported text"
        varchar(255) link
        enum status "open | resolved"
        enum action "dismissed | deleted | locked | blocked"
        int resolved_by FK "nullable"
        datetime created_at
        datetime resolved_at "nullable"
    }
```