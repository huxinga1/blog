#!/usr/bin/env python3
"""把当前仓库内容（git ls-files 列出的文件）通过 GitHub REST API 推送到 main 分支。

为什么不用 git push：这台 NAS 访问 github.com 超时（TLS/网络被掐），
但 api.github.com 可以直连，所以用 Git Data API 建 tree + commit + 更新 ref。

用法: python3 tools/github_push.py ["提交说明"]
"""
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

TOKEN_FILE = "/vol3/@appshare/com.dustinky.qwenpaw/.github_token"
REPO = "huxinga1/blog"
BRANCH = "main"
BASE = "https://api.github.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def api(method, path, data=None):
    headers = {
        "Authorization": "Bearer " + TOKEN,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "hexo-blog-publisher",
    }
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:800]
        raise SystemExit(f"GitHub API {method} {path} -> {e.code}: {detail}")


def get_head_sha():
    """返回 main 分支当前 commit sha；仓库为空返回 None。"""
    try:
        ref = api("GET", f"/repos/{REPO}/git/ref/heads/{BRANCH}")
        return ref["object"]["sha"]
    except SystemExit as e:
        if "404" in str(e) or "409" in str(e):
            return None
        raise


def build_tree():
    files = subprocess.check_output(["git", "ls-files"], cwd=ROOT).decode().splitlines()
    entries = []
    for path in files:
        if path.startswith(".git/"):
            continue
        full = os.path.join(ROOT, path)
        data = open(full, "rb").read()
        try:
            text = data.decode("utf-8")
            content = text
        except UnicodeDecodeError:
            import base64 as b64

            content = None
            blob = api(
                "POST",
                f"/repos/{REPO}/git/blobs",
                {"content": b64.b64encode(data).decode(), "encoding": "base64"},
            )
            entries.append(
                {"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}
            )
            continue
        mode = "100755" if path.endswith(".sh") else "100644"
        entries.append(
            {"path": path, "mode": mode, "type": "blob", "content": content}
        )
    return entries


def main():
    global TOKEN
    TOKEN = open(TOKEN_FILE, "r").read().strip()
    msg = sys.argv[1] if len(sys.argv) > 1 else "更新博客"

    parent = get_head_sha()

    if parent is None:
        # 空仓库：Git Data API 会报 409 "Git Repository is empty"，先用 Contents API
        # 提交第一个文件把仓库初始化出 main 分支，再走正常流程
        readme = os.path.join(ROOT, "README.md")
        content = open(readme, "rb").read()
        api(
            "PUT",
            f"/repos/{REPO}/contents/README.md",
            {
                "message": "初始化仓库",
                "content": base64.b64encode(content).decode(),
                "branch": BRANCH,
            },
        )
        parent = get_head_sha()
        print("已通过 Contents API 初始化 main 分支:", parent)

    entries = build_tree()
    print(f"文件 {len(entries)} 个，父提交 {parent}")

    tree = api("POST", f"/repos/{REPO}/git/trees", {"tree": entries})
    author = {
        "name": "huxinga1",
        "email": "huxinga1@users.noreply.github.com",
    }
    commit_payload = {"message": msg, "tree": tree["sha"], "author": author, "committer": author}
    if parent:
        commit_payload["parents"] = [parent]
    commit = api("POST", f"/repos/{REPO}/git/commits", commit_payload)
    print("新 commit:", commit["sha"])

    if parent:
        api(
            "PATCH",
            f"/repos/{REPO}/git/refs/heads/{BRANCH}",
            {"sha": commit["sha"], "force": False},
        )
    else:
        api(
            "POST",
            f"/repos/{REPO}/git/refs",
            {"ref": f"refs/heads/{BRANCH}", "sha": commit["sha"]},
        )
    print(f"已更新 {REPO} 的 {BRANCH} 分支 -> {commit['sha'][:12]}")


if __name__ == "__main__":
    main()
