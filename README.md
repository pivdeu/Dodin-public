# Dodin

**for tables worth setting** · [dodin.app](https://dodin.app)

Dodin turns your AI into a chef's consultant, guiding you from concept to elaborate menu. This repo is the Dodin plugin and its marketplace: the [`dodin-menu`](skills/dodin-menu) skill, and the Dodin connector that remembers your menus, notes and profile in your Dodin account.

## Install

**Claude app** (claude.ai, desktop, mobile)
- **Customize → Plugins → Add → Add marketplace**, enter `pivdeu/Dodin-public`, then install **dodin**. Updates arrive with the marketplace.
- Or download [`dist/dodin.zip`](https://github.com/pivdeu/Dodin-public/raw/main/dist/dodin.zip) and choose **Upload plugin** instead.

**Claude Code**

```
/plugin marketplace add pivdeu/Dodin-public
/plugin install dodin@dodin
```

**ChatGPT**: upload [`dist/dodin.zip`](https://github.com/pivdeu/Dodin-public/raw/main/dist/dodin.zip) under **Plugins → Add ZIP file**, or the skill alone, [`dist/dodin-menu.zip`](https://github.com/pivdeu/Dodin-public/raw/main/dist/dodin-menu.zip), under **Plugins → Skills → Upload** (Business, Enterprise, Edu).

**Codex and other agents**: `npx skills add pivdeu/Dodin-public`, or unzip `dist/dodin-menu.zip` into `~/.agents/skills`.

Then start a new chat and describe a dinner you're planning. The first time Dodin saves something, you're asked to sign in to Dodin or create an account.

## About this repository

This repository only publishes Dodin: the plugin, its marketplace, the skill and the connector configuration. It is generated from Dodin's main repository whenever the plugin changes, so please don't open changes here; they would be overwritten. Questions and feedback: [dodin.app](https://dodin.app).

```
.claude-plugin/plugin.json        the plugin manifest
.claude-plugin/marketplace.json   this repo as a marketplace (plugin source: ./)
.mcp.json                         the Dodin connector (https://api.dodin.app/mcp)
skills/dodin-menu/                the skill
dist/                             the plugin and the skill as zips
```
