# 猫叔的博客（Hexo + Butterfly → 阿里云 ESA Pages）

这是一个在 NAS 上维护的 Hexo 博客工程：本地写 Markdown → 一条命令构建并推送到 GitHub →
阿里云 ESA Pages 自动构建、部署、全球加速。

- 站点地址（计划）：https://blog.msmsj.cn
- 代码仓库：https://github.com/huxinga1/blog
- 框架：Hexo 8 + 主题 Butterfly 5.7

## 目录结构

```
hexo-blog/
├── _config.yml            # 站点配置（站点名、作者、域名 url 等）
├── _config.butterfly.yml  # Butterfly 主题配置（菜单、副标题、头像、社交链接等）
├── esa.jsonc              # 阿里云 ESA Pages 构建配置（install/build/输出目录）
├── source/
│   ├── _posts/            # ★ 你的文章都在这里（Markdown）
│   ├── about/index.md     # 「关于」页面
│   ├── tags/index.md      # 标签页
│   └── 404.md             # 404 页面
├── tools/
│   ├── new-post.sh        # 新建文章
│   ├── preview.sh         # 本地预览
│   └── publish.sh         # 构建 + 提交 + 推送（一键发布）
└── public/                # 构建产物（自动生成，不提交）
```

## 日常使用

### 1. 写一篇新文章

```bash
cd /vol3/@appshare/com.dustinky.qwenpaw/.qwenpaw/workspaces/default/hexo-blog
tools/new-post.sh "周末拍了几张日落" weekend-sunset
```

- 第一个参数是标题，第二个参数（可选）是英文 slug，会成为文章 URL 的一部分
  （`https://blog.msmsj.cn/2026/12/26/weekend-sunset/`）。不填则用标题做文件名。
- 然后编辑 `source/_posts/weekend-sunset.md`，写 Markdown 即可。

Front-matter 示例：

```markdown
---
title: 周末拍了几张日落
date: 2026-12-26 20:00:00
tags:
  - 摄影
categories:
  - 随笔
---

正文……
```

### 2. 本地预览

```bash
tools/preview.sh
# 然后浏览器打开 http://localhost:4000
```

> NAS 没有桌面环境时，可以在自己电脑上用 SSH 端口转发：
> `ssh -L 4000:127.0.0.1:4000 <你的 NAS 账号>@192.168.3.50`，再访问 http://localhost:4000

### 3. 一键发布

```bash
tools/publish.sh "写了两篇新文章"
```

它做的事：`hexo clean && hexo generate` → 检查文件数是否超过 ESA 的 2000 上限 →
`git add/commit` → 推送 `main` 到 `huxinga1/blog`。
推送成功后 **ESA Pages 会自动拉取仓库、构建并上线**，大约 1-3 分钟后生效。

## 首次部署（ESA 控制台操作，需要你做一次）

1. 打开 ESA 控制台 https://esa.console.aliyun.com/ ，左上角选 **边缘计算和 AI → 函数和 Pages**
2. 点「创建」→「导入 GitHub 仓库」页签 →「添加 GitHub 账号」，在 GitHub 授权页面
   选择 **All repositories**（或只勾选 `huxinga1/blog`）→ Install & Authorize
3. 选仓库 `huxinga1/blog` → 下一步
4. 构建信息：仓库里有 `esa.jsonc`，ESA 会自动读取它（安装命令 `npm install`、
   构建命令 `npm run build`、静态资源目录 `./public`）。如果页面让手填，就照这个填，
   根目录 `/`，Node.js 版本选 **20**
5. 点「开始部署」，等构建完成，会得到一个临时访问域名（60 分钟内有效，带 token）
6. 绑定自定义域名：在 Pages 项目里做「域名绑定」，把 `blog.msmsj.cn` 绑上
   （`msmsj.cn` 已在 ESA 接入并激活；如果列表里找不到该子域名，先在 ESA 站点的
   运维/DNS 记录里把 `blog` 子域名指向 Pages 项目）

## 改配置去哪儿改

| 想改什么 | 文件 | 字段 |
|---|---|---|
| 站点名字 | `_config.yml` | `title`（现在：猫叔的博客） |
| 副标题/打字机文字 | `_config.butterfly.yml` | `subtitle.sub` |
| 作者 | `_config.yml` | `author` |
| 域名 | `_config.yml` | `url`（现在：https://blog.msmsj.cn） |
| 菜单 | `_config.butterfly.yml` | `menu` |
| 头像/favicon/背景图 | `_config.butterfly.yml` | `avatar` / `favicon` / `index_img` 等 |
| 社交链接 | `_config.butterfly.yml` | `social` |
| 关于页文字 | `source/about/index.md` | 直接改 |
| 文章永久链接格式 | `_config.yml` | `permalink` |
| 换主题 | 先 `npm i hexo-theme-xxx`，再改 `_config.yml` 的 `theme:` 并新建对应 `_config.xxx.yml` | |

改完跑一次 `tools/publish.sh` 就上线。

## 注意事项

- **ESA Pages 每个项目最多 2000 个静态文件**（单文件 ≤25MB）。图片别往仓库里塞，
  建议用现有的 PicHost 图床（`https://img.msmsj.cn`）。
- 构建在 ESA 的云上跑（`npm install` + `npm run build`），本地的 `node_modules/` 和
  `public/` 不会进仓库（已在 `.gitignore`）。
- 本地首次部署前需要 git 身份（已在本仓库设置）：
  `user.name=huxinga1`，`user.email=huxinga1@users.noreply.github.com`。
- 推送用的 GitHub token 在 `/vol3/@appshare/com.dustinky.qwenpaw/.github_token`（不要外传）。
- 免费版 ESA「计算 AI 订阅套餐」每月 100 Credits，按构建 0.6 Credits/分钟算约 166 分钟构建，
  个人博客够用。
