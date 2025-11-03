#!/bin/bash

set -e

# 使い方を表示
show_help() {
    cat <<EOF
Navicat to Sequel Ace Password Extractor (Docker版)

使い方:
  # パスワードをテキストファイルで出力
  docker run -v "\$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt

  # Sequel Ace用plistファイルを生成
  docker run -v "\$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist

オプション:
  --plist <ncx_file> <output_plist>    plist形式で出力
  --help, -h                           このヘルプを表示

例:
  # テキスト形式で出力
  docker run -v "\$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt

  # plist形式で出力
  docker run -v "\$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist

EOF
}

# ヘルプ表示
if [ "$#" -eq 0 ] || [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    show_help
    exit 0
fi

# plist変換モード
if [ "$1" = "--plist" ]; then
    if [ "$#" -lt 3 ]; then
        echo "エラー: --plist には NCXファイルと出力パスが必要です" >&2
        echo "使い方: docker run -v \"\$(pwd)\":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist" >&2
        exit 1
    fi

    NCX_FILE="$2"
    OUTPUT_PLIST="$3"

    # ファイルの存在確認
    if [ ! -f "$NCX_FILE" ]; then
        echo "エラー: ファイルが見つかりません: $NCX_FILE" >&2
        exit 1
    fi

    # plist変換を実行
    python3 /app/convert-to-plist.py "$NCX_FILE" "$OUTPUT_PLIST"
    exit 0
fi

# パスワード抽出モード（デフォルト）
NCX_FILE="$1"

# ファイルの存在確認
if [ ! -f "$NCX_FILE" ]; then
    echo "エラー: ファイルが見つかりません: $NCX_FILE" >&2
    echo "ヒント: -v オプションでホストのディレクトリをマウントしてください" >&2
    exit 1
fi

# パスワードを抽出
cd /app/navicat-decrypt/python3
python3 NcxReader.py "$NCX_FILE"
