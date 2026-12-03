# Portable User Context

**Your user profile, not the model's memory.**
**定义一次，带到每个模型。**

一个本地优先的 CLI + 轻量服务，把你的用户画像维护为结构化数据，并按目标模型的提示格式渲染后注入。目标是在 GPT、Kimi、Claude、Gemini、DeepSeek 等模型之间切换时，不用反复自我介绍。

> **Status: early MVP / design draft.** 命令、Schema 和渲染器仍在快速迭代，可能发生不兼容变更。

---

## 为什么需要这个项目

今天的大模型各有各的“记忆”：

- ChatGPT 的 memory / custom instructions
- Claude 的 memory
- Kimi、豆包、DeepSeek 等各自的会话上下文
- 各种浏览器扩展和 MCP 记忆服务器

问题是：**这些记忆默认属于模型厂商的运行时，不属于你。**

当你从 GPT 切到 Kimi，新模型不知道你是谁、偏好什么沟通方式、有哪些长期约束。你只能复制粘贴一段自我介绍，而且每次格式还不一样。

Portable User Context 的切入点是：

> 不试图替代完整的“AI 记忆操作系统”，而是把**用户画像**从模型运行时中解耦出来，变成一个用户自己拥有、任何模型都能读取的轻量上下文层。

它解决的不是“记忆检索”，而是 **“跨模型上下文的可携带性与表达质量”**。

---

## 核心特性

- **本地优先**：画像默认保存在 `~/.portable-user/profile.yaml`，无账号、无云同步、无遥测。
- **结构化用户画像**：身份、偏好、约束、技能、沟通风格、项目背景，而不是一堆对话片段。
- **版本演进**：新偏好可以替代旧偏好，导出时只输出当前有效画像，避免自相矛盾。
- **按模型渲染**：同一份画像可导出为 Kimi system prompt、ChatGPT custom instructions、Claude memory 格式或通用文本。
- **手动优先，推断后置**：从对话推断出的画像默认进入 `pending`，用户确认后才生效。
- **CLI + MCP 双入口**：既可以手动导出粘贴，也可以作为 MCP server 被支持 MCP 的客户端调用。
- **不做向量数据库**：画像本身是精炼的、总量可控的用户模型，目标 500–1500 tokens。

---

## 非目标

这个项目**不打算**做：

- 云同步的记忆平台
- 自动静默写入用户偏好
- 替代向量记忆库或完整 Agent 记忆系统
- 依赖浏览器注入作为唯一接入方式

MVP 先把“手动维护一份好画像，并高质量导出到不同模型”这条路跑通，再叠加自动化和 MCP。

---

## 快速开始（规划中）

当前处于早期开发阶段。计划中的使用方式：

```bash
# 初始化画像
pctx init

# 添加一条偏好
pctx add preference \
  --id pref-response-style \
  --value "先给结论，再展开推理；代码示例优先于文字解释"

# 查看当前有效画像
pctx show

# 导出给 Kimi
pctx export --for kimi

# 导出给 ChatGPT custom instructions
pctx export --for chatgpt

# 从 ChatGPT 导出数据中导入候选画像
pctx import --source chatgpt ./chatgpt-export.zip

# 审核推断出的候选条目
pctx review

# 作为 MCP server 启动
pctx serve --mcp
