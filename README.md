# Bing 每日壁纸

每天自动抓取 Bing 主页当天的背景大图，保存到仓库的 `images/` 目录。由 GitHub Actions 定时执行，无需人工干预。

## 仓库结构

```
├── fetch_bing_wallpaper.py              # 抓取脚本（仅用 Python 标准库，无第三方依赖）
├── images/                              # 按日期保存的壁纸，如 bing-20261203.jpg
└── .github/workflows/
    └── fetch-bing-wallpaper.yml         # 每天自动执行的 GitHub Actions 工作流
```

## 工作原理

脚本调用 Bing 官方的 `HPImageArchive` 接口（`https://www.bing.com/HPImageArchive.aspx`，即主页背景图的来源），拿到当天图片信息后按以下顺序尝试下载：

1. `_UHD.jpg` — 4K 原图
2. `_1920x1080.jpg` — 1080p
3. 接口返回的原始 `url`

文件按 Bing 的日期（`enddate`）命名，例如 `images/bing-20261203.jpg`。同一天重复运行会跳过已存在的文件，不会产生重复提交。

## 本地运行

```bash
python3 fetch_bing_wallpaper.py
```

可选环境变量：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `BING_MARKET` | `zh-CN` | 图片来源市场，如 `zh-CN`、`en-US`、`ja-JP` |

## 定时自动化

`.github/workflows/fetch-bing-wallpaper.yml` 会在每天 **09:00 UTC（北京时间 17:00）** 运行，下载当天壁纸并自动提交、推送。也可以在 Actions 页面点击 **Run workflow** 手动触发。

首次使用注意：

- 需要仓库的 Actions 权限允许推送。若失败，到 `Settings → Actions → General → Workflow permissions` 选择 **Read and write permissions**。
- 仓库超过 60 天无任何提交时，GitHub 会暂停定时任务；本仓库每天都有自动提交，一般不受影响。

## 版权说明

壁纸图片版权归 Microsoft / Bing 所有，本仓库仅用于个人学习与收集，请勿用于商业用途。
