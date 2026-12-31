<p align="center">
  <a href="./README.md">English</a> | <strong>简体中文</strong>
</p>

# hitfyp — 开源社媒异常爆款雷达与双语 `HTML（超文本标记语言）` 选题作战台

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+ 纯标准库](https://img.shields.io/badge/Python-3.9%2B%20纯标准库-1E40AF.svg)](#快速上手)
[![零第三方依赖](https://img.shields.io/badge/第三方依赖-0-059669.svg)](#为什么做-hitfyp)
[![代理技能 + MCP](https://img.shields.io/badge/代理接入-SKILL.md%20%2B%20MCP-D97706.svg)](#接入人工智能代理使用)

> **告别每月 \$49~\$199 的订阅费，拒绝大模型拍脑袋编数据。**  
> `hitfyp` 是一款零外部依赖的白盒社媒爆款雷达：专盯**中小账号 10 倍自身中位数的异常爆款**，自动配对**同号“赢家 vs. 扑街”对照组**、过滤投流与空心标题党，并一键导出支持 **`EN / 中文` 一键切换的离线交互式单文件 `HTML` 作战看板**。

- **在线演示页（`GitHub Pages（GitHub 免费静态网页托管服务）`）**：https://7liuyuliang7-sys.github.io/hitfyp/ *（支持直接拖拽本地表格到浏览器实时计算，100% 本地解析不上传）*
- **支持与订阅更新**：如果 `hitfyp` 帮你省下了每月 \$49 的异常值工具订阅费，欢迎点右上角 **★ Star** 支持开源维护，也可以点 **Watch → Releases only** 让 `GitHub` 官方在新赛道/新版本发布时自动通知你；欢迎提 `PR` 贡献更多赛道种子池！

<p align="center">
  <img src="./docs/preview-zh.png" alt="hitfyp 双语交互式社媒异常爆款作战看板截图" width="100%" />
</p>

---

## 为什么做 `hitfyp`？

| 维度 | 付费海外数据工具（\$49~\$199/月） | 纯提示词技能 | **`hitfyp`（开源免费，\$0）** |
| :--- | :--- | :--- | :--- |
| 成本与门槛 | 绑信用卡 + 月付订阅 | 免费 | **\$0、`MIT` 协议、零登录** |
| 数学可信度 | 黑盒打分 | 大模型心算容易编数 | **白盒中位数 + `MAD` 稳健 Z 分 + 发布涨速** |
| 反幸存者偏差 | 只列爆款 | 只列爆款 | **同号「赢家 vs. 扑街」并排对照组** |
| 假爆款质检 | 较少支持 | 无 | **四级质检标签（黄金干货 / 争议讨论 / 空心警惕）** |
| 覆盖平台 | 偏海外短视频 | 手动复制 | **内置免登录 `X` + 通用表格（抖音/小红书/B站/TikTok/YouTube 全支持）** |
| 可视化交付 | 云端网页 | 纯终端文字 | **单文件双语交互 `HTML` 看板（滑块实时重算 + 拖拽表格 + 一键复制 7 步提示词）** |
| 代理集成 | 私有连接器 | 单提示词文件 | **标准 `SKILL.md` + 零依赖 `MCP` 服务端** |

---

## 核心特性

1. **白盒确定性计算（严禁编数）**
   - 每条作品只与**创作者自身中位数**比较，绝不拿小号和大号比绝对播放量；
   - 同步计算 **异常倍数**、`MAD（中位数绝对偏差）` 稳健异常分与 **发布涨速（每小时增量）**，防止半年前老帖误报；
   - 透明剔除标记为投流/广告的作品、超出小号上限的大号以及有效样本不足（默认 `< 5` 条）的创作者，全部记录在透明审计栏。
2. **「赢家 vs. 扑街」同号对照组**
   - 为每位命中异常爆款的创作者，自动抽取其近期中位数以下表现最差的 3 条作品并排对比——同一个人、同一粉丝盘、同一剪辑水平，一眼看穿真正引爆流量的钩子与角度差异。
3. **爆款质量四象限雷达（识别干货 vs 引战/空心）**
   - 基于收藏率、转发率与评赞比自动打标：**黄金干货（优先复刻）**、**争议讨论（慎抄情绪）**、**空心警惕（高播低赞，谨防投流或标题党）**、**常规异常**。
4. **单文件双语交互式 `HTML` 作战看板（`EN / 中文` 一键切换）**
   - 零外部 `CDN（内容分发网络）` 依赖，双击离线秒开，可直接发给编导、运营或客户审选题；
   - 支持 **浅色 / 暗色主题切换**、**异常倍数滑块（2x–25x）与粉丝上限实时重算**、原生矢量四象限散点图、浏览器本地拖拽导入 `CSV` / `JSON`（原生识别中文列名与 `1.2万`、`3.5w`、`12.4K` 缩写）、以及**一键复制填入精确数据的 7 步拆解提示词**。
5. **按赛道/关键词自动寻号出榜（`discover` & `niche`）+ 综合上榜分排行**
   - 不知道该盯哪些对标小号？直接运行 `hitfyp.py discover "claude-code"`，系统通过**公开 `GitHub` 创作者图谱**零反爬自动发现该赛道活跃 `X` 账号，拉取公开时间线并按透明 **0–100 综合上榜分**（异常倍数 + 质检分 + 涨速 + 多次爆发加成）直接生成 TOP 榜单，看板支持按 5 种维度实时重排与二次筛选！
   - 同时内置热门预设赛道（`hitfyp.py niche ai-agents`），并支持联动本机 [`muse-xkit`](https://github.com/Jonnyhlkw/muse-xkit) 获取全球趋势与中文热榜。

---

## 快速上手

仅需 **Python 3.9+**，无需安装任何第三方包：

```bash
git clone https://github.com/7liuyuliang7-sys/hitfyp.git
cd hitfyp

# 1. 启动本地实时搜索网页工作台（最推荐！）
python3 scripts/hitfyp.py serve --lang zh
# 打开 http://127.0.0.1:8787 → 输入任意赛道关键词或 @账号 → 点击「全网搜索出榜」实时刷新榜单

# 2. 或离线一键生成单文件双语交互式演示看板
python3 scripts/hitfyp.py demo --lang zh --html war-room.html

# 2. 按关键词自动发现赛道创作者并生成 TOP 异常爆款榜单（零登录、零反爬）
python3 scripts/hitfyp.py discover "claude-code" \
  --max-creators 10 --count 15 --max-followers 50000 --multiplier 5 \
  --lang zh --html ai-agents-board.html

# 3. 直接跑内置预设赛道榜
python3 scripts/hitfyp.py niche --list
python3 scripts/hitfyp.py niche ai-agents --lang zh --html ai-agents-board.html

# 4. 免登录分析指定 X 对标小号并生成作战看板
python3 scripts/hitfyp.py x \
  --handles "handle1,handle2,handle3" \
  --count 20 --max-followers 20000 --multiplier 10 \
  --lang zh --html x-outliers.html

# 5. 导入抖音 / 小红书 / B站 / TikTok / YouTube 导出的 CSV 或 JSON 表格
python3 scripts/hitfyp.py table \
  --input templates/sample-input.csv \
  --max-followers 20000 --multiplier 10 \
  --lang zh --html table-outliers.html
```

---

## 接入人工智能代理使用

### 方式一：标准代理技能（`SKILL.md`）

兼容 `Antigravity`、`Claude Code`、`Cursor`、`Codex` 等支持技能目录的代理：

```bash
# Antigravity / 通用代理标准目录
git clone https://github.com/7liuyuliang7-sys/hitfyp.git ~/.agents/skills/hitfyp

# Claude Code
git clone https://github.com/7liuyuliang7-sys/hitfyp.git ~/.claude/skills/hitfyp
```

### 方式二：零依赖 `MCP（模型上下文协议）` 服务端

无需安装额外依赖包，直接提供 `hitfyp_discover`、`hitfyp_niche`、`hitfyp_analyze_x`、`hitfyp_analyze_table`、`hitfyp_demo` 五个工具：

```json
{
  "mcpServers": {
    "hitfyp": {
      "command": "python3",
      "args": ["/path/to/hitfyp/mcp/server.py"]
    }
  }
}
```

---

## 本地每日定时自动跑（推回你自己的 Agent 或工作流）

不需要配置任何云端服务或交出邮箱密码，直接用 `--state`（增量去重）+ `--only-new`（仅推新晋/升温）+ `--brief`（精简推送简报），即可在你常用的 `Agent（人工智能代理）` 或系统定时任务里 1 分钟挂起每日爆款哨兵：

```bash
python3 scripts/hitfyp.py niche ai-agents \
  --state ~/.hitfyp/daily-state.json \
  --only-new \
  --brief \
  --lang zh \
  --html ~/hitfyp-reports/latest.html
```

- 首次运行将所有命中标记为 **`NEW`** 并原子写入本地状态文件；
- 后续每天自动跳过已看过的旧帖，仅输出**今日新晋（`NEW`）**或**倍数继续飙升（`RISING`）**的爆款；无新爆款时输出 `NO_NEW_OUTLIERS` 避免打扰。
- 完整配置模板（含 `Antigravity` `/automation`、各类定时代理复制即用提示词、`macOS`/`Linux` `cron` 与 [daily_radar.sh](./examples/daily_radar.sh)）见 **[docs/AUTOMATION.md](./docs/AUTOMATION.md)**。

---

## 运行离线测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 数据源与边界说明

| 数据 / 平台 | 接口 / 数据来源 | 登录与费用 | 覆盖范围与限制 |
| :--- | :--- | :--- | :--- |
| **`X（原推特）` 账号时间线** | `api.fxtwitter.com`（`FxEmbed` 公开只读接口） | 免登录 / 免费 | 仅公开原创新帖；上游偶有 404/500 抖动，已加缩页重试 |
| **赛道活跃创作者发现** | `api.github.com`（`GitHub` 公开创作者图谱） | 免登录 / 免费（匿名 60次/时） | 按仓库关键词读取公开绑定的 `twitter_username` |
| **抖音 / 微博 / 知乎 / B站 / 头条 / 百度热榜** | `newsnow.busiyi.world`（公开热榜聚合接口） | 免登录 / 免费 | 仅提供实时热榜话题词（`hitfyp.py hot douyin`），不含创作者播放量/中位数 |
| **抖音 / 小红书 / B站 / `TikTok` / `YouTube` 作品数据** | 本地 `CSV/JSON` 拖拽导入 或 **「粘贴表格」**（直接从 `Excel`/飞书/`WPS` 复制） | 100% 本地 / 免费 | 纯浏览器内存解析不上传；自动识别 `Tab` 分隔与中文简写数字（`1.2万`/`3.5w`/`12K`） |
| **默认演示榜单** | 内置离线虚构样例（`mira_builds`、`小王聊效率` 等） | 离线内置 / 免费 | 仅用于界面与规则演示，样例链接为占位地址 |

---

## 安全与合规边界

- **只读免登录**：不索取任何社交账号密码、登录凭证或私有密钥；
- **不绕过反爬验证**：不内置任何验证码或工作量证明破解逻辑；
- **防注入与本地隐私**：内置请求限制同主机 `HTTPS` 重定向与 5MB 上限；外部文案全部包裹 `<untrusted_data>`；看板前端严格转义防跨站脚本注入且仅允许安全链接；浏览器拖入的表格 100% 仅在本地内存解析，绝不上传。

## 致谢与协议

- 可选多通道增强支持联动开源项目 [`muse-xkit`](https://github.com/Jonnyhlkw/muse-xkit)（`MIT` 协议）。
- 开源协议：[MIT License](./LICENSE)。
