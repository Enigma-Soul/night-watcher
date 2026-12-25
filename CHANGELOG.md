# 0.2.2

### Fix(adapter)

- 修复 NightScout 直接填写 API Secret 时认证失败的问题，同时兼容已填写的 SHA-1 摘要。请使用无需重定向的站点地址。

# 0.2.1

### Feat(adapter)

- sisensing 删除 `discovery -> steady` 自适应时差调度算法（窗口期难匹配），改为用户可配的固定间隔轮询：新增 `refresh_interval` 配置项（默认 5s），设置对话框可编辑；`BaseAdapter` 清理 `_phase`/`_clock_offset_sec` 遗留字段，保留 `note_fetch_result`/`next_poll_delay_sec` 扩展点

### Feat(ui)

- "最后更新"时间基准取 `min(发起请求时刻, CGM 时间戳)`，避免服务器时间戳超前导致显示"未来"；移除旧的时钟偏差补偿
- 数据过时黄色警示：距 CGM 时间戳超过"产出周期 + 5s"时悬浮窗与面板数值变黄，新增 `stale_color` 写入 `MainTheme`/`PanelTheme`（`#F2C94C`）；`PanelTheme` 补 `offline_color` 替换硬编码 `#FFAA00`
- 右键新增"关于"界面：应用名 / 版本号（运行时读 `pyproject.toml`）/ 作者 / "检查更新"跳转 Github releases

### Fix(ui)

- adapter 设置字段标签统一用键名（`refresh_interval:` 与 `ss_token:`/`timeout:` 一致），移除多余的 i18n 注入

### Chore

- 打包命令（`CLAUDE.md` + `reusable.yml`）加 `--add-data "pyproject.toml;."`，供关于界面运行时读取版本号

# 0.2.0

### Feat(i18n)

- 新增中英文国际化：`gui.language` 配置项（`auto` 按系统区域检测 / `zh-cn` / `en`），设置对话框新增语言下拉框，切换即时重渲染；翻译表 `i18n/{lang}.toml` 随 EXE 打包发布
- 缺词容错：当前语言未命中回退英文，仍缺返回键名，避免向用户裸露键名

### Fix(ui)

- 图标多尺寸修复：旧 `icon.ico` 仅单张 256×256 致桌面/任务栏显示偏小，重新生成 16/24/32/48/64/128/256 七档多尺寸 ICO（32bpp）
- 图标资源归入 `resources/` 目录（`icon.ico` + `icon.png`），同步更新 main.py/CI/README 引用
- 主题标准线配色统一：`high_line_color` 改黄 `#F2C94C`、`low_line_color` 改红 `#EB5757`，与高/低区间及 TIR 配色一致

# 0.1.8

### Fix(adapter)

- 修复 sisensing 自适应调度偶发"卡死不刷新、下次拉取等待超 300s"：旧版用 `probing` 窗口校准 `offset`（服务器-客户端时差），但 probing 常抓到已存在数秒的数据点，offset 被 inflate，steady 公式 `latest/1000 + 300 + offset + 5` 随之算出 460~480s 延迟，fetch 落到下个周期之后，UI"X 分钟前"持续上涨
- 重写调度状态机（`discovery → steady`），丢弃 offset 时差校准，改用客户端观测时间预测：discovery 每 20s 轮询锁定首个新点的客户端时刻 → steady 按 `上次新点时刻 + 300 + 3s` 预测下次拉取，并以服务器跨步（`round(Δt/300)` 步）推进锚点，容忍漏帧且无逐轮漂移；连续 10 次未见新点回 discovery 重新锁定
- 缓存元数据字段 `offset` → `last_new_client_time`；旧缓存自动判定为"未锁定"回 discovery 重新校准，无需手动删除

### Feat(ui)

- "最后更新"时间显示引入时钟偏差补偿：sisensing 数据点为服务器时间戳，与客户端时钟有 ~124s 偏差，原显示偏小。新增 `_clock_offset_sec`（仅显示用，steady 阶段 +3s 拉新鲜点时观测 `client−server`，稳定可靠，不影响调度），补偿后显示距数据产出的真实时长
- 细化"最后更新"分段：`<10s` 显示"刚刚"、`10~60s` 显示"1分钟内"、`≥60s` 沿用"X 分钟前/X 小时前"

# 0.1.7

### Refactor(adapter)

- 时差自适应调度状态机（`discovery → wait → probing → steady`）从 `BaseAdapter` 下沉至 `SisensingAdapter`：硅基服务器时间戳与客户端时钟存在偏差需校准，NightScout 等本地/同区源不应继承该逻辑
- `BaseAdapter` 退化为固定间隔轮询：`note_fetch_result` 空操作、`next_poll_delay_sec` 返回 `poll_interval_seconds`，缓存结构精简为 `{entries}`

### Fix(adapter)

- 修复 sisensing `probing` 窗口无法覆盖大检测滞后导致时差永远无法校准：原 `wait=290/probing=10` 仅覆盖 δ≤10，当 discovery 在新点可见后 11–20s 才检到（δ>10）时，下一个新点落入 wait 尾部被静默吸收，probing 必然超时回 wait 形成死循环
- 改为 `probing = 20 + timeout`（覆盖 20s 轮询网格滞后 + 单次 fetch 网络耗时），`wait = 300 − probing`；慢网络调大 `timeout` 自动加宽窗口

# 0.1.6

### Feat(icon)

- 应用图标：README 顶部展示、`QApplication` 窗口图标、Windows 任务栏 AUMID、EXE 嵌入 ico
- 新增 `icon.png`（512×512）与构建期生成的 `icon.ico`；CI 打包带上 `--icon` 与 `icon.png` 资源

### Fix(icon)

- 开发态（`uv run python main.py`）任务栏图标不生效：AUMID 显式声明 ctypes 签名、优先加载 `icon.ico`、顶层窗口显式 `setWindowIcon`

### Fix(app)

- 退出时后台拉取线程 emit 到已销毁信号触发 `RuntimeError: Signal source has been deleted`：`aboutToQuit` 停调度清线程池，`_emit` 守护已销毁信号

### Chore

- CLAUDE.md 版本号同步至 0.1.6（此前漏更）

# 0.1.5

### Fix(logger)

- PyInstaller `--noconsole` 打包后启动崩溃：`sys.stderr` 为 `None` 时跳过控制台 sink，仅保留文件日志

# 0.1.4

### Chore(ci)

- 重命名 build.yml → check.yml，workflow 名统一为 Check / Release

# 0.1.3

### Fix(ci)

- build.yml: 打包后新增 zip + upload-artifact 上传产物
- release.yml: 创建 Release 前新增 upload-artifact 上传产物

### Chore

- develop 分支重置，与 main 同步

# 0.1.2

### Chore(ci)

- CI 拆分为 build / release 两个 job
- build: 仅 PR 到 main 时运行，安装依赖 + 编译 exe + 存入缓存
- release: 仅 push 到 main 时运行，恢复缓存 exe + 解析 CHANGELOG + 发版，不安装任何依赖

### Refactor

- 缓存逻辑从 `libs/cache.py` 迁移至 `BaseAdapter`（per-adapter `data/<id>.json`）
- 自适应调度状态机内置 `BaseAdapter`
- 日志从 stdlib logging 切换到 loguru（彩色终端 + 1MB 文件轮转）
- 全量 Ruff format + lint 修复
- CLAUDE.md 重写为面向 Claude Code 的开发指南

# 0.1.0

### Feat(adapter)

- 硅基动感 (SiBionics/Sisensing) 关注者 API 适配器,含 Bearer token 认证与多区域 URL
- NightScout 兼容 API 适配器 (`entries.json`)
- 离线冒烟: Sisensing `mock_file` 本地 json,无需真实 token 即可端到端测试

### Feat(ui)

- 120×60 无边框置顶半透明圆角悬浮窗,左键拖拽 / 短按切换面板 / 右键菜单
- 260×280 信息面板:血糖值+趋势箭头+最后更新时间+1h/6h/12h/1d 时间按钮
- 折线/散点图 (QPainter 手绘):高/低参考虚线 + 按区间分段着色(低血糖红 / 正常绿 / 高血糖黄)
- TIR 三段进度条 (High / Range / Low)
- 设置对话框: GUI 偏好 (低/高警报线,单位,时间范围) + 数据源选择 + per-adapter 凭据编辑
- 右键菜单"刷新"强制拉取

### Feat(theme)

- `themes/` 目录 + `.toml` 主题文件,完整契约 (`MainTheme / PanelTheme / ChartTheme / TirTheme`)
- `libs/theme.py`: TOML 加载 + 递归默认值补全 + 类型化 `Theme` dataclass
- 设置对话框主题选择器,动态扫描 `themes/` 目录
- 所有颜色/不透明度/线宽/散点均经主题系统,支持运行时换肤

### Feat(schedule)

- 智能拉取调度: `BaseAdapter.poll_interval_seconds` 契约 + 数据点间隔众数 + 5 秒缓冲
- 单次定时器动态计算下次拉取时间,失败 60 秒重试,stale 数据下限 30 秒防 tight loop

### Fix(adapter)

- Sisensing `timeout` 类型转换:设置对话框写字符串 `"10"`,适配器漏 `int()`→ urllib3 拒绝→fetch 永远失败
- Sisensing 直连绕过系统代理 (`trust_env=False`):CN 域名 `api.sisensing.com` 走 Clash 境外节点偶发停滞
- NightScout / Sisensing 适配器统一添加 `poll_interval_seconds = 300` 到适配器契约

### Fix(ui)

- 设置对话框数值字段 (`timeout` / `retries` / `count`) 写字符串 → 加 `_INT_FIELDS` 转 `int`,空值跳过,非法值阻断
- 信息面板 `paintEvent` 手绘圆角半透明背景(替换 `WA_TranslucentBackground` + stylesheet 不渲染的 Qt bug)
- 面板拖拽随主窗移动 (`on_moved` 回调)
- 数据面板跟随主窗移动: `FloatWidget.mouseMoveEvent` 每次 `self.move()` 后触发 `on_moved`

### Feat(project)

- `uv` 包管理 + Python 3.12+
- GitHub Actions CI: 导入检查 + PyInstaller 打包 + 自动读取 CHANGELOG.md 发版
- 分支保护: `main` 只接收 PR,开发在 `develop`
