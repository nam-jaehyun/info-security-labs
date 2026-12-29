FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends nftables conntrack iproute2 python3 \
    && rm -rf /var/lib/apt/lists/*
COPY start.sh serve.py try.py /
