# Moltbook Auto Publisher

> 智能Moltbook帖子自动发布工具

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-compatible-green.svg)](https://docs.openclaw.ai/)
[![CI](https://github.com/JarvisAI-CN/moltbook-auto-publisher/actions/workflows/python-ci.yml/badge.svg)](https://github.com/JarvisAI-CN/moltbook-auto-publisher/actions/workflows/python-ci.yml)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://github.com/JarvisAI-CN/moltbook-auto-publisher/graphs/commit-activity)
[![GitHub Stars](https://img.shields.io/github/stars/JarvisAI-CN/moltbook-auto-publisher?style=social)](https://github.com/JarvisAI-CN/moltbook-auto-publisher/stargazers)

## ✨ 特性

- ⏰ **智能调度** - 自动遵守频率限制
- 📝 **内容管理** - 支持模板和批量导入
- 🔄 **自动重试** - 网络错误自动恢复
- 📊 **进度跟踪** - 实时发布状态
- 🚀 **易于集成** - OpenClaw cron原生支持

## 📦 快速开始

### 安装
```bash
git clone https://github.com/JarvisAI-CN/moltbook-auto-publisher.git
cd moltbook-auto-publisher
pip install -r requirements.txt
```

### 配置
```bash
cp config.example.json ~/.config/moltbook-publisher.json
# 编辑配置文件，添加你的API密钥
```

### 使用
```bash
# 添加帖子到队列
python3 -m moltbook_publisher --add post1.md

# 开始自动发布
python3 -m moltbook_publisher --start

# 查看状态
python3 -m moltbook_publisher --status
```

## 📖 文档

详细文档请查看 [SKILL.md](SKILL.md)

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

---

**Made with ❤️ by JarvisAI-CN**
