import argparse
import sys
from pathlib import Path
import yaml

DEFAULT_PROFILE_DIR = Path.home() / ".portable-user"
DEFAULT_PROFILE_PATH = DEFAULT_PROFILE_DIR / "profile.yaml"

DEFAULT_TEMPLATE = """schema_version: "0.1"
identity:
  name: "你的名字"
  role: "软件工程师"
  language: "zh-CN"

preferences:
  - id: pref-response-style
    value: "先给结论，再展开推理；代码示例优先于文字解释"
    type: communication_style
    confidence: high
    source: manual

constraints:
  - id: constraint-no-framework
    value: "除非明确要求，否则不引入新框架或新依赖"
    type: constraint
    confidence: high
    source: manual
"""

def init_profile():
    """初始化用户画像文件"""
    if DEFAULT_PROFILE_PATH.exists():
        print(f"⚠️ 画像文件已存在: {DEFAULT_PROFILE_PATH}")
        print("如果想重新生成，请先手动删除该文件。")
        return

    DEFAULT_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    with open(DEFAULT_PROFILE_PATH, "w", encoding="utf-8") as f:
        f.write(DEFAULT_TEMPLATE)
    
    print(f"✅ 成功初始化画像文件: {DEFAULT_PROFILE_PATH}")
    print("💡 请使用文本编辑器打开该文件并修改为你自己的信息。")

def load_profile():
    """读取画像数据"""
    if not DEFAULT_PROFILE_PATH.exists():
        print("❌ 找不到画像文件，请先运行: python pctx.py init")
        sys.exit(1)
    
    with open(DEFAULT_PROFILE_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def get_active_items(profile, key):
    """获取有效的条目（过滤掉被覆盖的版本）"""
    items = profile.get(key, [])
    # 简单的版本链过滤逻辑：如果一个条目的 id 被其他人的 supersedes 覆盖了，就不显示
    superseded_ids = set()
    for item in items:
        if "supersedes" in item:
            superseded_ids.add(item["supersedes"])
            
    return [item for item in items if item.get("id") not in superseded_ids]

# ================= 渲染器层 (Renderers) =================

def render_kimi(profile):
    """Kimi 渲染：结构清晰，使用【】标签"""
    lines = ["以下是我的个人背景和偏好设置，请在接下来的对话中严格遵循：\n"]
    
    identity = profile.get("identity", {})
    if identity:
        lines.append("【基本信息】")
        if identity.get("name"): lines.append(f"- 称呼：{identity['name']}")
        if identity.get("role"): lines.append(f"- 职业：{identity['role']}")
        if identity.get("language"): lines.append(f"- 语言：请使用 {identity['language']} 与我交流")
        lines.append("")

    prefs = get_active_items(profile, "preferences")
    if prefs:
        lines.append("【沟通偏好】")
        for p in prefs:
            lines.append(f"- {p['value']}")
        lines.append("")

    constraints = get_active_items(profile, "constraints")
    if constraints:
        lines.append("【我的约束/禁忌】")
        for c in constraints:
            lines.append(f"- {c['value']}")
        lines.append("")

    lines.append("请确认收到以上信息，不需要复述，直接开始回答我的问题。")
    return "\n".join(lines)

def render_chatgpt(profile):
    """ChatGPT 渲染：拆分为 Custom Instructions 的两部分"""
    about_me = []
    how_to_respond = []
    
    identity = profile.get("identity", {})
    if identity.get("name"): about_me.append(f"我的名字是 {identity['name']}。")
    if identity.get("role"): about_me.append(f"我的职业是 {identity['role']}。")
    if identity.get("language"): about_me.append(f"我主要使用 {identity['language']} 交流。")

    constraints = get_active_items(profile, "constraints")
    for c in constraints:
        about_me.append(f"请注意：{c['value']}")

    prefs = get_active_items(profile, "preferences")
    for p in prefs:
        how_to_respond.append(f"- {p['value']}")

    output = [
        "=== 请将以下内容粘贴到 ChatGPT 的 'What should ChatGPT know about you?' ===",
        "\n".join(about_me) if about_me else "无",
        "\n=== 请将以下内容粘贴到 ChatGPT 的 'How should ChatGPT respond?' ===",
        "\n".join(how_to_respond) if how_to_respond else "无"
    ]
    return "\n".join(output)

def render_claude(profile):
    """Claude 渲染：Claude 对 XML 标签的理解力最强"""
    lines = ["<user_profile>"]
    
    identity = profile.get("identity", {})
    if identity:
        lines.append("  <identity>")
        for k, v in identity.items():
            lines.append(f"    <{k}>{v}</{k}>")
        lines.append("  </identity>")

    prefs = get_active_items(profile, "preferences")
    if prefs:
        lines.append("  <preferences>")
        for p in prefs:
            lines.append(f"    <preference>{p['value']}</preference>")
        lines.append("  </preferences>")

    constraints = get_active_items(profile, "constraints")
    if constraints:
        lines.append("  <constraints>")
        for c in constraints:
            lines.append(f"    <constraint>{c['value']}</constraint>")
        lines.append("  </constraints>")

    lines.append("</user_profile>")
    lines.append("\nPlease use the above user_profile to personalize your responses. Do not explicitly mention that you are reading this profile.")
    return "\n".join(lines)

def render_generic(profile):
    """通用渲染：适合作为大部分模型的 System Prompt"""
    lines = ["You are interacting with a user who has the following profile and preferences:\n"]
    
    identity = profile.get("identity", {})
    if identity:
        lines.append("## User Identity")
        if identity.get("name"): lines.append(f"- Name: {identity['name']}")
        if identity.get("role"): lines.append(f"- Role: {identity['role']}")
        if identity.get("language"): lines.append(f"- Language: {identity['language']}")
        lines.append("")

    prefs = get_active_items(profile, "preferences")
    if prefs:
        lines.append("## Communication Preferences")
        for p in prefs:
            lines.append(f"- {p['value']}")
        lines.append("")

    constraints = get_active_items(profile, "constraints")
    if constraints:
        lines.append("## Constraints & Rules")
        for c in constraints:
            lines.append(f"- {c['value']}")

    return "\n".join(lines)

# ================= 命令行接口 (CLI) =================

def export_profile(target):
    profile = load_profile()
    target = target.lower()
    
    renderers = {
        "kimi": render_kimi,
        "chatgpt": render_chatgpt,
        "claude": render_claude,
        "generic": render_generic
    }

    if target not in renderers:
        print(f"❌ 暂不支持的目标模型: {target}")
        print(f"当前支持的格式: {', '.join(renderers.keys())}")
        sys.exit(1)

    output = renderers[target](profile)

    print("\n" + "="*50)
    print(f"🎯 渲染完成，请复制以下内容应用到 {target.upper()}：")
    print("="*50 + "\n")
    print(output)
    print("\n" + "="*50)

def main():
    parser = argparse.ArgumentParser(description="Portable User Context CLI")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    subparsers.add_parser("init", help="初始化用户画像文件")

    export_parser = subparsers.add_parser("export", help="导出用户画像")
    export_parser.add_argument("--for", dest="target", required=True, 
                               help="目标模型 (支持: kimi, chatgpt, claude, generic)")

    args = parser.parse_args()

    if args.command == "init":
        init_profile()
    elif args.command == "export":
        export_profile(args.target)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
