-- Demo data for Hot Takes. Run after schema.sql:
-- mariadb -h 127.0.0.1 -u forum_user -pforum_pass < db/seed.sql
--
-- Every demo user has the same password: hottakes123
--   admin       - admin account
--   troll_tony  - blocked account (can log in, can't post)
--   everyone else is a regular user
USE hot_takes;

-- ===== Categories =====
INSERT INTO categories (id, name) VALUES
    (1, 'Food'),
    (2, 'Cars'),
    (3, 'Travel'),
    (4, 'Gaming'),
    (5, 'Music'),
    (6, 'Tech');

-- ===== Tags =====
INSERT INTO tags (id, name) VALUES
    (1, 'food'),
    (2, 'cars'),
    (3, 'travel'),
    (4, 'gaming'),
    (5, 'music'),
    (6, 'technology'),
    (7, 'science'),
    (8, 'society'),
    (9, 'programming'),
    (10, 'lifestyle');

-- ===== Users =====
-- password_hash is the bcrypt hash of "hottakes123" (same format the app creates on register)
INSERT INTO users (id, first_name, last_name, email, username, password_hash, role, is_blocked, created_at) VALUES
    (1,  'Site',      'Admin',     'admin@hottakes.test',    'admin',      '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'admin', FALSE, NOW() - INTERVAL 60 DAY),
    (2,  'Nikol',     'Dimitrova', 'nikol@hottakes.test',    'nikol_d',    '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 45 DAY),
    (3,  'Georgi',    'Petrov',    'georgi@hottakes.test',   'georgi.p',   '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 44 DAY),
    (4,  'Elena',     'Vasileva',  'elena@hottakes.test',    'elena_v',    '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 40 DAY),
    (5,  'Martin',    'Kolev',     'martin@hottakes.test',   'martin99',   '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 38 DAY),
    (6,  'Desislava', 'Todorova',  'desi@hottakes.test',     'desi.t',     '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 35 DAY),
    (7,  'Alexander', 'Marinov',   'alex@hottakes.test',     'alex_m',     '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 30 DAY),
    (8,  'Viktoria',  'Stoyanova', 'viktoria@hottakes.test', 'viktoria',   '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 28 DAY),
    (9,  'Boris',     'Kirov',     'boris@hottakes.test',    'bobby_k',    '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  FALSE, NOW() - INTERVAL 25 DAY),
    (10, 'Anton',     'Georgiev',  'tony@hottakes.test',     'troll_tony', '$2b$12$vWput30H5kFP./HleZAXK.Dx8KSi8D890iUbGJMg0UWGVvyCMnJFK', 'user',  TRUE,  NOW() - INTERVAL 20 DAY);

-- ===== Topics =====
-- Dates are relative to NOW(), so the forum always looks recently active.
-- Topic 12 is locked (by an admin), 13 and 14 are private (members only).
INSERT INTO topics (id, author_id, category_id, title, content, is_locked, is_private, created_at) VALUES
    (1,  2,  1, 'Pineapple on pizza is the best topping ever made',
        'Sweet and salty is the best combination in food and pineapple with ham proves it. People who hate it have simply never had a good one.',
        FALSE, FALSE, NOW() - INTERVAL 18 DAY),
    (2,  3,  2, 'Manual gearboxes are pointless in city traffic',
        'Everyone loves to say manuals are more fun, but in Sofia traffic you spend half an hour pressing the clutch. Automatics won and that is fine.',
        FALSE, FALSE, NOW() - INTERVAL 17 DAY),
    (3,  4,  3, 'Paris is the most overrated city in Europe',
        'Crowded, expensive and the famous sights look smaller than on photos. Lisbon, Porto or Krakow give you a much better trip for half the price.',
        FALSE, FALSE, NOW() - INTERVAL 16 DAY),
    (4,  5,  4, 'Single-player games are better than online ones',
        'A good story game stays with you for years. Online shooters are the same five minutes on repeat with someone shouting in your headset.',
        FALSE, FALSE, NOW() - INTERVAL 14 DAY),
    (5,  6,  5, 'Vinyl does not sound better than streaming',
        'Vinyl is a nice hobby and the covers look great, but in a blind test almost nobody hears a difference against a good lossless stream.',
        FALSE, FALSE, NOW() - INTERVAL 13 DAY),
    (6,  7,  6, 'Tabs are better than spaces and I will defend it',
        'Tabs let everyone choose their own indentation width and the files are smaller. Spaces only won because of style guides, not because they are better.',
        FALSE, FALSE, NOW() - INTERVAL 11 DAY),
    (7,  8,  1, 'Breakfast is the least important meal of the day',
        'The breakfast myth was pushed by cereal companies. A coffee in the morning and a proper lunch is all most people need to get through the day.',
        FALSE, FALSE, NOW() - INTERVAL 10 DAY),
    (8,  9,  2, 'Electric cars will not replace petrol cars here soon',
        'There are not enough chargers outside the big cities and most people park on the street. Hybrids make far more sense in Bulgaria for the next ten years.',
        FALSE, FALSE, NOW() - INTERVAL 8 DAY),
    (9,  2,  3, 'All-inclusive holidays are the best kind of holiday',
        'No planning, no looking for restaurants, no surprise bills. You actually rest instead of walking twenty kilometres a day with a backpack.',
        FALSE, FALSE, NOW() - INTERVAL 7 DAY),
    (10, 3,  4, 'Mobile games deserve more respect from PC gamers',
        'Some of the most creative games of the last years came out on phones first. Not every good game needs a graphics card that costs a salary.',
        FALSE, FALSE, NOW() - INTERVAL 5 DAY),
    (11, 5,  6, 'Dark mode is overrated for most people and apps',
        'In a bright room light mode is easier to read. Dark mode is great at night, but making it the only option in every app is a fashion, not a feature.',
        FALSE, FALSE, NOW() - INTERVAL 4 DAY),
    (12, 10, 5, 'Everyone who says they like jazz is just pretending',
        'Nobody actually enjoys jazz. People only say they like it to look interesting at parties. Change my mind, but you will not.',
        TRUE,  FALSE, NOW() - INTERVAL 3 DAY),
    (13, 4,  3, 'Planning a Balkan road trip next summer - members only',
        'Thinking about two weeks through North Macedonia, Albania and Montenegro by car. Let us collect routes, places to sleep and must-see stops here.',
        FALSE, TRUE,  NOW() - INTERVAL 2 DAY),
    (14, 7,  6, 'Study group: questions about our Python final project',
        'Private topic for our study group. Post questions about FastAPI, the database or the tests here so we do not lose them in the chat.',
        FALSE, TRUE,  NOW() - INTERVAL 30 HOUR),
    (15, 6,  1, 'Banitsa beats every croissant you can buy in Paris',
        'A fresh banitsa with ayran in the morning is better than any croissant. Crispy, filling and cheap. French bakeries are mostly marketing.',
        FALSE, FALSE, NOW() - INTERVAL 20 HOUR);

-- ===== Topic tags =====
INSERT INTO topic_tags (topic_id, tag_id) VALUES
    (1, 1),
    (2, 2),
    (3, 3),
    (4, 4),
    (5, 5),
    (6, 9),
    (6, 6),
    (7, 1),
    (8, 2),
    (9, 3),
    (10, 4),
    (11, 6),
    (12, 5),
    (13, 3),
    (14, 9),
    (14, 6),
    (15, 1);

-- ===== Private topic members =====
INSERT INTO topic_members (topic_id, user_id, added_at) VALUES
    (13, 2, NOW() - INTERVAL 2 DAY),
    (13, 8, NOW() - INTERVAL 2 DAY),
    (14, 5, NOW() - INTERVAL 30 HOUR),
    (14, 6, NOW() - INTERVAL 29 HOUR);

-- ===== Replies =====
INSERT INTO replies (id, topic_id, author_id, content, created_at) VALUES
    -- 1: pineapple pizza
    (1,  1, 3,  'Absolutely not. Fruit has no place on a pizza, this is a crime against Italy.', NOW() - INTERVAL 18 DAY + INTERVAL 2 HOUR),
    (2,  1, 6,  'Hawaiian pizza was invented in Canada, so Italy has nothing to do with it. I am with Nikol.', NOW() - INTERVAL 18 DAY + INTERVAL 5 HOUR),
    (3,  1, 9,  'It is fine once a year. Every week is too much.', NOW() - INTERVAL 17 DAY),
    -- 2: manual gearboxes
    (4,  2, 9,  'On a mountain road a manual is still more fun. In the city I agree, automatic every time.', NOW() - INTERVAL 17 DAY + INTERVAL 3 HOUR),
    (5,  2, 5,  'Modern automatics are faster and use less fuel too. The only argument left is nostalgia.', NOW() - INTERVAL 16 DAY),
    (6,  2, 8,  'Learned on a manual and never going back. It keeps you focused on the road.', NOW() - INTERVAL 16 DAY + INTERVAL 6 HOUR),
    -- 3: Paris
    (7,  3, 2,  'The museums alone are worth it. You just have to avoid going in August.', NOW() - INTERVAL 16 DAY + INTERVAL 4 HOUR),
    (8,  3, 7,  'Lisbon was the best city trip I have ever had, so I agree with the second part.', NOW() - INTERVAL 15 DAY),
    (9,  3, 6,  'Go to the small neighbourhoods instead of the Eiffel tower and it is a different city.', NOW() - INTERVAL 15 DAY + INTERVAL 8 HOUR),
    -- 4: single-player games
    (10, 4, 3,  'Playing online with friends is the whole point. A story game you finish once and that is it.', NOW() - INTERVAL 14 DAY + INTERVAL 1 HOUR),
    (11, 4, 7,  'Both have their place. Story games on weekends, a few online rounds after work.', NOW() - INTERVAL 13 DAY),
    -- 5: vinyl
    (12, 5, 4,  'It is not about the sound, it is about sitting down and listening to a whole album.', NOW() - INTERVAL 13 DAY + INTERVAL 2 HOUR),
    (13, 5, 9,  'Did the blind test with friends. Nobody could tell the difference. Case closed.', NOW() - INTERVAL 12 DAY),
    (14, 5, 2,  'Vinyl sounds warmer, everyone who has a good turntable knows it.', NOW() - INTERVAL 12 DAY + INTERVAL 5 HOUR),
    -- 6: tabs vs spaces
    (15, 6, 5,  'PEP 8 says four spaces. In Python this discussion is over.', NOW() - INTERVAL 11 DAY + INTERVAL 1 HOUR),
    (16, 6, 3,  'Tabs for indentation, spaces for alignment. Everyone wins.', NOW() - INTERVAL 11 DAY + INTERVAL 3 HOUR),
    (17, 6, 6,  'Just let the formatter decide and never think about it again.', NOW() - INTERVAL 10 DAY),
    -- 7: breakfast
    (18, 7, 9,  'Try skipping breakfast before a football match and tell me how it goes.', NOW() - INTERVAL 10 DAY + INTERVAL 2 HOUR),
    (19, 7, 4,  'Coffee and nothing else until lunch, I have done it for years.', NOW() - INTERVAL 9 DAY),
    -- 8: electric cars
    (20, 8, 3,  'Charging at home overnight is cheaper than any petrol station. If you have a garage it already makes sense.', NOW() - INTERVAL 8 DAY + INTERVAL 3 HOUR),
    (21, 8, 7,  'Agree about hybrids. The charging map outside Sofia, Plovdiv and Varna is still almost empty.', NOW() - INTERVAL 7 DAY),
    (22, 8, 2,  'Ten years is a long time. Five years ago nobody here had an electric car at all.', NOW() - INTERVAL 7 DAY + INTERVAL 4 HOUR),
    -- 9: all-inclusive
    (23, 9, 4,  'You never see the real country from a resort. Might as well stay at home with a pool.', NOW() - INTERVAL 7 DAY + INTERVAL 2 HOUR),
    (24, 9, 8,  'With small kids all-inclusive is the only holiday where the parents rest too.', NOW() - INTERVAL 6 DAY),
    -- 10: mobile games
    (25, 10, 5, 'Too many of them are built around ads and paying to skip waiting. That is why they get no respect.', NOW() - INTERVAL 5 DAY + INTERVAL 2 HOUR),
    (26, 10, 6, 'Some puzzle games on the phone are better designed than most big releases.', NOW() - INTERVAL 4 DAY),
    -- 11: dark mode
    (27, 11, 7, 'My eyes disagree. Dark mode everywhere, all day.', NOW() - INTERVAL 4 DAY + INTERVAL 1 HOUR),
    (28, 11, 2, 'Fair point. As long as there is a switch, everyone is happy.', NOW() - INTERVAL 3 DAY),
    -- 12: jazz (locked)
    (29, 12, 6, 'Some of us genuinely enjoy it. Have you tried listening to Kind of Blue start to finish?', NOW() - INTERVAL 3 DAY + INTERVAL 2 HOUR),
    (30, 12, 1, 'Locking this topic. Challenge opinions, not people.', NOW() - INTERVAL 3 DAY + INTERVAL 4 HOUR),
    -- 13: Balkan road trip (private)
    (31, 13, 2, 'Lake Ohrid is a must. Two nights there at least.', NOW() - INTERVAL 2 DAY + INTERVAL 3 HOUR),
    (32, 13, 8, 'Add the Albanian coast south of Vlora, the beaches are amazing in June.', NOW() - INTERVAL 1 DAY),
    -- 14: study group (private)
    (33, 14, 5, 'How do you test a service without a real database? Mine keeps connecting to MariaDB.', NOW() - INTERVAL 28 HOUR),
    (34, 14, 6, 'Patch the repository with unittest.mock where the service imports it, not where it is defined.', NOW() - INTERVAL 26 HOUR),
    -- 15: banitsa
    (35, 15, 2, 'Banitsa with ayran is unbeatable. Croissants are just butter and air.', NOW() - INTERVAL 18 HOUR),
    (36, 15, 4, 'A real croissant from a good Paris bakery is something else. You are comparing the best banitsa to an average croissant.', NOW() - INTERVAL 15 HOUR);

-- ===== Best replies =====
-- Chosen by the topic author; always a reply from the same topic.
UPDATE topics SET best_reply_id = 2  WHERE id = 1;
UPDATE topics SET best_reply_id = 5  WHERE id = 2;
UPDATE topics SET best_reply_id = 9  WHERE id = 3;
UPDATE topics SET best_reply_id = 16 WHERE id = 6;
UPDATE topics SET best_reply_id = 21 WHERE id = 8;
UPDATE topics SET best_reply_id = 34 WHERE id = 14;

-- The updates above set updated_at (ON UPDATE CURRENT_TIMESTAMP), but the topics were not edited
UPDATE topics SET updated_at = NULL;

-- ===== Votes =====
-- is_like: TRUE = upvote, FALSE = downvote. One vote per user per reply (composite primary key).
INSERT INTO reply_votes (user_id, reply_id, is_like) VALUES
    (2, 1, FALSE), (4, 1, TRUE),  (5, 1, TRUE),  (8, 1, FALSE),
    (3, 2, FALSE), (4, 2, TRUE),  (5, 2, TRUE),  (7, 2, TRUE),  (8, 2, TRUE),
    (2, 3, TRUE),  (7, 3, TRUE),
    (3, 4, TRUE),  (6, 4, TRUE),
    (2, 5, TRUE),  (3, 5, TRUE),  (4, 5, TRUE),  (7, 5, TRUE),
    (5, 6, FALSE), (9, 6, TRUE),
    (4, 7, FALSE), (8, 7, TRUE),
    (2, 8, TRUE),  (4, 8, TRUE),  (5, 8, TRUE),
    (2, 9, TRUE),  (4, 9, TRUE),  (8, 9, TRUE),  (9, 9, TRUE),
    (5, 10, FALSE), (9, 10, TRUE),
    (3, 11, TRUE), (5, 11, TRUE), (6, 11, TRUE),
    (6, 12, TRUE), (8, 12, TRUE),
    (3, 13, TRUE), (5, 13, TRUE), (6, 13, TRUE),
    (4, 14, FALSE), (6, 14, FALSE), (9, 14, FALSE),
    (3, 15, TRUE), (6, 15, TRUE), (9, 15, TRUE), (7, 15, FALSE),
    (2, 16, TRUE), (5, 16, TRUE), (7, 16, TRUE), (8, 16, TRUE),
    (7, 17, TRUE),
    (2, 18, TRUE), (8, 18, TRUE),
    (8, 19, TRUE), (9, 19, FALSE),
    (9, 20, TRUE), (7, 20, FALSE),
    (3, 21, TRUE), (8, 21, TRUE), (9, 21, TRUE), (5, 21, TRUE),
    (3, 22, TRUE),
    (2, 23, FALSE), (6, 23, TRUE),
    (2, 24, TRUE), (6, 24, TRUE), (9, 24, TRUE),
    (2, 25, TRUE), (7, 25, TRUE),
    (3, 26, TRUE), (5, 26, FALSE),
    (5, 27, FALSE), (8, 27, TRUE),
    (5, 28, TRUE), (7, 28, TRUE), (3, 28, TRUE),
    (2, 29, TRUE), (4, 29, TRUE), (8, 29, TRUE),
    (2, 30, TRUE), (6, 30, TRUE), (9, 30, TRUE),
    (4, 31, TRUE), (8, 31, TRUE),
    (2, 32, TRUE), (4, 32, TRUE),
    (6, 33, TRUE),
    (5, 34, TRUE), (7, 34, TRUE),
    (4, 35, FALSE), (6, 35, TRUE), (8, 35, TRUE),
    (2, 36, FALSE), (3, 36, TRUE);



-- ===== Notifications =====
-- Demo notifications for nikol_d about real replies in her topics 1 and 9,
-- so the bell has something to show right after setup (the two newest are unread).
-- No rows in notification_settings: every user has the defaults (both on).
INSERT INTO notifications (user_id, type, message, link, is_read, created_at) VALUES
    (2, 'reply', 'georgi.p replied to your take "Pineapple on pizza is the best topping ever made"', '/topics/1', TRUE,  NOW() - INTERVAL 18 DAY + INTERVAL 2 HOUR),
    (2, 'reply', 'desi.t replied to your take "Pineapple on pizza is the best topping ever made"',   '/topics/1', TRUE,  NOW() - INTERVAL 18 DAY + INTERVAL 5 HOUR),
    (2, 'reply', 'elena_v replied to your take "All-inclusive holidays are the best kind of holiday"', '/topics/9', FALSE, NOW() - INTERVAL 7 DAY + INTERVAL 2 HOUR),
    (2, 'reply', 'viktoria replied to your take "All-inclusive holidays are the best kind of holiday"', '/topics/9', FALSE, NOW() - INTERVAL 6 DAY);




-- ===== Reports =====
-- Open reports so the admin panel has something to review right after setup:
-- troll_tony's jazz topic is reported by two people (one decision closes both),
-- a reply that is off-topic, and troll_tony himself. One older report is already resolved.
-- snapshot is a copy of the reported text, the same thing the app saves.
INSERT INTO reports (reporter_id, target_type, target_id, reported_user_id, reason, comment, snapshot, link, status, action, resolved_by, created_at, resolved_at) VALUES
    (4, 'topic', 12, 10, 'offensive',  '', 'Everyone who says they like jazz is just pretending', '/topics/12', 'open', NULL, NULL, NOW() - INTERVAL 2 DAY, NULL),
    (6, 'topic', 12, 10, 'harassment', 'Calls everyone who disagrees a liar.', 'Everyone who says they like jazz is just pretending', '/topics/12', 'open', NULL, NULL, NOW() - INTERVAL 1 DAY, NULL),
    (6, 'reply', 18, 9,  'off_topic',  '', 'Try skipping breakfast before a football match and tell me how it goes.', '/topics/7', 'open', NULL, NULL, NOW() - INTERVAL 5 HOUR, NULL),
    (2, 'user',  10, 10, 'harassment', 'Insults people in almost every topic he posts in.', 'troll_tony', '', 'open', NULL, NULL, NOW() - INTERVAL 3 HOUR, NULL),
    (8, 'reply', 21, 7,  'spam',       '', 'Agree about hybrids. The charging map outside Sofia, Plovdiv and Varna is still almost empty.', '/topics/8', 'resolved', 'dismissed', 1, NOW() - INTERVAL 9 DAY, NOW() - INTERVAL 8 DAY);

-- The notifications those reports would have created: admin got one per report,
-- viktoria got the "reviewed" message for the dismissed one.
INSERT INTO notifications (user_id, type, message, link, is_read, created_at) VALUES
    (1, 'report', 'New report: Spam in "Agree about hybrids. The charging map outside Sofia, Plovdiv..."', '/admin/reports', TRUE,  NOW() - INTERVAL 9 DAY),
    (8, 'report', 'Your report about "Agree about hybrids. The charging map outside Sofia, Plovdiv..." was reviewed', '/', TRUE, NOW() - INTERVAL 8 DAY),
    (1, 'report', 'New report: Offensive language in "Everyone who says they like jazz is just pretending"', '/admin/reports', FALSE, NOW() - INTERVAL 2 DAY),
    (1, 'report', 'New report: Harassment in "Everyone who says they like jazz is just pretending"', '/admin/reports', FALSE, NOW() - INTERVAL 1 DAY),
    (1, 'report', 'New report: Off-topic in "Try skipping breakfast before a football match and tell me h..."', '/admin/reports', FALSE, NOW() - INTERVAL 5 HOUR),
    (1, 'report', 'New report: Harassment in "troll_tony"', '/admin/reports', FALSE, NOW() - INTERVAL 3 HOUR);