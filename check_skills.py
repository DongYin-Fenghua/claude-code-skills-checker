#!/usr/bin/env python3
"""
Claude Code Skills 检测工具
检测已安装的 Skills、MCP 工具服务器及插件市场配置
对每一项 skill 解释功能、检测启用状态、显示启用方法
"""

import os
import json
import sys
import io
import re
from pathlib import Path
from datetime import datetime

# Windows 终端 UTF-8 支持
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


# ── 颜色 ──────────────────────────────────────────────
class C:
    HEADER  = "\033[95m"
    BLUE    = "\033[94m"
    CYAN    = "\033[96m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    END     = "\033[0m"


# ── Skill 功能描述（中文详细解释） ────────────────────
SKILL_DESCRIPTIONS = {
    "ctf-ai-ml": (
        "AI/ML 安全攻防",
        "针对人工智能和机器学习模型的安全攻击技术。包括对抗样本生成、模型逆向、"
        "LLM 提示注入/越狱攻击、模型权重窃取、训练数据投毒等。"
        "适用于 CTF 中涉及 AI 模型安全、大语言模型漏洞利用的题目。"
    ),
    "ctf-crypto": (
        "密码学攻击",
        "全面的密码学攻击技术知识库。覆盖 RSA（小公钥、共模、Wiener、Coppersmith）、"
        "AES（CBC/CTR/GCM 位翻转、Padding Oracle）、ECC 椭圆曲线攻击、"
        "格基约化（LWE/CVP/SVP）、PRNG 伪随机数预测、经典密码分析、"
        "ZKP 零知识证明、流密码/分组密码弱点、哈希碰撞等 17 个子领域。"
    ),
    "ctf-forensics": (
        "数字取证与隐写分析",
        "数字取证全栈技术。包括磁盘镜像分析（Autopsy/FTK）、内存取证（Volatility）、"
        "网络流量分析（Wireshark/tshark）、Windows/Linux 取证、隐写术（图片/音频/3D打印）、"
        "信号处理与侧信道分析、事件日志分析（EVTX）、外设数据捕获等 15 个子领域。"
    ),
    "ctf-malware": (
        "恶意软件分析",
        "恶意软件逆向与分析技术。涵盖 C2 通信协议分析、PE/.NET 可执行文件分析、"
        "脚本混淆还原、恶意载荷提取与行为分析。适用于 CTF 中的恶意样本分析题。"
    ),
    "ctf-misc": (
        "杂项与跨领域挑战",
        "不属于标准分类的杂项 CTF 技术。包括 Python/Bash 沙盒逃逸（jail）、"
        "各种编码解码（Base系列/Hex/Binary/自定义编码）、DNS 技巧、"
        "RF/SDR 无线电、Unicode 特殊字符、esoteric 编程语言、"
        "QR 码/音频谜题、约束求解（Z3）、博弈论、游戏 VM 逆向等 13 个子领域。"
    ),
    "ctf-osint": (
        "开源情报收集",
        "OSINT 开源情报技术。包括社交媒体情报（用户名追踪、元数据提取）、"
        "地理定位（图片 EXIF、街景识别）、Web/DNS 被动侦察、"
        "公开数据库查询、数据泄露分析等。适用于 CTF 中的信息收集类题目。"
    ),
    "ctf-pwn": (
        "二进制漏洞利用",
        "二进制漏洞利用（Pwn）全套技术。覆盖栈溢出基础、ROP 链构造、"
        "Shellcode 编写、格式化字符串漏洞、堆利用（tcache/Fastbin/Unsorted Bin/FSOP）、"
        "高级利用技术（House of 系列）、内核利用、沙盒逃举、"
        "高级 ROP（ret2csu/ret2dlresolve/SROP）、seccomp 绕过等 19 个子领域。"
    ),
    "ctf-reverse": (
        "逆向工程",
        "软件逆向工程技术。包括反调试/反混淆对抗、编译型语言（C/C++/Rust/Go）逆向、"
        "平台特定逆向（.NET/Java/Android/iOS/WASM）、运行时模式识别、"
        "动态分析（GDB/LLDB/Frida）、模拟器/仿真器使用、"
        "VM 保护分析、硬件平台逆向（ARM/MIPS/FPGA）等 19 个子领域。"
    ),
    "ctf-web": (
        "Web 应用安全",
        "Web 漏洞利用全栈技术。覆盖认证与访问控制（Session/Cookie/OAuth/SAML）、"
        "服务端攻击（SQLi/XSS/SSTI/SSRF/XXE/RCE/反序列化/请求走私）、"
        "客户端攻击（DOM XSS/原型污染/CSRF/Clickjacking）、"
        "JWT 攻击、Web3/智能合约漏洞、已知 CVE 利用等 21 个子领域。"
    ),
    "ctf-writeup": (
        "CTF 解题报告生成",
        "标准化 CTF 解题报告（Writeup）生成器。将解题过程整理为竞赛提交格式，"
        "包含题目分析、解题思路、关键步骤、Flag 验证，简洁可复现。"
        "这是唯一可直接用户调用的 CTF 类 skill（通过 /ctf-writeup 调用）。"
    ),
    "pentest-injection-engine": (
        "渗透测试注入引擎",
        "系统化的注入漏洞测试引擎。覆盖 SQL 注入、XSS、SSTI、XXE、命令注入、"
        "请求走私等注入类漏洞的自动化检测。遵循 PTES/OWASP WSTG/NIST 标准，"
        "需要显式授权才能执行实际测试，支持 dry-run 模式。"
    ),
    "reconnaissance-knowledge": (
        "网络侦察知识库",
        "系统化的网络侦察方法论知识库。涵盖端口扫描（nmap/masscan）、"
        "服务指纹识别、Web 目录发现（gobuster/dirb）、漏洞识别（nikto）、"
        "SMB 枚举（enum4linux）等信息收集技术。"
        "当用户提到「信息收集」「端口扫描」「服务枚举」「目录扫描」「侦察」时自动触发。"
    ),
    "code-audit": (
        "代码安全审计",
        "专业代码安全审计 skill，覆盖 55+ 漏洞类型。"
        "集成乌云（WooYun）88,636 个真实漏洞案例（2010-2016）。"
        "支持 9 种语言：Java、Python、Go、PHP、JS/Node.js、C/C++、.NET/C#、Ruby、Rust。"
        "包含 143 项强制检测项、SQL 注入/XSS/RCE/反序列化/SSRF/JNDI 注入等专项检测。"
        "支持 Docker 部署验证框架。"
    ),
    "solve-challenge": (
        "CTF 挑战求解调度器",
        "CTF 题目自动分类与路由调度器。对题目进行初步分类（Web/Pwn/Crypto/Reverse/Forensics/OSINT/Malware/Misc），"
        "然后自动路由到对应的专项 skill 执行。支持 CTFd 平台 API 集成。"
        "当用户给出题目文件、远程服务地址或模糊描述时使用此 skill 作为入口。"
        "通过 /solve-challenge 直接调用。"
    ),
    "scripts": (
        "辅助脚本集",
        "工具类辅助脚本。包含 CTF 工具一键安装脚本（install_ctf_tools.sh）、"
        "Skill 目录生成器（generate_catalog.py）、安全审计脚本（skill_security_auditor.py）。"
        "不直接参与解题，为其他 skill 提供基础设施支持。"
    ),
    "tests": (
        "Skill 测试套件",
        "Skill 质量保障测试。包含可发现性测试、frontmatter 格式验证、"
        "交叉引用检查、安全审计器测试。用于验证 skill 安装的完整性和正确性。"
    ),
}


def get_claude_dir() -> Path:
    """获取 .claude 配置目录路径"""
    home = Path.home()
    claude_dir = home / ".claude"
    if not claude_dir.exists():
        print(f"{C.RED}[ERROR]{C.END} 未找到 .claude 目录: {claude_dir}")
        sys.exit(1)
    return claude_dir


def parse_skill_frontmatter(skill_path: Path) -> dict:
    """从 SKILL.md 中解析完整 frontmatter 元数据"""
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

    # 提取 frontmatter 块
    parts = content.split("---", 2)
    if len(parts) < 3:
        meta["_status"] = "malformed_frontmatter"
        return meta

    frontmatter = parts[1]
    body = parts[2]

    # 解析 YAML（简单解析，避免依赖 pyyaml）
    current_key = None
    multiline_value = []
    in_multiline = False
    metadata_section = False

    for line in frontmatter.split("\n"):
        stripped = line.strip()

        # 处理 metadata 子节点
        if stripped.startswith("metadata:"):
            metadata_section = True
            continue

        # 处理多行值
        if in_multiline:
            if stripped and not stripped.startswith("#") and (line.startswith("  ") or line.startswith("\t")):
                multiline_value.append(stripped)
                continue
            else:
                if current_key:
                    meta[current_key] = " ".join(multiline_value).strip()
                in_multiline = False
                multiline_value = []

        # 处理 metadata 子字段
        if metadata_section and stripped and ":" in stripped and line.startswith("  "):
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and value:
                meta[f"metadata.{key}"] = value
            continue
        elif metadata_section and stripped and ":" in stripped and not line.startswith("  "):
            metadata_section = False

        # 顶层 key: value
        if ":" in stripped and not line.startswith(" ") and not line.startswith("\t"):
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip()

            if value == "|" or value == ">":
                in_multiline = True
                current_key = key
                multiline_value = []
            elif value:
                meta[key] = value.strip('"').strip("'")
            else:
                current_key = key

    if in_multiline and current_key and multiline_value:
        meta[current_key] = " ".join(multiline_value).strip()

    # 从正文提取标题
    body_lines = body.strip().split("\n")
    for bl in body_lines:
        if bl.startswith("# "):
            meta["_title"] = bl[2:].strip()
            break

    meta["_status"] = "ok"
    return meta


def check_skill_enabled(meta: dict, skill_path: Path, allowed_skills: list[str]) -> dict:
    """
    检测 skill 的启用状态
    返回: {enabled: bool, level: str, reason: str, how_to_enable: str}
    """
    name = meta.get("name", skill_path.name)
    status = meta.get("_status", "unknown")

    # 1. SKILL.md 不存在
    if status == "missing_skillmd":
        return {
            "enabled": False,
            "level": "error",
            "reason": "缺少 SKILL.md 文件，Claude Code 无法识别此 skill",
            "how_to_enable": f"在 {skill_path} 目录下创建 SKILL.md 文件，包含 frontmatter 和内容",
        }

    # 2. frontmatter 解析失败
    if status in ("no_frontmatter", "malformed_frontmatter", "read_error"):
        return {
            "enabled": False,
            "level": "error",
            "reason": f"SKILL.md 格式错误（{status}），缺少有效的 YAML frontmatter",
            "how_to_enable": "确保 SKILL.md 以 --- 开头和结尾，中间包含 name 和 description 字段",
        }

    # 3. 缺少 name 字段
    if "name" not in meta:
        return {
            "enabled": False,
            "level": "error",
            "reason": "SKILL.md frontmatter 缺少 name 字段",
            "how_to_enable": "在 SKILL.md 的 frontmatter 中添加 name: your-skill-name",
        }

    # 4. 缺少 description 字段
    if "description" not in meta:
        return {
            "enabled": False,
            "level": "warning",
            "reason": "SKILL.md frontmatter 缺少 description 字段，Claude 可能无法正确路由",
            "how_to_enable": "在 SKILL.md 的 frontmatter 中添加 description: 一句话描述此 skill 的功能",
        }

    # 5. 检查用户权限（settings.local.json 中的 Skill() 权限）
    user_invocable = meta.get("metadata.user-invocable", "false") == "true"
    has_permission = any(
        name == a or a.startswith(name + ":") or a == name + "*"
        for a in allowed_skills
    )

    if user_invocable and not has_permission:
        return {
            "enabled": True,
            "level": "partial",
            "reason": f"Skill 已安装，用户可通过 /{name} 调用，但未在 settings.local.json 中预授权",
            "how_to_enable": f'在 ~/.claude/settings.local.json 的 permissions.allow 中添加 "Skill({name})"',
        }

    # 6. 完全启用
    invocable_str = f"用户可通过 /{name} 调用" if user_invocable else "Claude 自动路由调用"
    return {
        "enabled": True,
        "level": "ok",
        "reason": f"已正确安装并配置（{invocable_str}）",
        "how_to_enable": "",
    }


def count_skill_files(skill_path: Path) -> dict:
    """统计 skill 目录下的文件"""
    md_files = list(skill_path.glob("*.md"))
    py_files = list(skill_path.glob("*.py"))
    sh_files = list(skill_path.glob("*.sh"))
    test_files = list(skill_path.glob("test_*.py"))
    subdirs = [d.name for d in skill_path.iterdir() if d.is_dir()]

    return {
        "md_count": len(md_files),
        "md_files": [f.name for f in md_files],
        "py_count": len(py_files),
        "sh_count": len(sh_files),
        "test_count": len(test_files),
        "subdirs": subdirs,
    }


def check_skills(claude_dir: Path) -> list[dict]:
    """检测已安装的 skills"""
    skills_dir = claude_dir / "skills"
    if not skills_dir.exists():
        return []

    # 读取用户权限
    local_settings_file = claude_dir / "settings.local.json"
    allowed_skills = []
    if local_settings_file.exists():
        try:
            ls = json.loads(local_settings_file.read_text(encoding="utf-8"))
            allowed_skills = [
                p.replace("Skill(", "").rstrip(")")
                for p in ls.get("permissions", {}).get("allow", [])
                if p.startswith("Skill(")
            ]
        except Exception:
            pass

    skills = []
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue

        meta = parse_skill_frontmatter(entry)
        file_info = count_skill_files(entry)
        enabled_info = check_skill_enabled(meta, entry, allowed_skills)

        # 获取中文描述
        cn_name, cn_desc = SKILL_DESCRIPTIONS.get(entry.name, ("", ""))

        skills.append({
            "name": entry.name,
            "title": meta.get("_title", cn_name),
            "description_raw": meta.get("description", ""),
            "description_cn": cn_desc,
            "cn_name": cn_name,
            "user_invocable": meta.get("metadata.user-invocable", "false") == "true",
            "argument_hint": meta.get("metadata.argument-hint", ""),
            "allowed_tools": meta.get("allowed-tools", ""),
            "model": meta.get("model", ""),
            "priority": meta.get("priority", ""),
            "license": meta.get("license", ""),
            "compatibility": meta.get("compatibility", ""),
            "enabled": enabled_info,
            "files": file_info,
            "path": str(entry),
            "status": meta.get("_status", "unknown"),
        })

    return skills


def check_mcp_plugins(claude_dir: Path) -> list[dict]:
    """检测 MCP 插件市场配置"""
    marketplaces_file = claude_dir / "plugins" / "known_marketplaces.json"
    if not marketplaces_file.exists():
        return []

    try:
        data = json.loads(marketplaces_file.read_text(encoding="utf-8"))
    except Exception:
        return []

    results = []
    for name, info in data.items():
        source = info.get("source", {})
        results.append({
            "name": name,
            "type": source.get("source", "unknown"),
            "repo": source.get("repo", ""),
            "install_location": info.get("installLocation", ""),
            "last_updated": info.get("lastUpdated", ""),
        })

    return results


# ── 已知 MCP 服务器描述 ──────────────────────────────
MCP_SERVER_DESCRIPTIONS = {
    "ida-pro-mcp": (
        "IDA Pro 逆向工程集成",
        "反编译、函数分析、内存读取、结构体解析、交叉引用、汇编/伪代码查看、"
        "变量重命名、类型设置、全局/局部变量操作、字符串搜索等。"
        "提供 mcp__ida-pro-mcp__ 前缀的 50+ 工具。"
    ),
    "kali-mcp": (
        "Kali Linux 安全工具集",
        "nmap 端口扫描、hydra 暴力破解、sqlmap SQL 注入、nikto Web 扫描、"
        "gobuster/dirb 目录枚举、enum4linux SMB 枚举、john 密码破解、"
        "metasploit 漏洞利用、wpscan WordPress 扫描等。"
        "提供 mcp__kali-mcp__ 前缀的 15+ 工具。"
    ),
    "discord": ("Discord 消息集成", "发送/接收 Discord 消息、管理频道"),
    "telegram": ("Telegram 消息集成", "发送/接收 Telegram 消息"),
    "imessage": ("iMessage 消息集成", "macOS iMessage 发送/接收"),
    "fakechat": ("模拟聊天工具", "生成模拟聊天数据用于测试"),
    "github": ("GitHub API 集成", "仓库管理、Issue/PR 操作、代码搜索"),
    "gitlab": ("GitLab API 集成", "仓库管理、CI/CD、Issue/MR 操作"),
    "firebase": ("Firebase 集成", "Firestore、Auth、Cloud Functions 操作"),
    "playwright": ("浏览器自动化", "网页截图、自动化测试、DOM 操作"),
    "linear": ("Linear 项目管理", "Issue 创建/更新、项目跟踪"),
    "asana": ("Asana 项目管理", "任务管理、项目跟踪"),
    "context7": ("上下文管理", "文档上下文检索与管理"),
    "serena": ("Serena 代码助手", "代码分析与重构辅助"),
    "greptile": ("Greptile 代码搜索", "代码库语义搜索"),
    "terraform": ("Terraform 基础设施", "IaC 资源管理与部署"),
    "laravel-boost": ("Laravel 开发辅助", "Laravel 框架开发工具增强"),
}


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



def check_settings(claude_dir: Path) -> dict:
    """检测 settings.json 配置"""
    settings_file = claude_dir / "settings.json"
    if not settings_file.exists():
        return {}
    try:
        return json.loads(settings_file.read_text(encoding="utf-8"))
    except Exception:
        return {}


def check_local_settings(claude_dir: Path) -> dict:
    """检测 settings.local.json 配置"""
    settings_file = claude_dir / "settings.local.json"
    if not settings_file.exists():
        return {}
    try:
        return json.loads(settings_file.read_text(encoding="utf-8"))
    except Exception:
        return {}


# ── 输出格式化 ────────────────────────────────────────

def print_header(title: str):
    print(f"\n{C.BOLD}{C.CYAN}{'═' * 64}{C.END}")
    print(f"{C.BOLD}{C.CYAN}  {title}{C.END}")
    print(f"{C.BOLD}{C.CYAN}{'═' * 64}{C.END}")


def print_separator():
    print(f"{C.DIM}{'─' * 64}{C.END}")


def format_date(iso_str: str) -> str:
    if not iso_str:
        return "N/A"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return iso_str[:19]


def print_skill_detail(idx: int, skill: dict):
    """打印单个 skill 的详细信息"""
    name = skill["name"]
    enabled = skill["enabled"]
    files = skill["files"]

    # 状态图标
    if not enabled["enabled"]:
        status_icon = f"{C.RED}✘ 未启用{C.END}"
    elif enabled["level"] == "partial":
        status_icon = f"{C.YELLOW}⚠ 部分启用{C.END}"
    else:
        status_icon = f"{C.GREEN}✔ 已启用{C.END}"

    # 调用方式
    if skill["user_invocable"]:
        hint = skill["argument_hint"]
        invocable = f"{C.CYAN}/ {name}{C.END}" + (f" {C.DIM}{hint}{C.END}" if hint else "")
        invocable_label = "用户可调用"
    else:
        invocable = f"{C.DIM}Claude 自动路由{C.END}"
        invocable_label = "自动触发"

    # 标题行
    cn_name = skill["cn_name"] or name
    print(f"\n  {C.BOLD}{C.YELLOW}[{idx:2d}] {name}{C.END}  {status_icon}")
    if cn_name and cn_name != name:
        print(f"       {C.BOLD}{cn_name}{C.END}")

    # 功能描述
    desc = skill["description_cn"] or skill["description_raw"]
    if desc:
        # 自动换行
        wrapped = text_wrap(desc, 56)
        for line in wrapped:
            print(f"       {C.DIM}{line}{C.END}")

    # 详细信息
    print(f"       {C.BOLD}调用方式:{C.END} {invocable}  ({invocable_label})")

    if skill["allowed_tools"]:
        tools_str = skill["allowed_tools"]
        if len(tools_str) > 60:
            tools_str = tools_str[:57] + "..."
        print(f"       {C.BOLD}可用工具:{C.END} {C.DIM}{tools_str}{C.END}")

    if skill["model"]:
        print(f"       {C.BOLD}指定模型:{C.END} {skill['model']}")

    if skill["license"]:
        print(f"       {C.BOLD}许可证:  {C.END} {skill['license']}")

    # 文件统计
    file_parts = []
    if files["md_count"]:
        file_parts.append(f"{files['md_count']} 个知识文件")
    if files["py_count"]:
        file_parts.append(f"{files['py_count']} 个 Python 脚本")
    if files["sh_count"]:
        file_parts.append(f"{files['sh_count']} 个 Shell 脚本")
    if files["test_count"]:
        file_parts.append(f"{files['test_count']} 个测试文件")
    if files["subdirs"]:
        file_parts.append(f"{len(files['subdirs'])} 个子目录")

    if file_parts:
        print(f"       {C.BOLD}文件组成:{C.END} {', '.join(file_parts)}")

    # 启用状态详情
    if not enabled["enabled"] or enabled["level"] == "partial":
        print(f"       {C.RED}问题:{C.END} {enabled['reason']}")
        if enabled["how_to_enable"]:
            print(f"       {C.GREEN}启用方法:{C.END} {enabled['how_to_enable']}")
    elif enabled["reason"]:
        print(f"       {C.GREEN}状态:{C.END} {enabled['reason']}")


def display_width(text: str) -> int:
    """计算字符串的终端显示宽度（中文占 2 列）"""
    w = 0
    for ch in text:
        if ord(ch) > 0x7F:
            w += 2
        else:
            w += 1
    return w


def pad_to_width(text: str, target_width: int) -> str:
    """将文本填充到指定显示宽度"""
    current = display_width(text)
    if current >= target_width:
        return text
    return text + " " * (target_width - current)


def text_wrap(text: str, width: int) -> list[str]:
    """简单的中文文本换行"""
    lines = []
    current = ""
    for char in text:
        current += char
        # 中文字符占 2 宽度
        w = sum(2 if ord(c) > 127 else 1 for c in current)
        if w >= width:
            lines.append(current)
            current = ""
    if current:
        lines.append(current)
    return lines


def print_enable_guide():
    """打印启用 skill 的完整指南"""
    print_header("📖 Skill 启用指南")

    print(f"""
  {C.BOLD}Claude Code Skill 的生命周期:{C.END}

  {C.DIM}1. 安装{C.END} ─ 将 skill 目录放入 ~/.claude/skills/
  {C.DIM}2. 注册{C.END} ─ 目录中必须包含 SKILL.md（带 frontmatter）
  {C.DIM}3. 启用{C.END} ─ 根据 frontmatter 配置决定调用方式
  {C.DIM}4. 授权{C.END} ─ 在 settings.local.json 中配置权限（可选）

  {C.BOLD}─── 启用方式 ───{C.END}

  {C.GREEN}方式一：Claude 自动路由（推荐用于专业知识库）{C.END}
    SKILL.md frontmatter 中设置:
    {C.CYAN}metadata:{C.END}
    {C.CYAN}  user-invocable: "false"{C.END}
    Claude 会根据对话上下文自动判断是否加载此 skill。
    适用于: ctf-crypto, ctf-web, ctf-pwn, code-audit 等

  {C.GREEN}方式二：用户手动调用（推荐用于通用工具）{C.END}
    SKILL.md frontmatter 中设置:
    {C.CYAN}metadata:{C.END}
    {C.CYAN}  user-invocable: "true"{C.END}
    {C.CYAN}  argument-hint: "[可选参数说明]"{C.END}
    用户在对话中通过 /skill-name 直接调用。
    适用于: solve-challenge, ctf-writeup 等

  {C.BOLD}─── 权限配置 ───{C.END}

  在 {C.CYAN}~/.claude/settings.local.json{C.END} 中:
  {C.CYAN}{{
    "permissions": {{
      "allow": [
        "Skill(skill-name)",       // 允许特定 skill
        "Skill(skill-name:*)"      // 允许 skill 及其子命令
      ]
    }}
  }}{C.END}

  {C.BOLD}─── SKILL.md 最小模板 ───{C.END}

  {C.CYAN}---{C.END}
  {C.CYAN}name: my-skill{C.END}
  {C.CYAN}description: 一句话描述此 skill 的用途和触发条件{C.END}
  {C.CYAN}license: MIT{C.END}
  {C.CYAN}allowed-tools: Bash Read Write Edit Glob Grep WebFetch{C.END}
  {C.CYAN}metadata:{C.END}
  {C.CYAN}  user-invocable: "false"{C.END}
  {C.CYAN}---{C.END}
  {C.CYAN}# Skill 标题{C.END}
  {C.CYAN}正文内容...{C.END}
""")


# ── 主函数 ────────────────────────────────────────────

def main():
    claude_dir = get_claude_dir()

    print(f"\n{C.BOLD}{C.HEADER}  🔍 Claude Code Skills 检测工具{C.END}")
    print(f"{C.DIM}  检测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{C.END}")
    print(f"{C.DIM}  配置目录: {claude_dir}{C.END}")

    # ── 1. Skills 详细检测 ────────────────────────────
    skills = check_skills(claude_dir)
    print_header(f"📦 已安装 Skills 详细检测 ({len(skills)} 个)")

    if not skills:
        print(f"  {C.YELLOW}未检测到已安装的 Skills{C.END}")
    else:
        # 分类
        ctf_skills = [s for s in skills if s["name"].startswith("ctf-")]
        pentest_skills = [s for s in skills if s["name"].startswith("pentest-") or s["name"].startswith("recon")]
        utility_skills = [s for s in skills if s not in ctf_skills and s not in pentest_skills]

        def print_group(title: str, group: list[dict], start_idx: int):
            if not group:
                return
            print(f"\n  {C.BOLD}{C.GREEN}{title}{C.END}")
            print_separator()
            for i, s in enumerate(group, start=start_idx):
                print_skill_detail(i, s)

        print_group("🏁 CTF 竞赛 Skills", ctf_skills, 1)
        print_group("🛡️ 渗透测试 Skills", pentest_skills, len(ctf_skills) + 1)
        print_group("🔧 工具类 Skills", utility_skills, len(ctf_skills) + len(pentest_skills) + 1)

    # ── 2. 启用状态汇总 ──────────────────────────────
    print_header("📊 启用状态汇总")

    enabled_skills = [s for s in skills if s["enabled"]["enabled"] and s["enabled"]["level"] == "ok"]
    partial_skills = [s for s in skills if s["enabled"]["level"] == "partial"]
    disabled_skills = [s for s in skills if not s["enabled"]["enabled"]]

    print(f"  {C.GREEN}✔ 完全启用:{C.END} {len(enabled_skills)} 个")
    for s in enabled_skills:
        invocable = f"/{s['name']}" if s["user_invocable"] else "自动路由"
        print(f"      {C.GREEN}✓{C.END} {s['name']}  {C.DIM}({invocable}){C.END}")

    if partial_skills:
        print(f"\n  {C.YELLOW}⚠ 部分启用:{C.END} {len(partial_skills)} 个")
        for s in partial_skills:
            print(f"      {C.YELLOW}⚠{C.END} {s['name']}  {C.DIM}{s['enabled']['reason']}{C.END}")

    if disabled_skills:
        print(f"\n  {C.RED}✘ 未启用:  {C.END} {len(disabled_skills)} 个")
        for s in disabled_skills:
            print(f"      {C.RED}✘{C.END} {s['name']}  {C.DIM}{s['enabled']['reason']}{C.END}")
            if s["enabled"]["how_to_enable"]:
                print(f"        {C.GREEN}→ {s['enabled']['how_to_enable']}{C.END}")

    # ── 3. 插件市场 ──────────────────────────────────
    marketplaces = check_mcp_plugins(claude_dir)
    print_header(f"🛒 插件市场 ({len(marketplaces)} 个)")

    if not marketplaces:
        print(f"  {C.YELLOW}未检测到插件市场配置{C.END}")
    else:
        for m in marketplaces:
            updated = format_date(m["last_updated"])
            print(f"  {C.BOLD}{C.BLUE}{m['name']}{C.END}")
            print(f"    类型: {m['type']}  |  仓库: {m['repo']}")
            print(f"    更新: {updated}")
            print(f"    路径: {C.DIM}{m['install_location']}{C.END}")

    # ── 4. MCP 工具服务器 ────────────────────────────
    mcp_servers = collect_mcp_servers(claude_dir)
    mcp_display = []
    for s in mcp_servers:
        cn_name, cn_desc = MCP_SERVER_DESCRIPTIONS.get(s["name"], ("", ""))
        mcp_display.append({
            "name": s["name"],
            "cn_name": cn_name or s["name"],
            "description": cn_desc,
            "source": s["source"],
            "status": s["status"],
        })

    print_header(f"🔧 MCP 工具服务器 ({len(mcp_display)} 个)")

    if not mcp_display:
        print(f"  {C.YELLOW}未检测到 MCP 服务器{C.END}")
    else:
        # 表格列宽（按显示宽度计算）
        W_NAME = 14
        W_CN = 22
        W_DESC = 54
        W_STATUS = 10

        # 表头
        border = f"  {'─' * W_NAME}┼{'─' * W_CN}┼{'─' * W_DESC}┼{'─' * W_STATUS}"
        header = (
            f"  {C.BOLD}"
            f"{pad_to_width('MCP 服务器', W_NAME)}│ "
            f"{pad_to_width('说明', W_CN - 1)}│ "
            f"{pad_to_width('详细描述', W_DESC - 1)}│ "
            f"{pad_to_width('状态', W_STATUS - 1)}"
            f"{C.END}"
        )
        print(header)
        print(border)

        for d in mcp_display:
            name_padded = pad_to_width(d["name"], W_NAME)
            cn_padded = pad_to_width(d["cn_name"], W_CN - 1)

            desc = d["description"] or ""
            # 按显示宽度截断
            if display_width(desc) > W_DESC - 1:
                truncated = ""
                for ch in desc:
                    truncated += ch
                    if display_width(truncated) >= W_DESC - 4:
                        break
                desc = truncated + "..."
            desc_padded = pad_to_width(desc, W_DESC - 1)

            if d["status"] == "running":
                status_str = f"{C.GREEN}✔ 运行中{C.END}"
            elif d["status"] == "orphan":
                status_str = f"{C.YELLOW}⚠ 僵尸进程{C.END}"
            elif d["status"] == "configured":
                status_str = f"{C.YELLOW}⚠ 未运行{C.END}"
            else:
                status_str = f"{C.RED}✘ 未启动{C.END}"

            print(
                f"  {C.BOLD}{C.CYAN}{name_padded}{C.END}│ "
                f"{cn_padded}│ "
                f"{C.DIM}{desc_padded}{C.END}│ "
                f"{status_str}"
            )

        print(border)
        print(f"  {C.DIM}说明: ✔ 运行中 = MCP+主程序均运行  |  ⚠ 僵尸进程 = MCP运行但主程序已退出  |  ⚠ 未运行 = 有配置但进程未启动  |  ✘ 未启动 = 无配置且进程未运行{C.END}")

    # ── 5. 模型配置 ──────────────────────────────────
    settings = check_settings(claude_dir)
    print_header("⚙️ 模型配置")

    if settings:
        env = settings.get("env", {})
        model = settings.get("model", "N/A")
        print(f"  模型模式:    {C.BOLD}{model}{C.END}")
        print(f"  主模型:      {env.get('ANTHROPIC_MODEL', 'N/A')}")
        print(f"  Opus 模型:   {env.get('ANTHROPIC_DEFAULT_OPUS_MODEL', 'N/A')}")
        print(f"  Sonnet 模型: {env.get('ANTHROPIC_DEFAULT_SONNET_MODEL', 'N/A')}")
        print(f"  Haiku 模型:  {env.get('ANTHROPIC_DEFAULT_HAIKU_MODEL', 'N/A')}")
        print(f"  API 地址:    {C.DIM}{env.get('ANTHROPIC_BASE_URL', 'N/A')}{C.END}")
        print(f"  推理强度:    {env.get('CLAUDE_CODE_EFFORT_LEVEL', 'N/A')}")
    else:
        print(f"  {C.YELLOW}未检测到 settings.json{C.END}")

    # ── 6. 权限配置 ──────────────────────────────────
    local_settings = check_local_settings(claude_dir)
    print_header("🔐 权限配置")

    if local_settings:
        allow_list = local_settings.get("permissions", {}).get("allow", [])
        skill_perms = [p for p in allow_list if p.startswith("Skill(")]
        bash_perms = [p for p in allow_list if p.startswith("Bash(")]
        other_perms = [p for p in allow_list if not p.startswith("Skill(") and not p.startswith("Bash(")]

        print(f"  总权限数:    {C.BOLD}{len(allow_list)}{C.END}")
        print(f"  Skill 权限:  {len(skill_perms)}")
        print(f"  Bash 权限:   {len(bash_perms)}")
        print(f"  其他权限:    {len(other_perms)}")

        if skill_perms:
            print(f"\n  {C.GREEN}已授权 Skills:{C.END}")
            for p in skill_perms:
                name = p.replace("Skill(", "").rstrip(")")
                print(f"    ✓ {name}")
    else:
        print(f"  {C.YELLOW}未检测到权限配置{C.END}")

    # ── 7. 统计摘要 ──────────────────────────────────
    print_header("📊 统计摘要")
    print(f"  Skills 总数:        {C.BOLD}{len(skills)}{C.END}")
    print(f"  CTF 类 Skills:      {len([s for s in skills if s['name'].startswith('ctf-')])}")
    print(f"  可用户调用 Skills:  {len([s for s in skills if s['user_invocable']])}")
    print(f"  已完全启用:         {len(enabled_skills)}")
    print(f"  部分启用:           {len(partial_skills)}")
    print(f"  未启用:             {len(disabled_skills)}")
    print(f"  插件市场:           {len(marketplaces)}")
    print(f"  MCP 工具服务器:     {len(mcp_display)}")

    total_md = sum(s["files"]["md_count"] for s in skills)
    total_py = sum(s["files"]["py_count"] for s in skills)
    total_sh = sum(s["files"]["sh_count"] for s in skills)
    print(f"  知识文件:           {total_md} 个 .md 文件")
    print(f"  脚本文件:           {total_py} 个 .py + {total_sh} 个 .sh")

    # ── 8. 启用指南 ──────────────────────────────────
    print_enable_guide()

    print(f"{C.DIM}{'─' * 64}{C.END}")
    print(f"{C.GREEN}✓ 检测完成{C.END}\n")


if __name__ == "__main__":
    main()
