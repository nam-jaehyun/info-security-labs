-- 전화번호를 암호화해 저장한 테이블. 실제로는 키를 DB 밖(KMS)에 두어야 한다. 여기서는 실습용 값을 쓴다
USE market;
CREATE TABLE members_enc (id INT PRIMARY KEY, phone VARBINARY(32));
INSERT INTO members_enc SELECT id, AES_ENCRYPT(phone, 'lab-key') FROM members;
