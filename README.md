# Bing 每日壁纸

每天自动抓取 Bing 国际版主页的当日背景大图，以英文标题命名保存到仓库的 `images/` 目录。由 GitHub Actions 定时执行，无需人工干预。

## 仓库结构

```
├── fetch_bing_wallpaper.py              # 抓取脚本（仅用 Python 标准库，无第三方依赖）
├── images/                              # 按标题 + 日期 + 市场保存，如：
│   └── bing-Rooted-in-history-20261204-en-US.jpg   #   国际版（英文标题）
└── .github/workflows/
    └── fetch-bing-wallpaper.yml         # 每天自动执行的 GitHub Actions 工作流
```

## 工作原理

脚本调用 Bing 官方的 `HPImageArchive` 接口（`https://www.bing.com/HPImageArchive.aspx`，即主页背景图的来源），获取国际版（`en-US` 市场）的当日图片（含英文标题）。请求会自动附加 `ensearch=1`，保证国内网络也能拿到国际版，GitHub Actions 海外运行时会返回标准 EN-US 图。

拿到图片信息后按以下顺序尝试下载：

1. `_UHD.jpg` — 4K 原图
2. `_1920x1080.jpg` — 1080p
3. 接口返回的原始 `url`

文件命名为 `bing-{图片标题}-{日期}-{市场}.{后缀}`，例如 `images/bing-Rooted-in-history-20261204-en-US.jpg`。标题取自 Bing 接口返回的 `title`（国际版为英文），空格转为 `-`，文件名非法字符会被移除。同一天重复运行会跳过已存在的文件，不会产生重复提交。

## 本地运行

```bash
python3 fetch_bing_wallpaper.py
```

可选环境变量：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `BING_MARKETS` | `en-US` | 要抓取的市场列表，逗号分隔 |

## 定时自动化

`.github/workflows/fetch-bing-wallpaper.yml` 会在每天 **00:00 UTC（北京时间 08:00）** 运行，抓取当日图片并自动提交、推送。也可以在 Actions 页面点击 **Run workflow** 手动触发。

首次使用注意：

- 需要仓库的 Actions 权限允许推送。若失败，到 `Settings → Actions → General → Workflow permissions` 选择 **Read and write permissions**。
- 仓库超过 60 天无任何提交时，GitHub 会暂停定时任务；本仓库每天都有自动提交，一般不受影响。

## 版权说明

壁纸图片版权归 Microsoft / Bing 所有，本仓库仅用于个人学习与收集，请勿用于商业用途。
