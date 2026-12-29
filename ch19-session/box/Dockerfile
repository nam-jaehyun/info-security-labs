FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends nginx openssl python3 curl \
    && rm -rf /var/lib/apt/lists/* /etc/nginx/sites-enabled/default
