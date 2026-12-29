FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    wireguard-tools iproute2 iputils-ping curl openssl tcpdump tshark python3 \
    && rm -rf /var/lib/apt/lists/*
