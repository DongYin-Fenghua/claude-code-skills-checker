# Claude Code Skills 检测工具

[English](README.md)

用于检测 [Claude Code](https://docs.anthropic.com/en/docs/claude-code) 已安装的 Skills、MCP 工具服务器、模型配置和权限设置的检测工具。提供终端版和图形化界面版。

## 功能特性

- **Skills 检测**：扫描所有已安装的 Skills，显示中文描述、调用方式、启用状态
- **MCP 服务器检测**：通过进程扫描 + 服务健康检查并行检测（~2 秒）
- **模型配置**：显示当前模型、API 地址、推理强度
- **权限配置**：展示所有已授权的 Skill/Bash 权限
- **统计摘要**：汇总所有检测结果
- **图形界面**：基于 Tkinter 的 GUI，支持刷新按钮、搜索、筛选

## 环境要求

- **Python 3.10+**（GUI 版本需要 tkinter）
- **Claude Code** 已安装并配置
- **Windows 10/11**（主要支持）或 **Linux/macOS**（基础支持）
- **PowerShell 5.1+**（仅 Windows，用于进程检测）

## 安装步骤

### 1. 克隆仓库

```bash
git clone https://github.com/your-username/claude-code-skills-checker.git
cd claude-code-skills-checker
```

### 2. 无需额外依赖

本工具仅使用 Python 标准库模块：
- `tkinter`（GUI 版本，通常随 Python 一起安装）
- `json`、`subprocess`、`pathlib`、`socket`、`urllib`、`concurrent.futures`

如果 `tkinter` 不可用，请安装：

```bash
# Ubuntu/Debian
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS (Homebrew Python)
brew install python-tk

# Windows：tkinter 已包含在标准 Python 安装程序中
```

## 使用方法

### 终端版

```bash
python check_skills.py
```

输出内容：
- Skills 列表及状态（已启用/部分启用/未启用）
- MCP 服务器及状态（运行中/僵尸进程/未启动）
- 模型配置
- 权限配置
- 统计摘要

### 图形界面版

```bash
python check_skills_gui.py
```

功能：
- **5 个标签页**：Skills、MCP 服务器、模型配置、权限配置、统计摘要
- **刷新按钮**：点击后重新扫描所有数据，实时更新
- **搜索功能**：按关键词过滤 Skills
- **状态筛选**：显示全部/已启用/部分启用/未启用
- **颜色标识**：绿色（运行中）、黄色（警告）、红色（未启动）

## MCP 服务器检测

采用**三层并行检测**机制：

| 检测层 | 方法 | 作用 |
|--------|------|------|
| 进程检测 | PowerShell 查询 python.exe 命令行 | 判断 MCP 进程是否存在 |
| 主程序检测 | `tasklist` 检查 IDA/Ghidra 等 | 验证宿主程序是否运行 |
| 服务健康检查 | HTTP 请求服务端点 | 验证服务是否真正可达 |

### 状态定义

| 状态 | 含义 |
|------|------|
| ✔ 运行中 | MCP 进程存在 + 主程序/服务正常 |
| ⚠ 僵尸进程 | MCP 进程存在但主程序已退出或服务不可达 |
| ⚠ 未运行 | 有配置文件但进程不存在 |
| ✘ 未启动 | 无配置文件且无进程 |

### 已支持的 MCP 服务器

当前可检测：
- **ida-pro-mcp**：IDA Pro 逆向工程集成
- **kali-mcp**：Kali Linux 安全工具集

如需添加自定义 MCP 服务器检测，编辑 `collect_mcp_servers()` 中的 `known_servers` 和检测逻辑。

## 自定义配置

### 添加新的 MCP 服务器

在 `check_skills.py` 和 `check_skills_gui.py` 中找到 `collect_mcp_servers()` 函数，修改：

```python
known_servers = {
    "ida-pro-mcp": "IDA Pro 逆向工程集成",
    "kali-mcp": "Kali Linux 安全工具集",
    "your-mcp": "你的自定义 MCP 服务器",  # 在此添加
}
```

然后在 `check_mcp_processes()` 函数中添加检测逻辑。

### 添加 Skill 描述

在 `SKILL_DESCRIPTIONS` 字典中添加你的 skill 描述：

```python
SKILL_DESCRIPTIONS = {
    "your-skill": (
        "简短名称",
        "详细描述此 skill 的功能..."
    ),
}
```

## 文件结构

```
├── check_skills.py        # 终端版
├── check_skills_gui.py    # 图形界面版（tkinter）
├── README.md              # 英文文档
├── README_CN.md           # 中文文档
├── LICENSE                # MIT 许可证
├── .gitignore             # Git 忽略规则
└── screenshots/           # GUI 截图（可选）
```

## 常见问题

### GUI 在高分辨率屏幕上模糊

工具已包含 Windows DPI 适配设置。如果仍然模糊：
1. 右键 `python.exe` → 属性 → 兼容性
2. 勾选"覆盖高 DPI 缩放行为"
3. 下拉菜单选择"应用程序"

### PowerShell 执行策略错误

```bash
# 以管理员身份运行
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 找不到 tkinter

```bash
# 检查 tkinter 是否可用
python -c "import tkinter; print('tkinter OK')"

# 如果未找到，重新安装 Python 并勾选 "tcl/tk and IDLE" 选项
```

### MCP 检测速度慢

并行检测应在 ~2 秒内完成。如果较慢：
1. 检查网络连接（Kali MCP 使用 HTTP 健康检查）
2. 确保系统已安装 PowerShell
3. 检查杀毒软件是否阻止了子进程调用

## 贡献指南

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 许可证

本项目基于 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 致谢

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) by Anthropic
- [Catppuccin](https://github.com/catppuccin/catppuccin) 配色方案（GUI 使用）
