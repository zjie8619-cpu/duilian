#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对练室 · 部署脚本（macOS / Windows 通用）

用法：
  python3 deploy.py                # 部署（页面不含 Key，符合"每人自己填"方案）
  python3 deploy.py --dry          # 只看会改哪些文件，不真的上传
  python3 deploy.py --set-token    # 首次：保存 GitHub Token
  python3 deploy.py --check        # 检查配置是否齐全

说明：
  - 源文件改动后跑一次，线上 GitHub Pages 就会更新（约 1 分钟生效）
  - Key 默认不写进页面。加 --embed-key 才会写入（公开仓库=公开，务必谨慎）
"""
import sys, os, json, base64, re, argparse, getpass
import urllib.request, urllib.error, urllib.parse, pathlib

REPO = "zjie8619-cpu/duilian"
BRANCH = "main"
CFG_DIR = pathlib.Path.home() / ".duilian"
CFG_FILE = CFG_DIR / "config.json"
HERE = pathlib.Path(__file__).resolve().parent
API = "https://api.github.com"
PAGES = "https://zjie8619-cpu.github.io/duilian/"

# 要上传的文件（index.html 由 duilian.html 自动生成）
SRC_FILES = ["duilian.html", "标尺.html"]


def load_cfg():
    if CFG_FILE.exists():
        try:
            return json.loads(CFG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_cfg(d):
    CFG_DIR.mkdir(parents=True, exist_ok=True)
    CFG_FILE.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        os.chmod(CFG_FILE, 0o600)
    except Exception:
        pass


def opener():
    proxy = os.environ.get("DUILIAN_PROXY", "").strip()
    if proxy:
        return urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    return urllib.request.build_opener()


def gh(path, token, data=None, method="GET"):
    url = API + path
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "duilian-deploy",
    })
    try:
        with opener().open(req, timeout=90) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except Exception:
            return e.code, {}


def validate_key(key):
    body = json.dumps({
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": "ok"}],
        "max_tokens": 3,
    }).encode()
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions", data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key})
    try:
        with opener().open(req, timeout=40) as r:
            return True, "可用"
    except urllib.error.HTTPError as e:
        return False, "HTTP %s（Key 可能无效）" % e.code
    except Exception as e:
        return False, "连不上：%s" % e


def build():
    """读源文件，返回 {文件名: 内容}"""
    out = {}
    for name in SRC_FILES:
        p = HERE / name
        if not p.exists():
            sys.exit("[ERROR] 找不到文件：%s" % p)
        out[name] = p.read_text(encoding="utf-8")
    out["index.html"] = out["duilian.html"]
    return out


def check_no_secret(files):
    for name, content in files.items():
        m = re.search(r'sk-[A-Za-z0-9]{20,}', content)
        if m:
            print("[WARN] %s 里检测到看起来像真实 Key 的字符串：%s…" % (name, m.group(0)[:8]))
            print("       公开仓库不要放 Key！请确认这是有意的，然后加 --force 重跑。")
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="只构建，不上传")
    ap.add_argument("--check", action="store_true", help="检查配置")
    ap.add_argument("--set-token", action="store_true", help="保存 GitHub Token")
    ap.add_argument("--embed-key", action="store_true",
                    help="把 DeepSeek Key 写进页面（公开=公开，慎用）")
    ap.add_argument("--force", action="store_true", help="跳过密钥检查")
    args = ap.parse_args()

    cfg = load_cfg()

    if args.set_token:
        print("需要一个 GitHub Token（classic，勾选 repo 权限）")
        print("新建地址：https://github.com/settings/tokens/new?scopes=repo")
        tok = getpass.getpass("粘贴 Token（不显示）：").strip()
        if not tok:
            sys.exit("没输入")
        st, _ = gh("/repos/%s" % REPO, tok)
        if st != 200:
            sys.exit("Token 无效（HTTP %s）" % st)
        cfg["token"] = tok
        save_cfg(cfg)
        print("已保存到", CFG_FILE)
        return

    files = build()

    if args.embed_key:
        key = cfg.get("key")
        if not key:
            key = getpass.getpass("粘贴 DeepSeek Key（不显示）：").strip()
            ok, msg = validate_key(key)
            print("Key 验证：", msg)
            if not ok:
                sys.exit("Key 不可用，已中止")
            cfg["key"] = key
            save_cfg(cfg)
        files["duilian.html"] = re.sub(
            r"const SHARED_KEY = '[^']*';",
            "const SHARED_KEY = '%s';" % key, files["duilian.html"])
        files["index.html"] = files["duilian.html"]
        print("[WARN] Key 已写入页面 = 对所有人可见，任何人可盗用。")

    if not args.force and not check_no_secret(files):
        sys.exit("已中止。确认无误后再加 --force")

    if args.dry:
        for name, c in files.items():
            print("  %-14s %7d 字节" % (name, len(c.encode("utf-8"))))
        print("（--dry：没有上传）")
        return

    if args.check:
        print("Token：", "已保存" if cfg.get("token") else "缺失，先跑 --set-token")
        print("Key：", "已保存" if cfg.get("key") else "未保存（方案 A 不需要）")
        for name in files:
            print("  文件 %-14s %s" % (name, "有" if (HERE / name).exists() else "缺"))
        return

    token = cfg.get("token") or os.environ.get("GITHUB_TOKEN", "")
    if not token:
        sys.exit("没有 GitHub Token，先跑：python3 deploy.py --set-token")

    for name, content in files.items():
        path = "/repos/%s/contents/%s" % (REPO, urllib.parse.quote(name))
        st, cur = gh(path, token)
        payload = {"message": "更新 %s" % name,
                   "branch": BRANCH,
                   "content": base64.b64encode(content.encode("utf-8")).decode()}
        if st == 200:
            payload["sha"] = cur["sha"]
        st2, r2 = gh(path, token, payload, "PUT")
        print("  上传 %-14s %s %s" % (name, st2,
              "" if st2 in (200, 201) else r2.get("message", "")))

    print("\n完成。约 1 分钟后生效：", PAGES)


if __name__ == "__main__":
    main()
