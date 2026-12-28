BEGIN TRANSACTION;
CREATE TABLE admins(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT);
INSERT INTO "admins" VALUES(1,'admin','scrypt:32768:8:1$129XVKQKk4M40689$6ac4d63c98af1a32f97cd514b398a0c2477be53de5ffecdf0fd335a14a21471c39fdfcffe1f4b4a869464eead74060d4fd2e0147c37bfa80e42c50b00c8aaba0');
CREATE TABLE applications(id INTEGER PRIMARY KEY, child TEXT, dob TEXT, level TEXT,
      parent TEXT, phone TEXT, email TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE items(id INTEGER PRIMARY KEY, kind TEXT, title TEXT, body TEXT, image TEXT DEFAULT '', date TEXT DEFAULT '', pos INTEGER DEFAULT 0);
INSERT INTO "items" VALUES(1,'facility','Comfortable classrooms','Bright, airy rooms.','','',0);
INSERT INTO "items" VALUES(2,'facility','Science and computer lab','Practical lessons.','','',0);
INSERT INTO "items" VALUES(3,'facility','Sports','Space to play and train.','','',0);
INSERT INTO "items" VALUES(4,'facility','Library','Books and quiet reading.','','',0);
INSERT INTO "items" VALUES(5,'program','Academics','English, mathematics, science and more.','','',0);
INSERT INTO "items" VALUES(6,'program','Digital and technology','Computing skills.','','',0);
INSERT INTO "items" VALUES(7,'program','Sports and health','Fitness and teamwork.','','',0);
INSERT INTO "items" VALUES(8,'program','Arts and culture','Music, dance and art.','','',0);
INSERT INTO "items" VALUES(9,'about','Our mission','To give every child a sound education and good character.','','',0);
INSERT INTO "items" VALUES(10,'about','Our vision','Curious, respectful pupils ready for senior high.','','',0);
INSERT INTO "items" VALUES(11,'stage','Creche to Kindergarten','Play, language, phonics and early numbers.','','',0);
INSERT INTO "items" VALUES(12,'stage','Primary 1 to 6','Core subjects, languages, computing and creative arts.','','',0);
INSERT INTO "items" VALUES(13,'stage','JHS 1 to 3','Core subjects and BECE preparation.','','',0);
INSERT INTO "items" VALUES(14,'gallery','Learning together','Pupils working and learning in a welcoming classroom.','/static/demo/class.jpg','',0);
INSERT INTO "items" VALUES(15,'gallery','Science and computing','Hands-on learning in our practical lab.','/static/demo/lab.jpg','',1);
INSERT INTO "items" VALUES(16,'gallery','Creative arts','Music, dance and art encourage imagination.','/static/demo/arts.jpg','',2);
INSERT INTO "items" VALUES(17,'gallery','Sports and health','Active play builds teamwork and confidence.','/static/demo/sport.jpg','',3);
INSERT INTO "items" VALUES(18,'gallery','Reading and discovery','A quiet place for books and learning.','/static/demo/library.jpg','',4);
INSERT INTO "items" VALUES(19,'gallery','A bright school community','A place where every child can grow.','/static/demo/school.jpg','',5);
CREATE TABLE messages(id INTEGER PRIMARY KEY, name TEXT, phone TEXT, body TEXT,
      created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE news(id INTEGER PRIMARY KEY, title TEXT, body TEXT,
      created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT);
INSERT INTO "settings" VALUES('logo','/static/kjs.png');
INSERT INTO "settings" VALUES('school','KING JESUS SCHOOL');
INSERT INTO "settings" VALUES('tagline','EDUCATION, BEST INVESTMENT');
INSERT INTO "settings" VALUES('hero_title','Raising a generation that is bright, confident and ready to lead');
INSERT INTO "settings" VALUES('hero_text','Quality education from creche to JHS, combining strong learning, good character and technology.');
INSERT INTO "settings" VALUES('hero_image','/static/demo/school.jpg');
INSERT INTO "settings" VALUES('points','Quality curriculum
Caring teachers
Active clubs
Good character');
INSERT INTO "settings" VALUES('fac_title','Learning spaces designed for every child');
INSERT INTO "settings" VALUES('fac_text','Bright classrooms, practical science, sport and reading spaces that help pupils learn with confidence.');
INSERT INTO "settings" VALUES('prog_title','A balanced education, every day');
INSERT INTO "settings" VALUES('prog_text','From foundational literacy to digital skills and creative expression, every programme helps pupils grow.');
INSERT INTO "settings" VALUES('cta_title','Give your child a confident start');
INSERT INTO "settings" VALUES('cta_text','Admissions are open from creche through Junior High. Visit our campus, meet our team and discover a caring community where every child is known and supported.');
INSERT INTO "settings" VALUES('stats','Creche–JHS|Learning stages
4|Core programmes
1|Caring community
All|Pupils welcomed');
INSERT INTO "settings" VALUES('quote','Discover the difference a caring school community can make.');
INSERT INTO "settings" VALUES('quote_by','King Jesus School');
INSERT INTO "settings" VALUES('about','We nurture curious, respectful learners from creche through Junior High with strong academics, good character and a joyful school community.');
INSERT INTO "settings" VALUES('address','Your address, Accra');
INSERT INTO "settings" VALUES('phone','000 000 0000');
INSERT INTO "settings" VALUES('email','info@example.com');
INSERT INTO "settings" VALUES('hours','Monday to Friday, 7:00 to 15:00');
INSERT INTO "settings" VALUES('location_url','');
INSERT INTO "settings" VALUES('facebook_url','');
INSERT INTO "settings" VALUES('tiktok_url','');
INSERT INTO "settings" VALUES('studio_url','');
COMMIT;
