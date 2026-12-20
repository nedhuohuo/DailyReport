#!/usr/bin/env python3
"""
dr_scan.py - DailyReport 仓库发现与扫描引擎

扫描一个或多个工作区目录，发现所有 Git 仓库，读取每个仓库的 Git 用户配置。
支持全量扫描和增量检测（仅发现新增仓库）。

用法:
  python3 dr_scan.py --workspace /path/to/root
  python3 dr_scan.py --workspace /path/to/android --workspace /path/to/ios
  python3 dr_scan.py --config ~/.config/dailyreport/config.json --detect-new

输出: JSON 数组到 stdout
"""

import argparse
import os
import sys
from pathlib import Path

# 确保可以导入同目录的模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dr_common import (
    config_workspace_roots,
    discover_repos_in_workspaces,
    eprint,
    json_output,
    load_config,
)


def scan_workspaces(workspace_roots, skip_dirs=None, max_depth=5):
    """
    扫描一个或多个工作区目录，发现所有 Git 仓库，包含嵌在其他仓库里的仓库。

    策略:
    - 递归遍历目录树，查找包含 .git 的目录
    - 找到仓库后继续查看子目录，以便发现嵌套仓库
    - 不进入 .git、隐藏目录和 skip_dirs
    - 深度上限 max_depth 层
    - 跨工作区保持仓库名唯一

    返回仓库信息列表。
    """
    return discover_repos_in_workspaces(workspace_roots, skip_dirs, max_depth)


def detect_new_repos(workspace_roots, config, skip_dirs=None, max_depth=5):
    """
    增量检测：扫描工作区并对比已注册仓库列表，只返回新发现的仓库。
    """
    all_repos = scan_workspaces(workspace_roots, skip_dirs, max_depth)
    registered_paths = {r["path"] for r in config.get("repositories", [])}
    return [r for r in all_repos if r["path"] not in registered_paths]


def resolve_workspace_roots(cli_workspaces, config):
    roots = [str(Path(item).expanduser()) for item in (cli_workspaces or []) if str(item).strip()]
    if roots:
        return roots
    return config_workspace_roots(config or {})


def main():
    parser = argparse.ArgumentParser(description="DailyReport 仓库扫描引擎")
    parser.add_argument(
        "--workspace",
        action="append",
        default=[],
        help="工作区根目录路径，可重复传入多个",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="配置文件路径（用于读取扫描设置，或在未传 --workspace 时读取工作区列表）",
    )
    parser.add_argument(
        "--detect-new",
        action="store_true",
        help="增量检测模式：仅输出新发现的仓库",
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        default=5,
        help="扫描深度上限（默认 5）",
    )
    args = parser.parse_args()

    config = None
    skip_dirs = None
    max_depth = args.max_depth

    if args.config:
        config = load_config(args.config)
    elif args.detect_new or not args.workspace:
        config = load_config()

    if config and "scan_settings" in config:
        skip_dirs = config["scan_settings"].get("skip_dirs")
        max_depth = config["scan_settings"].get("max_depth", max_depth)

    workspace_roots = resolve_workspace_roots(args.workspace, config)
    if not workspace_roots:
        eprint("错误: 未指定工作区目录，请传入 --workspace 或在配置中设置 workspace_roots")
        sys.exit(1)

    missing = [root for root in workspace_roots if not Path(root).expanduser().is_dir()]
    if missing:
        eprint("错误: 工作区目录不存在: " + ", ".join(missing))
        sys.exit(1)

    if args.detect_new:
        if config is None:
            eprint("错误: 增量检测模式需要配置文件，请先执行 /daily-report:dr_init")
            sys.exit(1)
        repos = detect_new_repos(workspace_roots, config, skip_dirs, max_depth)
    else:
        repos = scan_workspaces(workspace_roots, skip_dirs, max_depth)

    json_output(repos)


if __name__ == "__main__":
    main()
