# Dodin

**for tables worth setting** · [dodin.app](https://dodin.app)

Dodin turns your AI into a chef's consultant, guiding you from concept to elaborate menu. It is an [Agent Skill](https://agentskills.io): [`skills/dodin-menu`](skills/dodin-menu).

## Install

**Claude app** (claude.ai, desktop, mobile): download [`dodin-menu.zip`](https://github.com/pivdeu/Dodin-public/raw/main/dodin-menu.zip), then **Plugins → Add → Upload plugin** (older layout: **Customize → Skills → Upload a skill**). Code execution must be on.

**ChatGPT** (Business, Enterprise, Edu): **Plugins → Skills → Add → Upload from your computer**, with the same zip.

**Claude Code, Codex and other agents:**

```sh
npx skills add pivdeu/Dodin-public
```

or by hand: unzip `dodin-menu.zip` into `~/.claude/skills` (Claude Code) or `~/.agents/skills` (Codex and others).

Then start a new chat and describe a dinner you're planning.
