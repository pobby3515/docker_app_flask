# 使用與專案相同版本的 Python 3.13 基礎映像檔
FROM python:3.13-slim

# 設定容器內的工作目錄
WORKDIR /app

# 複製專案相關設定與原始碼
COPY pyproject.toml README.md ./
COPY app.py ./
COPY templates/ ./templates/

# 安裝相依套件與專案
RUN pip install --no-cache-dir .

# 宣告容器內部運作的 port
EXPOSE 5000

# 啟動 Flask 應用程式
CMD ["python", "app.py"]
