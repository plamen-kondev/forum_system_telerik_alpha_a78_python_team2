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
```