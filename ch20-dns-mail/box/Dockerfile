FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends bind9 bind9-dnsutils bind9-utils python3 python3-dkim python3-spf openssl \
    && rm -rf /var/lib/apt/lists/*
