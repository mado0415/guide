# SNS共有URL

- 公開トップ: https://mado0415.github.io/guide/
- 記事URLの例: https://mado0415.github.io/guide/results/
- 既存の /guide/#results などのリンクは維持。
- 各記事のディレクトリには静的なSNSメタデータと、ブラウザを既存の index.html へ移す軽量な入口があります。閲覧時には履歴APIで記事URLを維持します。
- 本文および更新履歴のデータはルートの index.html の guide-data が唯一の正本です。記事の内容だけを更新する場合、他のファイルは差し替え不要です。
- ファイルとしてローカルで開く場合は従来どおりハッシュリンクを使います。
- 記事タイトル・紹介文を変更した場合、あるいは記事を増やした場合は、OG画像と入口を更新してください。Pillow と Noto Sans CJK JP を用意した環境で python tools/build-share-pages.py を実行すると、guide-data から再生成できます（トップページのOGメタデータは必要に応じて index.html 内で更新）。
- SNS側のクローラーやキャッシュにより、カードの表示まで時間がかかる場合があります。
