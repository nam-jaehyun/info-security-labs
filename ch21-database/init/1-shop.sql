CREATE DATABASE market CHARACTER SET utf8mb4;
USE market;
CREATE TABLE members (id INT PRIMARY KEY, name VARCHAR(20), phone VARCHAR(20), area VARCHAR(20), points INT);
INSERT INTO members VALUES
 (1001,'김하나','010-0000-1001','서울',1200),(1002,'이두리','010-0000-1002','서울',300),(1003,'박세나','010-0000-1003','서울',4500),
 (1004,'최네오','010-0000-1004','부산',800),(1005,'정다온','010-0000-1005','부산',2600),(1006,'한여름','010-0000-1006','제주',9100);
CREATE TABLE orders (id INT PRIMARY KEY AUTO_INCREMENT, member INT, item VARCHAR(20), amount INT, status VARCHAR(10));
INSERT INTO orders (member,item,amount,status) VALUES (1001,'사과',38000,'paid'),(1003,'쌀',52000,'paid'),(1005,'딸기',19000,'ready');
-- 고치기 전: 웹 서버가 모든 권한을 가진 계정으로 접속한다
CREATE USER 'web_old'@'%' IDENTIFIED BY 'Old#2027';
GRANT ALL PRIVILEGES ON *.* TO 'web_old'@'%';
