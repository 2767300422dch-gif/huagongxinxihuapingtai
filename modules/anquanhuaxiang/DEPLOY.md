# 云端部署说明

## 1. 准备评分表文件
- 将评分表放入项目目录：`data/score_workbook.xlsx`
- 或通过环境变量指定绝对路径：`SCORE_WORKBOOK_PATH=/path/to/your.xlsx`

> 备注：程序启动时会自动清空导入状态（符合你当前需求）。

## 2. Render 部署（推荐）
- 仓库中已提供 `render.yaml`
- 推送到 GitHub 后，在 Render 新建 Web Service 连接仓库即可
- 若未自动读取 `render.yaml`，手动填写：
  - Build: `pip install -r requirements.txt`
  - Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`

## 3. Docker 部署（可选）
```bash
docker build -t anquanhuaxiang .
docker run -p 8000:8000 -e SCORE_WORKBOOK_PATH=/app/data/score_workbook.xlsx anquanhuaxiang
```

