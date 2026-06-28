# Work Log

## Commit Logs
- **2026-06-28 14:04:00**: 初始化 `history/work_log.md` 紀錄專案開發變更。
- **2026-06-28 14:05:00**: 修改 `docker-compose.yml` 將資料庫服務名稱從 `db` 調整為 `mysql`，並為 `web` 服務新增資料庫連線環境變數。
- **2026-06-28 14:06:00**: 修改 `app.py`，實作 MySQL 資料庫與 `users` 資料表的自動初始化，以及 `/user` 的新增、查詢與刪除 (GET, POST, DELETE) API 功能。
- **2026-06-28 14:07:00**: 建立 mock 單元測試 `test_app.py` 並執行測試，成功通過所有 6 項 API 邏輯驗證，確認重試連線與 CRUD 功能運作正確。
- **2026-06-28 14:17:00**: 修正 MySQL 容器重啟問題（移除已棄用的 default-authentication-plugin），並在 `pyproject.toml` 新增 `cryptography` 依賴以支援 MySQL 預設的 `caching_sha2_password` 驗證。
- **2026-06-28 14:35:00**: 將 MySQL 降階為極具相容性的 `mysql:8.0`，並開啟 native password 支援，移除暫存 my.cnf。同時將 `app.py` 資料庫初始化重試次數提升至 30 次，確保在 MySQL 初始化期間不會過早放棄連線。
- **2026-06-28 14:36:00**: 在 `app.py` 中新增自動檢測與下載 `cryptography` 套件的功能，避免使用者因環境缺失而無法連線至採用 `caching_sha2_password` 驗證的 MySQL 容器。
- **2026-06-28 14:40:00**: 建立 `templates/user.html` 提供高質感的單頁應用程式 (SPA) 用戶管理介面，更新 `app.py` 以支援伺服 HTML 頁面，並修改 `Dockerfile` 確保容器打包時有複製 templates 目錄。
- **2026-06-28 14:41:00**: 重構路由設計以符合使用者規範：將 `GET /user` 調整為專屬 HTML 頁面渲染（render_template），並新增 `GET /user/list` 作為資料庫 JSON 資料 API。同步更新 `user.html` 的前端 fetch 路徑。
- **2026-06-28 14:49:00**: 修正 Windows 環境下 Docker 檔案鎖定導致的資料庫降級失敗問題：將 `docker-compose.yml` 的掛載目錄從 `./db_date` 修改為全新的 `./db_data`。
- **2026-06-28 14:57:00**: 建立 `.gitignore` 檔案，排除 `db_data`、`db_date`、`__pycache__` 等不應被 Git 追蹤的本地臨時與資料庫檔案，修復 git add 時 mysql.sock 的報錯問題。
- **2026-06-28 15:47:00**: 實作 GCP Storage 瀏覽功能：於 `app.py` 新增 `/gcp` 與 `/gcp/buckets` 路由並串接 Google Application Default Credentials，建立 `templates/gcp.html` 互動頁面，並在 `pyproject.toml` 新增 `google-cloud-storage` 的依賴與啟動時自我修復安裝邏輯。
- **2026-06-28 15:55:00**: 升級 `pyproject.toml` 中的 `google-cloud-storage` 依賴版本限制至 `>=2.19.0`。
- **2026-06-28 15:56:00**: 調整 `pyproject.toml` 中的 `google-cloud-storage` 依賴版本限制至最新的 `>=3.12.0`。
- **2026-06-28 15:59:00**: 擴充 GCP 認證機制，支援自動讀取根目錄下的 `gcp-key.json` 金鑰檔案，並同步更新 `.gitignore` 與 `gcp.html` 的操作引導。
- **2026-06-28 16:02:00**: 加強 GCP 儲存空間查詢錯誤排查：於 `app.py` 新增控制台 `traceback.print_exc()`，並優化前端與後端的「憑證缺失 / 匿名存取」錯誤判定邏輯，以確保能正確引導使用者設定認證。
