# file-organizer

智能文件分类与整理 — 扫描目录、AI 自动归纳分类、生成整理方案（含 undo 脚本），确认后移动文件到目标结构。

## 安装

Linux / Mac：

```bash
git clone https://github.com/tailoroo/file-organizer-skill.git ~/.claude/skills/file-organizer
```

Windows（PowerShell）：

```powershell
git clone https://github.com/tailoroo/file-organizer-skill.git $HOME/.claude/skills/file-organizer
```

## 使用

对 Claude 说：

```
整理 ~/Downloads
扫描 ~/Desktop
file-organizer
```

## 特性

- AI 自动分析文件名，提出分类方案让你确认
- 执行前必须确认，不会偷偷动你的文件
- 自动生成 `undo.sh`，运行即可恢复原状
- 不直接删除文件，移入回收站
- 同名文件自动加后缀，不会覆盖

## 许可

MIT
