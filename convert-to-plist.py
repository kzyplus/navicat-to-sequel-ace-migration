#!/usr/bin/env python3
"""
Navicat NCX to Sequel Ace plist converter
NCXファイルからSequel Ace用のplistファイルを生成します
"""

import sys
import plistlib
from pathlib import Path

# navicat-decryptのパスを追加
sys.path.insert(0, '/app/navicat-decrypt/python3')

def convert_to_sequel_ace_plist(ncx_file_path, output_path):
    """
    NCXファイルを読み込んでSequel Ace用のplistに変換
    """
    # NCXファイルから接続情報を読み込み
    connections = read_ncx_file(ncx_file_path)

    # Sequel Ace用のplist構造を作成
    favorites = []

    for conn in connections:
        favorite = {
            'name': conn.get('ConnectionName', 'Untitled'),
            'type': 1 if conn.get('SSH_Host') else 0,  # 0=TCP/IP, 1=SSH
            'database': '',
            'socket': '',
            'colorIndex': -1,
            'isPasswordInKeychain': False,
        }

        # 基本的な接続情報
        if conn.get('Host'):
            favorite['host'] = conn['Host']
        if conn.get('Port'):
            favorite['port'] = str(conn['Port'])
        if conn.get('UserName'):
            favorite['user'] = conn['UserName']
        if conn.get('Password'):
            favorite['password'] = conn['Password']

        # SSH接続情報
        if conn.get('SSH_Host'):
            favorite['sshHost'] = conn['SSH_Host']
        if conn.get('SSH_Port'):
            favorite['sshPort'] = str(conn['SSH_Port'])
        if conn.get('SSH_UserName'):
            favorite['sshUser'] = conn['SSH_UserName']
        if conn.get('SSH_Password'):
            favorite['sshPassword'] = conn['SSH_Password']

        favorites.append(favorite)

    # plist形式に変換
    plist_data = {
        'Favorites Root': {
            'Children': favorites,
            'IsExpanded': True,
            'Name': 'Root'
        }
    }

    # plistファイルとして保存
    with open(output_path, 'wb') as f:
        plistlib.dump(plist_data, f, fmt=plistlib.FMT_XML)

    return len(favorites)

def read_ncx_file(ncx_path):
    """
    NCXファイルから接続情報を読み込む
    NcxReaderモジュールを使用
    """
    import xml.etree.ElementTree as ET
    from NavicatCipher import Navicat12Crypto

    connections = []

    try:
        tree = ET.parse(ncx_path)
        root = tree.getroot()

        # すべてのConnection要素を処理
        for conn_elem in root.findall('.//Connection'):
            conn = {}

            # 接続名
            conn['ConnectionName'] = conn_elem.get('ConnectionName', '')

            # ホスト情報
            conn['Host'] = conn_elem.get('Host', 'localhost')
            conn['Port'] = int(conn_elem.get('Port', '3306'))
            conn['UserName'] = conn_elem.get('UserName', '')

            # パスワードの復号化
            encrypted_pwd = conn_elem.get('Password', '')
            if encrypted_pwd:
                try:
                    cipher = Navicat12Crypto()
                    conn['Password'] = cipher.DecryptStringForNCX(encrypted_pwd)
                except:
                    conn['Password'] = ''

            # SSH情報
            ssh_host = conn_elem.get('SSH_Host', '')
            if ssh_host:
                conn['SSH_Host'] = ssh_host
                conn['SSH_Port'] = int(conn_elem.get('SSH_Port', '22'))
                conn['SSH_UserName'] = conn_elem.get('SSH_UserName', '')

                # SSHパスワードの復号化
                ssh_encrypted_pwd = conn_elem.get('SSH_Password', '')
                if ssh_encrypted_pwd:
                    try:
                        cipher = Navicat12Crypto()
                        conn['SSH_Password'] = cipher.DecryptStringForNCX(ssh_encrypted_pwd)
                    except:
                        conn['SSH_Password'] = ''

            connections.append(conn)

    except Exception as e:
        print(f"エラー: NCXファイルの読み込みに失敗しました: {e}", file=sys.stderr)
        sys.exit(1)

    return connections

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使い方: convert-to-plist.py <ncx_file> [output_plist]")
        print("例: convert-to-plist.py connections.ncx output.plist")
        sys.exit(1)

    ncx_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'sequel-ace-favorites.plist'

    if not Path(ncx_file).exists():
        print(f"エラー: ファイルが見つかりません: {ncx_file}", file=sys.stderr)
        sys.exit(1)

    try:
        count = convert_to_sequel_ace_plist(ncx_file, output_file)
        print(f"✓ {count}個の接続をplistに変換しました: {output_file}")
        print(f"\nインポート方法:")
        print(f"1. Sequel Aceのメニュー: File → Import → Favorites")
        print(f"2. {output_file} を選択")
        print(f"\n注意: パスワードは保存されない場合があります")
    except Exception as e:
        print(f"エラー: 変換に失敗しました: {e}", file=sys.stderr)
        sys.exit(1)
