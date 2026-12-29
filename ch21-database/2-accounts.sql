-- 업무별로 계정을 나누고 필요한 권한만 준다
USE market;
CREATE USER 'web'@'172.16.10.%' IDENTIFIED BY 'Web#2027';
GRANT SELECT, INSERT ON market.orders TO 'web'@'172.16.10.%';
GRANT UPDATE (status) ON market.orders TO 'web'@'172.16.10.%';
-- 상담팀은 전화번호를 마스킹한 뷰로 조회한다
CREATE VIEW members_cs AS SELECT id, name, CONCAT('***-****-', RIGHT(phone, 4)) AS phone FROM members;
CREATE ROLE cs_role;
GRANT SELECT ON market.members_cs TO cs_role;
CREATE USER 'cs1'@'172.16.10.%' IDENTIFIED BY 'Cs#2027';
GRANT cs_role TO 'cs1'@'172.16.10.%';
SET DEFAULT ROLE cs_role FOR 'cs1'@'172.16.10.%';
DROP USER 'web_old'@'%';
