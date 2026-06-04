#!/usr/bin/env python3
"""
Claude Code Skills 检测工具 - 图形化界面
检测已安装的 Skills、MCP 工具服务器及配置
"""

import os
import json
import sys
import ctypes
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont

# ── Windows DPI 适配（解决模糊问题）──────────────────
if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Per-Monitor DPI Aware v2
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


# ── Skill 功能描述 ────────────────────────────────────
SKILL_DESCRIPTIONS = {
    "ctf-ai-ml": (
        "AI/ML 安全攻防",
        "针对人工智能和机器学习模型的安全攻击技术。包括对抗样本生成、模型逆向、"
        "LLM 提示注入/越狱攻击、模型权重窃取、训练数据投毒等。"
    ),
    "ctf-crypto": (
        "密码学攻击",
        "全面的密码学攻击技术知识库。覆盖 RSA、AES、ECC、格基约化、PRNG 伪随机数预测、"
        "经典密码分析、ZKP、流密码/分组密码弱点、哈希碰撞等 17 个子领域。"
    ),
    "ctf-forensics": (
        "数字取证与隐写分析",
        "数字取证全栈技术。包括磁盘镜像分析、内存取证、网络流量分析、Windows/Linux 取证、"
        "隐写术、信号处理与侧信道分析、事件日志分析等 15 个子领域。"
    ),
    "ctf-malware": (
        "恶意软件分析",
        "恶意软件逆向与分析技术。涵盖 C2 通信协议分析、PE/.NET 可执行文件分析、"
        "脚本混淆还原、恶意载荷提取与行为分析。"
    ),
    "ctf-misc": (
        "杂项与跨领域挑战",
        "不属于标准分类的杂项 CTF 技术。包括 Python/Bash 沙盒逃逸、各种编码解码、"
        "DNS 技巧、RF/SDR 无线电、Unicode、esoteric 语言、Z3 约束求解等 13 个子领域。"
    ),
    "ctf-osint": (
        "开源情报收集",
        "OSINT 开源情报技术。包括社交媒体情报、地理定位、Web/DNS 被动侦察、"
        "公开数据库查询、数据泄露分析等。"
    ),
    "ctf-pwn": (
        "二进制漏洞利用",
        "二进制漏洞利用（Pwn）全套技术。覆盖栈溢出、ROP 链构造、Shellcode、格式化字符串、"
        "堆利用、内核利用、沙盒逃举、高级 ROP、seccomp 绕过等 19 个子领域。"
    ),
    "ctf-reverse": (
        "逆向工程",
        "软件逆向工程技术。包括反调试/反混淆、编译型语言逆向、平台特定逆向、"
        "动态分析、模拟器/仿真器、VM 保护分析、硬件平台逆向等 19 个子领域。"
    ),
    "ctf-web": (
        "Web 应用安全",
        "Web 漏洞利用全栈技术。覆盖认证与访问控制、服务端攻击（SQLi/XSS/SSTI/SSRF/XXE/RCE）、"
        "客户端攻击、JWT 攻击、Web3/智能合约漏洞、已知 CVE 利用等 21 个子领域。"
    ),
    "ctf-writeup": (
        "CTF 解题报告生成",
        "标准化 CTF 解题报告（Writeup）生成器。将解题过程整理为竞赛提交格式，"
        "简洁可复现。用户可通过 /ctf-writeup 直接调用。"
    ),
    "pentest-injection-engine": (
        "渗透测试注入引擎",
        "系统化的注入漏洞测试引擎。覆盖 SQL 注入、XSS、SSTI、XXE、命令注入、"
        "请求走私等注入类漏洞的自动化检测。遵循 PTES/OWASP/NIST 标准。"
    ),
    "reconnaissance-knowledge": (
        "网络侦察知识库",
        "系统化的网络侦察方法论知识库。涵盖端口扫描、服务指纹识别、Web 目录发现、"
        "漏洞识别、SMB 枚举等信息收集技术。"
    ),
    "code-audit": (
        "代码安全审计",
        "专业代码安全审计 skill，覆盖 55+ 漏洞类型。集成乌云 88,636 个真实漏洞案例。"
        "支持 9 种语言，包含 143 项强制检测项。"
    ),
    "solve-challenge": (
        "CTF 挑战求解调度器",
        "CTF 题目自动分类与路由调度器。对题目进行初步分类后自动路由到对应的专项 skill。"
        "支持 CTFd 平台 API 集成。通过 /solve-challenge 直接调用。"
    ),
    "scripts": ("辅助脚本集", "工具类辅助脚本，包含 CTF 工具安装、目录生成、安全审计脚本。"),
    "tests": ("Skill 测试套件", "Skill 质量保障测试，包含可发现性、frontmatter 格式、交叉引用测试。"),
}

MCP_SERVER_DESCRIPTIONS = {
    "ida-pro-mcp": ("IDA Pro 逆向工程集成", "反编译、函数分析、内存读取、结构体解析、交叉引用等 50+ 工具"),
    "kali-mcp": ("Kali Linux 安全工具集", "nmap、hydra、sqlmap、nikto、gobuster、metasploit 等 15+ 工具"),
    "discord": ("Discord 消息集成", "发送/接收 Discord 消息、管理频道"),
    "telegram": ("Telegram 消息集成", "发送/接收 Telegram 消息"),
    "imessage": ("iMessage 消息集成", "macOS iMessage 发送/接收"),
    "fakechat": ("模拟聊天工具", "生成模拟聊天数据用于测试"),
    "github": ("GitHub API 集成", "仓库管理、Issue/PR 操作"),
    "gitlab": ("GitLab API 集成", "仓库管理、CI/CD"),
    "firebase": ("Firebase 集成", "Firestore、Auth、Cloud Functions"),
    "playwright": ("浏览器自动化", "网页截图、自动化测试"),
    "linear": ("Linear 项目管理", "Issue 创建/更新"),
}


# ── 数据采集 ──────────────────────────────────────────

def get_claude_dir() -> Path:
    return Path.home() / ".claude"


def parse_skill_frontmatter(skill_path: Path) -> dict:
    meta = {}
    skill_file = skill_path / "SKILL.md"
    if not skill_file.exists():
        meta["_status"] = "missing_skillmd"
        return meta
    try:
        content = skill_file.read_text(encoding="utf-8")
    except Exception:
        meta["_status"] = "read_error"
        return meta
    if not content.startswith("---"):
        meta["_status"] = "no_frontmatter"
        return meta
    parts = content.split("---", 2)
    if len(parts) < 3:
        meta["_status"] = "malformed_frontmatter"
        return meta
    frontmatter = parts[1]
    current_key = None
    multiline_value = []
    in_multiline = False
    metadata_section = False
    for line in frontmatter.split("\n"):
        stripped = line.strip()
        if stripped.startswith("metadata:"):
            metadata_section = True
            continue
        if in_multiline:
            if stripped and not stripped.startswith("#") and (line.startswith("  ") or line.startswith("\t")):
                multiline_value.append(stripped)
                continue
            else:
                if current_key:
                    meta[current_key] = " ".join(multiline_value).strip()
                in_multiline = False
                multiline_value = []
        if metadata_section and stripped and ":" in stripped and line.startswith("  "):
            key, _, value = stripped.partition(":")
            key, value = key.strip(), value.strip().strip('"').strip("'")
            if key and value:
                meta[f"metadata.{key}"] = value
            continue
        elif metadata_section and stripped and ":" in stripped and not line.startswith("  "):
            metadata_section = False
        if ":" in stripped and not line.startswith(" ") and not line.startswith("\t"):
            key, _, value = stripped.partition(":")
            key, value = key.strip(), value.strip()
            if value in ("|", ">"):
                in_multiline = True
                current_key = key
                multiline_value = []
            elif value:
                meta[key] = value.strip('"').strip("'")
            else:
                current_key = key
    if in_multiline and current_key and multiline_value:
        meta[current_key] = " ".join(multiline_value).strip()
    body_parts = parts[2].strip().split("\n")
    for bl in body_parts:
        if bl.startswith("# "):
            meta["_title"] = bl[2:].strip()
            break
    meta["_status"] = "ok"
    return meta


def check_skill_enabled(meta, skill_path, allowed_skills):
    name = meta.get("name", skill_path.name)
    status = meta.get("_status", "unknown")
    if status == "missing_skillmd":
        return {"enabled": False, "level": "error", "reason": "缺少 SKILL.md 文件"}
    if status in ("no_frontmatter", "malformed_frontmatter", "read_error"):
        return {"enabled": False, "level": "error", "reason": f"SKILL.md 格式错误 ({status})"}
    if "name" not in meta:
        return {"enabled": False, "level": "error", "reason": "缺少 name 字段"}
    if "description" not in meta:
        return {"enabled": False, "level": "warning", "reason": "缺少 description 字段"}
    user_invocable = meta.get("metadata.user-invocable", "false") == "true"
    has_perm = any(name == a or a.startswith(name + ":") or a == name + "*" for a in allowed_skills)
    if user_invocable and not has_perm:
        return {"enabled": True, "level": "partial", "reason": f"未在 settings.local.json 中预授权"}
    return {"enabled": True, "level": "ok", "reason": "已正确安装并配置"}


def collect_skills(claude_dir: Path) -> list[dict]:
    skills_dir = claude_dir / "skills"
    if not skills_dir.exists():
        return []
    local_settings_file = claude_dir / "settings.local.json"
    allowed_skills = []
    if local_settings_file.exists():
        try:
            ls = json.loads(local_settings_file.read_text(encoding="utf-8"))
            allowed_skills = [p.replace("Skill(", "").rstrip(")") for p in ls.get("permissions", {}).get("allow", []) if p.startswith("Skill(")]
        except Exception:
            pass
    skills = []
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        meta = parse_skill_frontmatter(entry)
        en = check_skill_enabled(meta, entry, allowed_skills)
        md_count = len(list(entry.glob("*.md")))
        py_count = len(list(entry.glob("*.py")))
        sh_count = len(list(entry.glob("*.sh")))
        subdirs = [d.name for d in entry.iterdir() if d.is_dir()]
        cn_name, cn_desc = SKILL_DESCRIPTIONS.get(entry.name, ("", ""))
        skills.append({
            "name": entry.name,
            "cn_name": cn_name or entry.name,
            "description": cn_desc or meta.get("description", "")[:100],
            "user_invocable": meta.get("metadata.user-invocable", "false") == "true",
            "enabled": en,
            "md_count": md_count,
            "py_count": py_count,
            "sh_count": sh_count,
            "subdirs": len(subdirs),
        })
    return skills


def collect_mcp_servers(claude_dir: Path) -> list[dict]:
    """检测 MCP 服务器：并行检测进程+服务可用性（~2s，最准确）"""
    import subprocess, concurrent.futures

    known_servers = {
        "ida-pro-mcp": "IDA Pro 逆向工程集成",
        "kali-mcp": "Kali Linux 安全工具集",
    }

    # Kali MCP 服务器地址（从配置文件读取，或使用默认值）
    kali_health_url = "http://localhost:5000/health"  # 默认值，会被配置文件覆盖

    results = []
    server_info = {}
    for name in known_servers:
        server_info[name] = {"source": "未检测到", "status": "stopped", "mcp_pid": None}

    # 1. 配置文件检测（快速）
    config_sources = []
    for mcp_json in [claude_dir / "mcp.json"]:
        if mcp_json.exists():
            try:
                data = json.loads(mcp_json.read_text(encoding="utf-8"))
                for sn, sc in data.get("mcpServers", {}).items():
                    if sn in known_servers:
                        config_sources.append((sn, "global/mcp.json"))
                    # 从配置中读取 Kali 服务器 URL
                    if sn == "kali-mcp" and "args" in sc:
                        for arg in sc["args"]:
                            if arg.startswith("--server"):
                                kali_health_url = arg.replace("--server", "").strip() + "/health"
            except Exception:
                pass

    ext_dir = claude_dir / "plugins" / "marketplaces"
    if ext_dir.exists():
        for marketplace in ext_dir.iterdir():
            if not marketplace.is_dir():
                continue
            ext_plugins = marketplace / "external_plugins"
            if ext_plugins.exists():
                for plugin in ext_plugins.iterdir():
                    mcp_json = plugin / ".mcp.json"
                    if mcp_json.exists():
                        try:
                            data = json.loads(mcp_json.read_text(encoding="utf-8"))
                            for sn in data.get("mcpServers", {}):
                                if sn in known_servers:
                                    config_sources.append((sn, f"marketplace/{plugin.name}"))
                        except Exception:
                            pass

    for sn, src in config_sources:
        if server_info[sn]["status"] == "stopped":
            server_info[sn]["status"] = "configured"
            server_info[sn]["source"] = src

    # 2. 并行检测：进程 + 服务可用性
    def check_mcp_processes():
        """检查 MCP 进程"""
        found = {}
        try:
            if sys.platform == "win32":
                ps_script = r"""
                Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object {
                    Write-Output ($_.ProcessId.ToString() + '|' + $_.CommandLine)
                }
                """
                with __import__('tempfile').NamedTemporaryFile(mode='w', suffix='.ps1', delete=False, encoding='utf-8') as f:
                    f.write(ps_script)
                    ps_file = f.name
                try:
                    r = subprocess.run(
                        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_file],
                        capture_output=True, text=True, timeout=5
                    )
                finally:
                    __import__('os').unlink(ps_file)

                if r.returncode == 0:
                    for line in r.stdout.strip().splitlines():
                        if '|' not in line:
                            continue
                        pid, cmd = line.split('|', 1)
                        cmd = cmd.lower()
                        if 'ida_pro_mcp' in cmd:
                            found['ida-pro-mcp'] = pid.strip()
                        elif 'kali' in cmd and 'client' in cmd:
                            found['kali-mcp'] = pid.strip()
        except Exception:
            pass
        return found

    def check_ida_running():
        """检查 IDA 主程序"""
        try:
            r = subprocess.run(["tasklist"], capture_output=True, text=True, timeout=3)
            ll = r.stdout.lower()
            return 'ida.exe' in ll or 'ida64.exe' in ll
        except:
            return False

    def check_kali_service():
        """HTTP 检查 Kali 服务"""
        try:
            import urllib.request, json as _json
            resp = urllib.request.urlopen(kali_health_url, timeout=2)
            return _json.loads(resp.read()).get("status") == "healthy"
        except:
            return False

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            f_procs = executor.submit(check_mcp_processes)
            f_ida = executor.submit(check_ida_running)
            f_kali = executor.submit(check_kali_service)

            mcp_procs = f_procs.result()
            ida_running = f_ida.result()
            kali_ok = f_kali.result()

        # 判断状态
        for server_name in known_servers:
            if server_name in mcp_procs:
                pid = mcp_procs[server_name]
                server_info[server_name]["mcp_pid"] = pid

                if server_name == "ida-pro-mcp":
                    if ida_running:
                        server_info[server_name]["status"] = "running"
                        server_info[server_name]["source"] = f"进程 PID:{pid}"
                    else:
                        server_info[server_name]["status"] = "orphan"
                        server_info[server_name]["source"] = f"MCP PID:{pid} (IDA 未运行)"
                elif server_name == "kali-mcp":
                    if kali_ok:
                        server_info[server_name]["status"] = "running"
                        server_info[server_name]["source"] = f"进程 PID:{pid}"
                    else:
                        server_info[server_name]["status"] = "orphan"
                        server_info[server_name]["source"] = f"MCP PID:{pid} (服务不可达)"
    except Exception:
        pass

    # 3. 构建结果
    for name in known_servers:
        info = server_info[name]
        results.append({"name": name, "source": info["source"], "status": info["status"]})

    return results



def collect_settings(claude_dir: Path) -> dict:
    sf = claude_dir / "settings.json"
    if not sf.exists():
        return {}
    try:
        return json.loads(sf.read_text(encoding="utf-8"))
    except Exception:
        return {}


def collect_local_settings(claude_dir: Path) -> dict:
    sf = claude_dir / "settings.local.json"
    if not sf.exists():
        return {}
    try:
        return json.loads(sf.read_text(encoding="utf-8"))
    except Exception:
        return {}


# ── GUI ───────────────────────────────────────────────

COLORS = {
    "bg": "#1e1e2e",
    "bg_card": "#282840",
    "bg_header": "#313152",
    "fg": "#cdd6f4",
    "fg_dim": "#6c7086",
    "green": "#a6e3a1",
    "yellow": "#f9e2af",
    "red": "#f38ba8",
    "blue": "#89b4fa",
    "cyan": "#94e2d5",
    "mauve": "#cba6f7",
    "accent": "#89b4fa",
    "border": "#45475a",
}


class SkillsCheckerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Claude Code Skills 检测工具")
        self.root.geometry("1200x800")
        self.root.configure(bg=COLORS["bg"])
        self.root.resizable(True, True)

        # 数据
        self.claude_dir = get_claude_dir()
        self.skills = []
        self.mcp_servers = []
        self.settings = {}
        self.local_settings = {}

        self._build_ui()
        self._load_and_populate()

    def _load_data(self):
        """重新加载所有数据"""
        self.skills = collect_skills(self.claude_dir)
        self.mcp_servers = collect_mcp_servers(self.claude_dir)
        self.settings = collect_settings(self.claude_dir)
        self.local_settings = collect_local_settings(self.claude_dir)

    def _refresh(self):
        """刷新按钮回调：重新加载数据并刷新所有标签页"""
        self._load_data()

        # 清空并重建所有标签页内容
        for widget in self.skills_frame.winfo_children():
            widget.destroy()
        for widget in self.mcp_frame.winfo_children():
            widget.destroy()
        for widget in self.model_frame.winfo_children():
            widget.destroy()
        for widget in self.perm_frame.winfo_children():
            widget.destroy()
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        self._build_skills_tab()
        self._build_mcp_tab()
        self._build_model_tab()
        self._build_permissions_tab()
        self._build_stats_tab()
        self._populate_data()

        # 更新状态栏
        self._update_status_bar()

        # 更新时间标签
        self.time_label.config(text=f"检测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  {self.claude_dir}")

    def _update_status_bar(self):
        """更新底部状态栏"""
        enabled_count = len([s for s in self.skills if s["enabled"]["level"] == "ok"])
        total = len(self.skills)
        perm_count = len(self.local_settings.get("permissions", {}).get("allow", []))
        self.status_label.config(
            text=f"  Skills: {enabled_count}/{total} 已启用  |  MCP: {len(self.mcp_servers)} 个  |  权限: {perm_count} 条"
        )

    def _load_and_populate(self):
        self._load_data()
        self._populate_data()
        self._update_status_bar()

    def _build_ui(self):
        # 顶部标题栏
        title_frame = tk.Frame(self.root, bg=COLORS["bg_header"], height=64)
        title_frame.pack(fill="x", padx=0, pady=0)
        title_frame.pack_propagate(False)

        tk.Label(
            title_frame, text="🔍 Claude Code Skills 检测工具",
            bg=COLORS["bg_header"], fg=COLORS["fg"],
            font=("Microsoft YaHei UI", 18, "bold")
        ).pack(side="left", padx=20, pady=12)

        # 刷新按钮
        refresh_btn = tk.Button(
            title_frame, text="🔄 刷新", command=self._refresh,
            bg=COLORS["accent"], fg=COLORS["bg"],
            font=("Microsoft YaHei UI", 11, "bold"),
            relief="flat", padx=16, pady=4, cursor="hand2",
            activebackground=COLORS["blue"], activeforeground=COLORS["bg"]
        )
        refresh_btn.pack(side="right", padx=20, pady=14)

        self.time_label = tk.Label(
            title_frame, text=f"检测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  {self.claude_dir}",
            bg=COLORS["bg_header"], fg=COLORS["fg_dim"],
            font=("Consolas", 10)
        )
        self.time_label.pack(side="right", padx=10)

        # Notebook (标签页)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.TNotebook", background=COLORS["bg"], borderwidth=0)
        style.configure("Custom.TNotebook.Tab",
                         background=COLORS["bg_card"], foreground=COLORS["fg"],
                         padding=[20, 10], font=("Microsoft YaHei UI", 11))
        style.map("Custom.TNotebook.Tab",
                   background=[("selected", COLORS["bg_header"])],
                   foreground=[("selected", COLORS["accent"])])
        style.configure("Custom.Treeview",
                         background=COLORS["bg_card"], foreground=COLORS["fg"],
                         fieldbackground=COLORS["bg_card"], borderwidth=0,
                         font=("Microsoft YaHei UI", 10), rowheight=36)
        style.configure("Custom.Treeview.Heading",
                         background=COLORS["bg_header"], foreground=COLORS["accent"],
                         font=("Microsoft YaHei UI", 11, "bold"), borderwidth=0)
        style.map("Custom.Treeview",
                   background=[("selected", COLORS["bg_header"])],
                   foreground=[("selected", COLORS["accent"])])

        self.notebook = ttk.Notebook(self.root, style="Custom.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        # Tab 1: Skills
        self.skills_frame = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(self.skills_frame, text="  📦 Skills  ")
        self._build_skills_tab()

        # Tab 2: MCP
        self.mcp_frame = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(self.mcp_frame, text="  🔧 MCP 服务器  ")
        self._build_mcp_tab()

        # Tab 3: 模型配置
        self.model_frame = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(self.model_frame, text="  ⚙️ 模型配置  ")
        self._build_model_tab()

        # Tab 4: 权限配置
        self.perm_frame = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(self.perm_frame, text="  🔐 权限配置  ")
        self._build_permissions_tab()

        # Tab 5: 统计摘要
        self.stats_frame = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(self.stats_frame, text="  📊 统计摘要  ")
        self._build_stats_tab()

        # 底部状态栏
        status_frame = tk.Frame(self.root, bg=COLORS["bg_header"], height=40)
        status_frame.pack(fill="x", side="bottom")
        status_frame.pack_propagate(False)

        self.status_label = tk.Label(
            status_frame,
            text="  加载中...",
            bg=COLORS["bg_header"], fg=COLORS["fg_dim"],
            font=("Microsoft YaHei UI", 10)
        )
        self.status_label.pack(side="left", padx=10)

    def _build_skills_tab(self):
        # 搜索栏
        search_frame = tk.Frame(self.skills_frame, bg=COLORS["bg"])
        search_frame.pack(fill="x", padx=10, pady=(10, 5))

        tk.Label(search_frame, text="搜索:", bg=COLORS["bg"], fg=COLORS["fg"],
                 font=("Microsoft YaHei UI", 11)).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._filter_skills())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                bg=COLORS["bg_card"], fg=COLORS["fg"],
                                insertbackground=COLORS["fg"],
                                font=("Microsoft YaHei UI", 11), relief="flat", bd=2)
        search_entry.pack(side="left", fill="x", expand=True, padx=(10, 0))

        # 筛选按钮
        btn_frame = tk.Frame(search_frame, bg=COLORS["bg"])
        btn_frame.pack(side="right", padx=(10, 0))

        self.filter_var = tk.StringVar(value="all")
        for text, val in [("全部", "all"), ("已启用", "ok"), ("部分", "partial"), ("未启用", "error")]:
            rb = tk.Radiobutton(btn_frame, text=text, variable=self.filter_var, value=val,
                                bg=COLORS["bg"], fg=COLORS["fg"], selectcolor=COLORS["bg_card"],
                                activebackground=COLORS["bg"], activeforeground=COLORS["accent"],
                                font=("Microsoft YaHei UI", 10), command=self._filter_skills)
            rb.pack(side="left", padx=4)

        # Treeview
        tree_frame = tk.Frame(self.skills_frame, bg=COLORS["bg"])
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("name", "cn_name", "description", "invocable", "status", "files")
        self.skills_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                         style="Custom.Treeview", selectmode="browse")

        self.skills_tree.heading("name", text="Skill 名称")
        self.skills_tree.heading("cn_name", text="中文名称")
        self.skills_tree.heading("description", text="功能描述")
        self.skills_tree.heading("invocable", text="调用方式")
        self.skills_tree.heading("status", text="状态")
        self.skills_tree.heading("files", text="文件")

        self.skills_tree.column("name", width=160, minwidth=120)
        self.skills_tree.column("cn_name", width=140, minwidth=100)
        self.skills_tree.column("description", width=400, minwidth=200)
        self.skills_tree.column("invocable", width=100, minwidth=80)
        self.skills_tree.column("status", width=80, minwidth=60)
        self.skills_tree.column("files", width=80, minwidth=60)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.skills_tree.yview)
        self.skills_tree.configure(yscrollcommand=scrollbar.set)

        self.skills_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 详情面板
        detail_frame = tk.Frame(self.skills_frame, bg=COLORS["bg_card"], relief="flat", bd=1)
        detail_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.detail_label = tk.Label(detail_frame, text="选择一个 Skill 查看详情",
                                      bg=COLORS["bg_card"], fg=COLORS["fg_dim"],
                                      font=("Microsoft YaHei UI", 11), anchor="w", justify="left",
                                      wraplength=1100, padx=16, pady=12)
        self.detail_label.pack(fill="x")

        self.skills_tree.bind("<<TreeviewSelect>>", self._on_skill_select)

    def _build_mcp_tab(self):
        # Treeview
        tree_frame = tk.Frame(self.mcp_frame, bg=COLORS["bg"])
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("name", "cn_name", "description", "source", "status")
        mcp_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                 style="Custom.Treeview", selectmode="browse")

        mcp_tree.heading("name", text="MCP 服务器")
        mcp_tree.heading("cn_name", text="说明")
        mcp_tree.heading("description", text="详细描述")
        mcp_tree.heading("source", text="来源")
        mcp_tree.heading("status", text="状态")

        mcp_tree.column("name", width=140, minwidth=100)
        mcp_tree.column("cn_name", width=180, minwidth=120)
        mcp_tree.column("description", width=350, minwidth=200)
        mcp_tree.column("source", width=160, minwidth=100)
        mcp_tree.column("status", width=100, minwidth=80)

        # 状态行颜色标签
        mcp_tree.tag_configure("running", foreground=COLORS["green"])
        mcp_tree.tag_configure("configured", foreground=COLORS["yellow"])
        mcp_tree.tag_configure("stopped", foreground=COLORS["red"])
        mcp_tree.tag_configure("orphan", foreground=COLORS["yellow"])

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=mcp_tree.yview)
        mcp_tree.configure(yscrollcommand=scrollbar.set)
        mcp_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.mcp_tree = mcp_tree

        # 说明
        note = tk.Label(self.mcp_frame,
                         text="✔ 运行中 = 进程正在运行  |  ⚠ 未运行 = 有配置但进程未启动  |  ✘ 未启动 = 无配置且进程未运行",
                         bg=COLORS["bg"], fg=COLORS["fg_dim"],
                         font=("Microsoft YaHei UI", 9))
        note.pack(pady=(0, 10))

    def _build_model_tab(self):
        env = self.settings.get("env", {})
        model = self.settings.get("model", "N/A")

        items = [
            ("模型模式", model),
            ("主模型", env.get("ANTHROPIC_MODEL", "N/A")),
            ("Opus 模型", env.get("ANTHROPIC_DEFAULT_OPUS_MODEL", "N/A")),
            ("Sonnet 模型", env.get("ANTHROPIC_DEFAULT_SONNET_MODEL", "N/A")),
            ("Haiku 模型", env.get("ANTHROPIC_DEFAULT_HAIKU_MODEL", "N/A")),
            ("API 地址", env.get("ANTHROPIC_BASE_URL", "N/A")),
            ("推理强度", env.get("CLAUDE_CODE_EFFORT_LEVEL", "N/A")),
        ]

        for i, (label, value) in enumerate(items):
            row = tk.Frame(self.model_frame, bg=COLORS["bg_card"])
            row.pack(fill="x", padx=20, pady=4)

            tk.Label(row, text=f"  {label}", bg=COLORS["bg_card"], fg=COLORS["accent"],
                     font=("Microsoft YaHei UI", 12, "bold"), width=14, anchor="w").pack(side="left")

            tk.Label(row, text=value, bg=COLORS["bg_card"], fg=COLORS["fg"],
                     font=("Consolas", 12), anchor="w").pack(side="left", fill="x", expand=True)

    def _build_permissions_tab(self):
        allow_list = self.local_settings.get("permissions", {}).get("allow", [])
        skill_perms = [p for p in allow_list if p.startswith("Skill(")]
        bash_perms = [p for p in allow_list if p.startswith("Bash(")]
        other_perms = [p for p in allow_list if not p.startswith("Skill(") and not p.startswith("Bash(")]

        # 汇总
        summary = tk.Frame(self.perm_frame, bg=COLORS["bg"])
        summary.pack(fill="x", padx=20, pady=10)

        for label, count, color in [
            ("总权限数", len(allow_list), COLORS["fg"]),
            ("Skill 权限", len(skill_perms), COLORS["cyan"]),
            ("Bash 权限", len(bash_perms), COLORS["blue"]),
            ("其他权限", len(other_perms), COLORS["mauve"]),
        ]:
            card = tk.Frame(summary, bg=COLORS["bg_card"], padx=16, pady=12)
            card.pack(side="left", padx=6, fill="both", expand=True)
            tk.Label(card, text=str(count), bg=COLORS["bg_card"], fg=color,
                     font=("Consolas", 26, "bold")).pack()
            tk.Label(card, text=label, bg=COLORS["bg_card"], fg=COLORS["fg_dim"],
                     font=("Microsoft YaHei UI", 10)).pack()

        # 权限列表
        list_frame = tk.Frame(self.perm_frame, bg=COLORS["bg"])
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        columns = ("type", "permission")
        perm_tree = ttk.Treeview(list_frame, columns=columns, show="headings",
                                  style="Custom.Treeview")
        perm_tree.heading("type", text="类型")
        perm_tree.heading("permission", text="权限")
        perm_tree.column("type", width=80, minwidth=60)
        perm_tree.column("permission", width=600, minwidth=200)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=perm_tree.yview)
        perm_tree.configure(yscrollcommand=scrollbar.set)
        perm_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for p in sorted(allow_list):
            if p.startswith("Skill("):
                ptype = "Skill"
            elif p.startswith("Bash("):
                ptype = "Bash"
            elif p.startswith("Read("):
                ptype = "Read"
            else:
                ptype = "其他"
            perm_tree.insert("", "end", values=(ptype, p))

    def _build_stats_tab(self):
        enabled = len([s for s in self.skills if s["enabled"]["level"] == "ok"])
        partial = len([s for s in self.skills if s["enabled"]["level"] == "partial"])
        disabled = len([s for s in self.skills if not s["enabled"]["enabled"]])
        ctf_count = len([s for s in self.skills if s["name"].startswith("ctf-")])
        invocable = len([s for s in self.skills if s["user_invocable"]])
        total_md = sum(s["md_count"] for s in self.skills)

        # 概览卡片
        cards_frame = tk.Frame(self.stats_frame, bg=COLORS["bg"])
        cards_frame.pack(fill="x", padx=20, pady=15)

        card_data = [
            ("Skills 总数", len(self.skills), COLORS["fg"]),
            ("✔ 完全启用", enabled, COLORS["green"]),
            ("⚠ 部分启用", partial, COLORS["yellow"]),
            ("✘ 未启用", disabled, COLORS["red"]),
            ("CTF 类", ctf_count, COLORS["cyan"]),
            ("可用户调用", invocable, COLORS["mauve"]),
            ("MCP 服务器", len(self.mcp_servers), COLORS["blue"]),
            ("知识文件", total_md, COLORS["fg"]),
        ]

        for label, count, color in card_data:
            card = tk.Frame(cards_frame, bg=COLORS["bg_card"], padx=12, pady=10)
            card.pack(side="left", padx=4, fill="both", expand=True)
            tk.Label(card, text=str(count), bg=COLORS["bg_card"], fg=color,
                     font=("Consolas", 22, "bold")).pack()
            tk.Label(card, text=label, bg=COLORS["bg_card"], fg=COLORS["fg_dim"],
                     font=("Microsoft YaHei UI", 9)).pack()

        # Skills 分类详情
        detail_frame = tk.Frame(self.stats_frame, bg=COLORS["bg"])
        detail_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        categories = [
            ("🏁 CTF 竞赛", [s for s in self.skills if s["name"].startswith("ctf-")]),
            ("🛡️ 渗透测试", [s for s in self.skills if s["name"].startswith("pentest-") or s["name"].startswith("recon")]),
            ("🔧 工具类", [s for s in self.skills if not s["name"].startswith("ctf-") and not s["name"].startswith("pentest-") and not s["name"].startswith("recon")]),
        ]

        for cat_name, cat_skills in categories:
            if not cat_skills:
                continue
            cat_frame = tk.LabelFrame(detail_frame, text=f" {cat_name} ({len(cat_skills)}) ",
                                       bg=COLORS["bg_card"], fg=COLORS["accent"],
                                       font=("Microsoft YaHei UI", 11, "bold"),
                                       padx=10, pady=5)
            cat_frame.pack(fill="x", pady=4)

            for s in cat_skills:
                row = tk.Frame(cat_frame, bg=COLORS["bg_card"])
                row.pack(fill="x", pady=1)

                # 状态指示
                if s["enabled"]["level"] == "ok":
                    st_color = COLORS["green"]
                    st_text = "✔"
                elif s["enabled"]["level"] == "partial":
                    st_color = COLORS["yellow"]
                    st_text = "⚠"
                else:
                    st_color = COLORS["red"]
                    st_text = "✘"

                tk.Label(row, text=st_text, bg=COLORS["bg_card"], fg=st_color,
                         font=("Consolas", 12), width=3).pack(side="left")

                tk.Label(row, text=s["name"], bg=COLORS["bg_card"], fg=COLORS["accent"],
                         font=("Consolas", 11, "bold"), width=24, anchor="w").pack(side="left")

                tk.Label(row, text=s["cn_name"], bg=COLORS["bg_card"], fg=COLORS["fg"],
                         font=("Microsoft YaHei UI", 10), width=18, anchor="w").pack(side="left")

                inv = "用户调用" if s["user_invocable"] else "自动路由"
                tk.Label(row, text=inv, bg=COLORS["bg_card"], fg=COLORS["fg_dim"],
                         font=("Microsoft YaHei UI", 10), width=10, anchor="w").pack(side="left")

                tk.Label(row, text=s["enabled"]["reason"], bg=COLORS["bg_card"], fg=COLORS["fg_dim"],
                         font=("Microsoft YaHei UI", 10), anchor="w").pack(side="left", fill="x", expand=True)

    def _populate_data(self):
        # 清空现有数据
        for item in self.skills_tree.get_children():
            self.skills_tree.delete(item)
        for item in self.mcp_tree.get_children():
            self.mcp_tree.delete(item)

        # Skills
        for s in self.skills:
            en = s["enabled"]
            if en["level"] == "ok":
                status_text = "✔ 已启用"
            elif en["level"] == "partial":
                status_text = "⚠ 部分启用"
            else:
                status_text = "✘ 未启用"

            inv = "用户调用" if s["user_invocable"] else "自动路由"
            files = f"{s['md_count']}md"
            if s["py_count"]:
                files += f" {s['py_count']}py"

            self.skills_tree.insert("", "end", iid=s["name"],
                                     values=(s["name"], s["cn_name"], s["description"][:60],
                                             inv, status_text, files))

        # MCP
        for m in self.mcp_servers:
            cn, desc = MCP_SERVER_DESCRIPTIONS.get(m["name"], ("", ""))
            status_map = {
                "running": "✔ 运行中",
                "orphan": "⚠ 僵尸进程",
                "configured": "⚠ 未运行",
                "stopped": "✘ 未启动",
            }
            st = status_map.get(m["status"], "✘ 未启动")
            src = m["source"]
            tag = m["status"] if m["status"] in ("running", "orphan", "configured", "stopped") else "stopped"
            self.mcp_tree.insert("", "end",
                                  values=(m["name"], cn or m["name"], desc, src, st),
                                  tags=(tag,))

    def _on_skill_select(self, event):
        sel = self.skills_tree.selection()
        if not sel:
            return
        skill_name = sel[0]
        skill = next((s for s in self.skills if s["name"] == skill_name), None)
        if not skill:
            return

        en = skill["enabled"]
        inv = "用户可通过 /{} 调用".format(skill["name"]) if skill["user_invocable"] else "Claude 自动路由"
        lines = [
            f"📦 {skill['name']}  ─  {skill['cn_name']}",
            f"",
            f"功能: {skill['description']}",
            f"调用方式: {inv}",
            f"文件: {skill['md_count']} 个 .md, {skill['py_count']} 个 .py, {skill['sh_count']} 个 .sh, {skill['subdirs']} 个子目录",
            f"状态: {en['reason']}",
        ]
        if en["level"] != "ok":
            lines.append(f"⚠ {en['reason']}")

        self.detail_label.config(text="\n".join(lines))

    def _filter_skills(self):
        query = self.search_var.get().lower()
        filt = self.filter_var.get()

        self.skills_tree.delete(*self.skills_tree.get_children())

        for s in self.skills:
            en = s["enabled"]
            # 状态筛选
            if filt == "ok" and en["level"] != "ok":
                continue
            if filt == "partial" and en["level"] != "partial":
                continue
            if filt == "error" and en["enabled"]:
                continue

            # 搜索筛选
            searchable = f"{s['name']} {s['cn_name']} {s['description']}".lower()
            if query and query not in searchable:
                continue

            if en["level"] == "ok":
                status_text = "✔ 已启用"
            elif en["level"] == "partial":
                status_text = "⚠ 部分启用"
            else:
                status_text = "✘ 未启用"

            inv = "用户调用" if s["user_invocable"] else "自动路由"
            files = f"{s['md_count']}md"
            if s["py_count"]:
                files += f" {s['py_count']}py"

            self.skills_tree.insert("", "end", iid=s["name"],
                                     values=(s["name"], s["cn_name"], s["description"][:60],
                                             inv, status_text, files))


def main():
    root = tk.Tk()
    app = SkillsCheckerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
