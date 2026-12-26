.PHONY: venv run dev exec con lock test

venv: # 仮想環境の作成
	python3 -m venv venv
run dev: # ローカル開発サーバーの起動 (コンテナ内で実行する)
	uvicorn src.main:app --reload --host=0.0.0.0
exec con: # コンテナに入る
	docker compose exec api bash
test: # テストの実行 (コンテナ内で実行する。Firestore や外部には接続しない)
	python -m unittest discover -s tests -t .
lock: # requirements.in から requirements.txt を生成する (要 uv。公開から 7 日未満のバージョンは避ける)
	uv pip compile requirements.in -o requirements.txt --upgrade --quiet \
		--python-version 3.13 --python-platform x86_64-manylinux_2_28 \
		--exclude-newer "7 days" --custom-compile-command "make lock"
