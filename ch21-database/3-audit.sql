-- MariaDB에 포함된 감사 플러그인(server_audit)을 켠다
INSTALL SONAME 'server_audit';
SET GLOBAL server_audit_events = 'CONNECT,QUERY,TABLE';
SET GLOBAL server_audit_logging = ON;
