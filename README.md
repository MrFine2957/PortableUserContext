# Portable User Context (pctx)

**English** | [简体中文](#简体中文)

> **Stop introducing yourself to every AI.** 
> Define your user profile once, and carry it seamlessly across GPT, Kimi, Claude, Gemini, and any other model. 

[![Status](https://img.shields.io/badge/status-early%20MVP-blue)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)]()

## Why this project?

AI models have their own "memories" (ChatGPT Memory, Claude Memory, Kimi context). The problem? **They belong to the model providers, not to you.** 

When you switch from GPT to Kimi, the new model knows nothing about you. You have to manually paste your background, preferences, and constraints again.

`pctx` solves this by decoupling your **user profile** from the model's runtime. It stores your profile as a local YAML file, versions it, and renders it into the optimal prompt format for different models.

### How it compares

| Feature | ChatGPT / Claude Memory | Custom Prompts / Notion | **Portable User Context** |
| :--- | :--- | :--- | :--- |
| **Cross-model Support** | ❌ Locked in silos | ✅ Manual copy-paste | ✅ **One command to render** |
| **Local-first / Privacy** | ❌ Stored on cloud | ✅ Local | ✅ **100% Local, no telemetry** |
| **Version Control** | ❌ Overwrites silently | ❌ Messy | ✅ **Git-like history, active filtering** |
| **Context Injection** | 🟡 Good for 1 model | ❌ Manual formatting | ✅ **Model-specific rendering** |

## Quick Start

*Note: This is an early MVP. Currently supports Kimi export. More renderers coming soon.*

1. Clone the repo and install dependencies:
   ```bash
   git clone https://github.com/MrFine2957/PortableUserContext.git
   cd PortableUserContext
   pip install pyyaml
