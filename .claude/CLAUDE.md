# Navicat → Sequel Ace マイグレーションツール

## プロジェクト概要

Windows版Navicatからエクスポートした接続情報（.ncxファイル）のパスワードを復号化し、Sequel Aceへの移行を支援するDockerツール。

- **言語**: Python 3.11 (Docker内で実行)
- **環境**: Docker/OrbStack
- **対象OS**: macOS
- **特徴**: Python環境不要、Dockerのみで動作

## ファイル構成

```
navicat-to-sequel-ace-migration/
├── README.md                    # ユーザー向けドキュメント（使い方）
├── LICENSE                      # MITライセンス
├── .gitignore                   # Git除外設定（機密ファイル保護）
├── Dockerfile                   # Dockerイメージ定義
├── docker-entrypoint.sh         # エントリーポイントスクリプト
├── convert-to-plist.py          # plist変換スクリプト
├── input/                       # NCXファイルを配置するフォルダ
│   ├── .gitkeep                 # フォルダをGit管理するためのファイル
│   └── connections.ncx          # ユーザーが配置するファイル（Git除外）
├── output/                      # 変換結果が出力されるフォルダ
│   ├── .gitkeep                 # フォルダをGit管理するためのファイル
│   ├── favorites.plist          # plist形式の出力（Git除外）
│   └── passwords.txt            # テキスト形式の出力（Git除外）
├── backup/                      # Sequel Aceバックアップ用フォルダ
│   ├── .gitkeep                 # フォルダをGit管理するためのファイル
│   └── Favorites.plist          # バックアップファイル（Git除外）
└── .claude/
    └── CLAUDE.md                # このファイル
```

## クイックスタート（テスト実行）

### 前提条件

- macOS
- Docker Desktop または OrbStack がインストール済み
- Sequel Ace がインストール済み
- Navicatからエクスポートした `.ncx` ファイル

### 1. NCXファイルを配置

```bash
# Navicatからエクスポートしたファイルをinputフォルダに配置
cp /path/to/your/connections.ncx input/
```

### 2. Dockerイメージをビルド

```bash
docker build -t navicat-extractor .
```

### 3. 両方の形式で変換（推奨）

```bash
# plist形式（接続情報の一括インポート用）
docker run --rm -v "$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist

# テキスト形式（パスワード参照用）
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt
```

## Sequel Aceへのインポート手順

### 重要: パスワードについて

**Sequel Aceのセキュリティ仕様により、Import機能ではパスワードが自動的にキーチェーンに保存されません。**

これはSequel Aceのセキュリティサンドボックス機構による仕様です（[公式ドキュメント](https://sequel-ace.com/get-started/migrating-from-sequel-pro.html)）。

### 方法1: plistインポート + キーチェーン保存（推奨）

接続情報を一括インポートし、パスワードのみ後から設定する方法。

1. **両方の形式を生成**
   ```bash
   # plist形式（接続情報の一括インポート用）
   docker run --rm -v "$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist

   # テキスト形式（パスワード参照用）
   docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt
   ```

2. **Sequel Aceでインポート**
   - メニュー: `File` → `Import` → `Favorites...`
   - `output/favorites.plist` を選択

3. **パスワードをキーチェーンに保存**
   - `output/passwords.txt` を開いてパスワードを確認
   - Sequel Aceで各接続をダブルクリック
   - パスワードフィールドにパスワードを入力
   - 接続時に「パスワードをキーチェーンに保存」にチェック
   - 初回接続でキーチェーンへのアクセス許可ダイアログが表示される（各接続ごとに認可が必要）

4. **SSH鍵の再設定**（SSH接続の場合）
   - SSH Keyタブで秘密鍵ファイルを再選択

### 方法2: 手動入力（確実・セキュア）

全て手動で入力する方法。確実にパスワードをキーチェーンに保存できます。

1. `output/passwords.txt` を開く
2. Sequel Aceで新規接続を作成（`⌘N`）
3. パスワード一覧を参照しながら接続情報を入力
4. 「Add to Favorites」で保存（自動的にキーチェーンに保存される）

## テスト実行（本番適用前の確認）

既存のSequel Aceデータを保護しながらテストする手順。全ての作業をリポジトリ内で完結：

```bash
# Sequel Aceデータの場所を変数化
SEQUEL_ACE_DATA="$HOME/Library/Containers/com.sequel-ace.sequel-ace/Data/Library/Application Support/Sequel Ace/Data"

# 1. 既存データをバックアップ（リポジトリ内のbackupフォルダへ）
cp "$SEQUEL_ACE_DATA/Favorites.plist" backup/

# 2. Sequel Aceを終了
killall "Sequel Ace" 2>/dev/null || echo "Sequel Ace is not running"

# 3. 既存データを削除（バックアップ確認後）
rm "$SEQUEL_ACE_DATA/Favorites.plist"

# 4. 変換したplistをコピー
cp output/favorites.plist "$SEQUEL_ACE_DATA/Favorites.plist"

# 5. Sequel Aceを起動して確認
open -a "Sequel Ace"

# テスト後、元に戻す場合:
# 6. Sequel Aceを終了
killall "Sequel Ace" 2>/dev/null

# 7. バックアップから復元
cp backup/Favorites.plist "$SEQUEL_ACE_DATA/Favorites.plist"

# 8. Sequel Aceを起動
open -a "Sequel Ace"
```

**完全な一括スクリプト:**

```bash
# テスト実行（バックアップ→インポート→確認）
SEQUEL_ACE_DATA="$HOME/Library/Containers/com.sequel-ace.sequel-ace/Data/Library/Application Support/Sequel Ace/Data"
cp "$SEQUEL_ACE_DATA/Favorites.plist" backup/ && \
killall "Sequel Ace" 2>/dev/null && \
rm "$SEQUEL_ACE_DATA/Favorites.plist" && \
cp output/favorites.plist "$SEQUEL_ACE_DATA/Favorites.plist" && \
open -a "Sequel Ace"

# 復元（元に戻す）
killall "Sequel Ace" 2>/dev/null && \
cp backup/Favorites.plist "$SEQUEL_ACE_DATA/Favorites.plist" && \
open -a "Sequel Ace"
```

## 技術的な詳細

### Dockerイメージの構成

- **ベースイメージ**: `python:3.11-slim`
- **インストールパッケージ**: git, pycryptodome
- **外部ツール**: HyperSineの`how-does-navicat-encrypt-password`（`navicat-decrypt/`としてクローン）

### 復号化の仕組み

- **暗号化方式**: Navicat 12/Premium 16のAES暗号化
- **使用モジュール**: `NavicatCipher.Navicat12Crypto`
- **復号化メソッド**: `DecryptStringForNCX()` - NCXファイル専用

### plist形式の構造

```python
{
    'Favorites Root': {
        'Children': [
            {
                'name': '接続名',
                'host': 'ホスト',
                'port': '3306',
                'user': 'ユーザー名',
                'password': '復号化済みパスワード',  # 平文
                'type': 1,  # 0=TCP/IP, 1=SSH
                'sshHost': 'SSHホスト',
                'sshPort': '22',
                'sshUser': 'SSHユーザー',
                'sshPassword': 'SSH復号化済みパスワード',
                'database': '',
                'colorIndex': -1,
                'isPasswordInKeychain': False
            },
            # ...67接続
        ],
        'IsExpanded': True,
        'Name': 'Root'
    }
}
```

## トラブルシューティング

### イメージのリビルド

```bash
docker build --no-cache -t navicat-extractor .
```

### 出力ファイルの確認

```bash
# plist形式の確認
file output/favorites.plist
# → XML 1.0 document text, Unicode text, UTF-8 text

# 接続数の確認
grep -c "<dict>" output/favorites.plist
# → 69 (Root含む)

# パスワードが含まれているか確認
grep -E "(password|Password)" output/favorites.plist | head -10
```

### NCXファイルが見つからない場合

```bash
# NCXファイルの配置確認
ls -la input/

# ない場合はコピー
cp /path/to/connections.ncx input/
```

## セキュリティ上の注意

### 機密ファイルの管理

- `output/passwords.txt` には**平文のパスワード**が含まれる
- 移行完了後は必ず削除：`rm output/passwords.txt`
- `.gitignore`により以下は自動的にGit除外される：
  - `*.ncx`
  - `*-passwords.txt`
  - `input/*`（.gitkeep除く）
  - `output/*`（.gitkeep除く）
  - `backup/*`（.gitkeep除く）
  - `navicat-decrypt/`（Docker内でクローン）

### クリーンアップ

```bash
# 機密ファイルを削除（全フォルダ）
rm -f input/* output/* backup/*

# .gitkeepは残す（フォルダ構造を保持）
# すでに除外されているので何もしなくてもOK

# Dockerイメージを削除
docker rmi navicat-extractor
```

## 開発履歴

### 修正した問題

1. `convert-to-plist.py`の`NcxReader`からの不要なインポートを削除
2. `NavicatCrypto` → `NavicatCipher`にモジュール名を修正
3. `decryptString` → `DecryptStringForNCX`にメソッド名を修正（NCXファイル用）

### 動作確認済み

- plist形式でSequel Aceに正常にインポート
- パスワード復号化が正常に動作
- SSH接続情報も正しく変換
- 大量の接続（60+）でも問題なく動作

## 参考リンク

- [how-does-navicat-encrypt-password](https://github.com/HyperSine/how-does-navicat-encrypt-password) - Navicat復号化ツール
- [Sequel Ace](https://sequel-ace.com/) - macOS用MySQLクライアント
- [Sequel Ace GitHub](https://github.com/Sequel-Ace/Sequel-Ace)

## よくある質問

### Q: Dockerが必要な理由は？

A: Navicat復号化ツールのPython依存関係を環境に影響を与えずに実行するため。ホストマシンにPythonや関連ライブラリをインストール不要。

### Q: plistとテキスト形式、どちらを使うべき？

A: **両方を生成（推奨）** - plist形式で接続情報を一括インポートし、テキスト形式を参照しながらパスワードをキーチェーンに保存するのが最も効率的です。

### Q: パスワードが平文で保存されるのは安全？

A: 変換後の`output/passwords.txt`と`output/favorites.plist`には平文パスワードが含まれます。これらは一時的なファイルです。Sequel Aceのキーチェーンへの保存が完了したら必ず削除してください。`.gitignore`により自動的にGit除外されます。

### Q: plistインポート後、パスワードが保存されないのはなぜ？

A: Sequel Aceのセキュリティサンドボックス機構による仕様です。パスワードをキーチェーンに保存するには、各接続で初回接続時に個別の認可が必要です。これはセキュリティを強化するための設計です。詳細は[公式ドキュメント](https://sequel-ace.com/get-started/migrating-from-sequel-pro.html)を参照してください。

### Q: SSH接続も移行できる？

A: はい。SSH接続情報（ホスト、ポート、ユーザー名、パスワード）も変換されます。ただしSSH秘密鍵ファイルは手動で設定する必要があります。

## ライセンス

- このツール: MITライセンス
- 使用している復号化ツール（how-does-navicat-encrypt-password）: GPL-3.0ライセンス
