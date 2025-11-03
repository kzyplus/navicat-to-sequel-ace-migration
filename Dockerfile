FROM python:3.11-slim

# 作業ディレクトリを設定
WORKDIR /app

# Gitをインストール
RUN apt-get update && \
    apt-get install -y git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# pycryptodomeをインストール
RUN pip install --no-cache-dir pycryptodome

# 復号化ツールをクローン（navicat-decryptフォルダに）
RUN git clone https://github.com/HyperSine/how-does-navicat-encrypt-password.git navicat-decrypt

# plist変換スクリプトをコピー
COPY convert-to-plist.py /app/
RUN chmod +x /app/convert-to-plist.py

# エントリーポイントスクリプトをコピー
COPY docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

ENTRYPOINT ["docker-entrypoint.sh"]
