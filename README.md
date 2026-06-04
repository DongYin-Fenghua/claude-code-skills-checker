# Claude Code Skills Checker

[中文文档](README_CN.md)

A detection tool for [Claude Code](https://docs.anthropic.com/en/docs/claude-code) that scans installed Skills, MCP tool servers, model configuration, and permission settings. Available in both terminal and GUI versions.

## Features

- **Skills Detection**: Scan all installed Skills with Chinese descriptions, invocation methods, and enable status
- **MCP Server Detection**: Detect MCP tool servers via process scanning + service health checks (parallel, ~2s)
- **Model Configuration**: Display current model settings, API endpoint, and reasoning level
- **Permission Configuration**: Show all granted Skill/Bash permissions
- **Statistics Dashboard**: Overview of all detection results
- **GUI Version**: Tkinter-based graphical interface with refresh button, search, and filtering

## Prerequisites

- **Python 3.10+** (with tkinter for GUI version)
- **Claude Code** installed and configured
- **Windows 10/11** (primary support) or **Linux/macOS** (basic support)
- **PowerShell 5.1+** (Windows only, for process detection)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/claude-code-skills-checker.git
cd claude-code-skills-checker
```

### 2. No Additional Dependencies Required

The tool uses only Python standard library modules:
- `tkinter` (GUI version, usually bundled with Python)
- `json`, `subprocess`, `pathlib`, `socket`, `urllib`, `concurrent.futures`

If `tkinter` is not available, install it:

```bash
# Ubuntu/Debian
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS (Homebrew Python)
brew install python-tk

# Windows: tkinter is included in the standard Python installer
```

## Usage

### Terminal Version

```bash
python check_skills.py
```

Output includes:
- Skills list with status (enabled/partial/disabled)
- MCP servers with status (running/orphan/stopped)
- Model configuration
- Permission configuration
- Statistics summary

### GUI Version

```bash
python check_skills_gui.py
```

Features:
- **5 tabs**: Skills, MCP Servers, Model Config, Permissions, Statistics
- **Refresh button**: Click to re-scan all data in real-time
- **Search**: Filter Skills by keyword
- **Status filter**: Show all/enabled/partial/disabled Skills
- **Color coded**: Green (running), Yellow (warning), Red (stopped)

## MCP Server Detection

The tool detects MCP servers using a **three-layer parallel check**:

| Check | Method | Purpose |
|-------|--------|---------|
| Process | PowerShell queries `python.exe` command lines | Detect MCP server process |
| Main Program | `tasklist` checks for IDA/Ghidra/etc. | Verify host application is running |
| Service Health | HTTP request to service endpoint | Verify service is actually reachable |

### Status Definitions

| Status | Meaning |
|--------|---------|
| ✔ Running | MCP process exists + main program/service is healthy |
| ⚠ Orphan Process | MCP process exists but main program exited or service unreachable |
| ⚠ Not Running | Config file exists but no process found |
| ✘ Not Started | No config file and no process |

### Supported MCP Servers

Currently detects:
- **ida-pro-mcp**: IDA Pro reverse engineering integration
- **kali-mcp**: Kali Linux security tools

To add your own MCP server detection, edit the `known_servers` and detection logic in `collect_mcp_servers()`.

## Customization

### Adding New MCP Servers

In both `check_skills.py` and `check_skills_gui.py`, find `collect_mcp_servers()` and modify:

```python
known_servers = {
    "ida-pro-mcp": "IDA Pro Reverse Engineering",
    "kali-mcp": "Kali Linux Security Tools",
    "your-mcp": "Your Custom MCP Server",  # Add here
}
```

Then add detection logic in the `check_mcp_processes()` function.

### Adding Skill Descriptions

In `SKILL_DESCRIPTIONS` dictionary, add your skill's description:

```python
SKILL_DESCRIPTIONS = {
    "your-skill": (
        "Short Name",
        "Detailed description of what this skill does..."
    ),
}
```

## File Structure

```
├── check_skills.py        # Terminal version
├── check_skills_gui.py    # GUI version (tkinter)
├── README.md              # English documentation
├── README_CN.md           # Chinese documentation
├── LICENSE                # MIT License
├── .gitignore             # Git ignore rules
└── screenshots/           # GUI screenshots (optional)
```

## Troubleshooting

### GUI is blurry on high-DPI displays

The tool includes Windows DPI awareness settings. If it's still blurry:
1. Right-click `python.exe` → Properties → Compatibility
2. Check "Override high DPI scaling behavior"
3. Select "Application" from the dropdown

### PowerShell execution policy error

```bash
# Run as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### tkinter not found

```bash
# Check if tkinter is available
python -c "import tkinter; print('tkinter OK')"

# If not found, reinstall Python with "tcl/tk and IDLE" option checked
```

### MCP detection is slow

The parallel detection should complete in ~2 seconds. If it's slower:
1. Check your network connection (Kali MCP uses HTTP health check)
2. Ensure PowerShell is available on your system
3. Check if antivirus is blocking subprocess calls

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) by Anthropic
- [Catppuccin](https://github.com/catppuccin/catppuccin) color palette (used in GUI)
