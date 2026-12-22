# Dodin

**for tables worth setting** · [dodin.app](https://dodin.app)

Dodin turns your AI into a chef's consultant, guiding you from concept to elaborate menu. This repo is the Dodin plugin and its marketplace: the [`dodin-menu`](skills/dodin-menu) skill, and the Dodin connector that remembers your menus, notes and profile in your Dodin account.

## Install

**Claude app** (claude.ai, desktop, mobile)
- **Customize → Plugins → Add → Add marketplace**, enter `pivdeu/Dodin-public`, then install **dodin**. Updates arrive with the marketplace.
- Or download [dodin.zip](https://dodin.app/dodin.zip) and choose **Upload plugin** instead.

**Claude Code**

```
/plugin marketplace add pivdeu/Dodin-public
/plugin install dodin@dodin
```

**ChatGPT**: upload [dodin.zip](https://dodin.app/dodin.zip) under **Plugins → Add ZIP file**, or the skill alone, [dodin-menu.zip](https://dodin.app/dodin-menu.zip), under **Plugins → Skills → Upload** (Business, Enterprise, Edu).

**Codex and other agents**: `npx skills add pivdeu/Dodin-public`, or unzip [dodin-menu.zip](https://dodin.app/dodin-menu.zip) into `~/.agents/skills`.

Then start a new chat and describe a dinner you're planning, or ask what to cook tonight. The first time Dodin saves something, you're asked to sign in to Dodin or create an account.

## What it stores, fetches and runs

- **With the connector**, your assistant saves your menus, food notes and cooking profile (such as region, kitchen, dislikes and wine shop) to your Dodin account at `api.dodin.app`. It looks there before proposing a menu, so it can take earlier dinners into account. Each menu has a link for the host, which opens the whole menu after signing in at `menu.dodin.app`, and a guest link, which shows only the menu card and which anyone who has it can open.
- **Without it**, nothing goes to Dodin. The menu stays in the chat, in an artifact, or in local markdown files.
- **Scripts** the assistant may run, all Python without extra packages: `fetch_recipe.py` and `shop_catalog.py` fetch recipe pages and wine shop pages you or the assistant picked; `validate.py` checks a menu and `render.py` makes a printable card, both offline.

## About this repository

This repository only publishes Dodin: the plugin, its marketplace, the skill and the connector configuration. It is generated from Dodin's main repository whenever the plugin changes, so please don't open changes here; they would be overwritten. Questions and feedback: [dodin.app](https://dodin.app).

```
.claude-plugin/plugin.json        the plugin manifest
.claude-plugin/marketplace.json   this repo as a marketplace (plugin source: ./)
.mcp.json                         the Dodin connector (https://api.dodin.app/mcp)
skills/dodin-menu/                the skill
```
