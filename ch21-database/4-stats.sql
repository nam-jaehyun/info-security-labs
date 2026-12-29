-- 통계 계정에는 집계 뷰의 권한만 준다. 회원 테이블은 직접 조회할 수 없다
-- stat_open은 비교를 위해 만든 뷰다. 비교한 뒤 권한을 회수한다
USE market;
CREATE VIEW stat_open AS SELECT area, COUNT(*) AS members, AVG(points) AS avg_points FROM members GROUP BY area;
CREATE VIEW stat_safe AS SELECT area, COUNT(*) AS members, AVG(points) AS avg_points FROM members GROUP BY area HAVING COUNT(*) >= 3;
CREATE USER 'stat'@'172.16.10.%' IDENTIFIED BY 'Stat#2027';
GRANT SELECT ON market.stat_open TO 'stat'@'172.16.10.%';
GRANT SELECT ON market.stat_safe TO 'stat'@'172.16.10.%';
