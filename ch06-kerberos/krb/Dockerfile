# KDC, 클라이언트, 서비스 서버가 함께 쓰는 이미지: MIT Kerberos 도구
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        krb5-kdc krb5-admin-server krb5-user iproute2 \
    && rm -rf /var/lib/apt/lists/*
COPY krb5.conf /etc/krb5.conf
COPY kdc.conf /etc/krb5kdc/kdc.conf
