import argparse
import sys
from pathlib import Path
import yaml

# 默认的画像保存路径：~/.portable-user/profile.yaml
DEFAULT_PROFILE_DIR = Path.home() / ".portable-user"
DEFAULT_PROFILE_PATH = DEFAULT_PROFILE_DIR / "profile.yaml"

# 默认的初始化模板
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

    # 创建目录和文件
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


def render_kimi(profile):
    """将画像渲染为 Kimi 友好的 system prompt 格式"""
    lines = ["以下是我的个人背景和偏好设置，请在接下来的对话中严格遵循：\n"]

    # 1. 身份信息
    identity = profile.get("identity", {})
    if identity:
        lines.append("【基本信息】")
        if identity.get("name"): lines.append(f"- 称呼：{identity['name']}")
        if identity.get("role"): lines.append(f"- 职业：{identity['role']}")
        if identity.get("language"): lines.append(f"- 语言：请使用 {identity['language']} 与我交流")
        lines.append("")

    # 2. 沟通偏好
    prefs = profile.get("preferences", [])
    if prefs:
        lines.append("【沟通偏好】")
        for p in prefs:
            # 如果是推断出来的（inferred）且没有确认，可以选择跳过，这里暂不处理
            lines.append(f"- {p['value']}")
        lines.append("")

    # 3. 约束条件
    constraints = profile.get("constraints", [])
    if constraints:
        lines.append("【我的约束/禁忌】")
        for c in constraints:
            lines.append(f"- {c['value']}")
        lines.append("")

    lines.append("请确认收到以上信息，不需要复述，直接开始回答我的问题。")
    return "\n".join(lines)


def export_profile(target):
    """导出画像"""
    profile = load_profile()

    if target == "kimi":
        output = render_kimi(profile)
    else:
        print(f"❌ 暂不支持的目标模型: {target}")
        print("当前支持的格式: kimi")
        sys.exit(1)

    print("\n" + "=" * 40)
    print(f"🎯 渲染完成，请复制以下内容粘贴到 {target.upper()} 的 System Prompt 或自定义指令中：")
    print("=" * 40 + "\n")
    print(output)
    print("\n" + "=" * 40)


def main():
    parser = argparse.ArgumentParser(description="Portable User Context CLI")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # init 命令
    subparsers.add_parser("init", help="初始化用户画像文件")

    # export 命令
    export_parser = subparsers.add_parser("export", help="导出用户画像")
    export_parser.add_argument("--for", dest="target", required=True, help="目标模型 (如: kimi)")

    args = parser.parse_args()

    if args.command == "init":
        init_profile()
    elif args.command == "export":
        export_profile(args.target)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()