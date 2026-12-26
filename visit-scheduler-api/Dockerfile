FROM python:3.13

WORKDIR /usr/src/app

COPY ./requirements.txt .
# cbcbox (mip のソルバー) はデバッグ用のビルドを同梱しているが、
# CBCBOX_BUILD=debug を指定しない限り使われないため削除する (約 400MB)
RUN pip install --no-cache-dir -r requirements.txt \
    && rm -rf "$(python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')"/cbcbox/cbc_dist_debug*

COPY ./src ./src

CMD exec uvicorn src.main:app --host 0.0.0.0 --port 8000
