# 对练室 · Mac 使用说明

一套能在 Mac 上继续改、继续部署的最小环境。**不需要装任何依赖**（Mac 自带 Python 3）。

---

## 一、先搞清 3 件事

| 东西 | 在哪 | 说明 |
|---|---|---|
| 源文件 | `duilian.html`、`标尺.html` | **只改这两个** |
| `index.html` | 自动生成 | 跟 duilian.html 一模一样，别手改 |
| 线上地址 | https://zjie8619-cpu.github.io/duilian/ | 托管在 GitHub Pages |

改完 `duilian.html`，跑一次部署，1 分钟后线上就变了。

---

## 二、第一次在 Mac 上准备（约 5 分钟）

### 1. 把文件夹拷到 Mac

整个 `mac迁移包` 文件夹放到家目录，比如：

```
/Users/你的用户名/Duilian
```

### 2. 打开「终端」

Spotlight 搜 `终端` / `Terminal`，然后：

```bash
cd ~/Duilian
```

### 3. 生成一个 GitHub Token（只需一次）

浏览器打开：

```
https://github.com/settings/tokens/new?scopes=repo
```

- Note 填 `duilian-deploy`
- Expiration 选 `No expiration`（或 1 年）
- **勾选 `repo`**
- 点最下面 Generate token，**复制生成的那串 Token**（只显示一次，以 ghp 开头）

回到终端：

```bash
python3 deploy.py --set-token
```

粘进去回车（**粘贴时屏幕不显示字符，是正常的**）。看到「已保存」就成了。

> 粘贴快捷键在 Mac 终端是 `Command + V`

### 4. 检查

```bash
python3 deploy.py --check
```

应该看到：Token 已保存、三个文件都有。

---

## 三、日常怎么用

### 改完代码，推上线

```bash
cd ~/Duilian
python3 deploy.py
```

输出「上传 duilian.html 200」就成功了，1 分钟后刷新线上地址。

想先看看改了什么、不真上传：

```bash
python3 deploy.py --dry
```

### 本地预览（改的时候边看边调）

双击 `打开本地预览.command`。**如果提示"无法打开"或没有反应**，先在终端跑一次：

```bash
cd ~/Duilian && chmod +x *.command
```

之后就都能双击了。或者直接用命令：

```bash
cd ~/Duilian && python3 -m http.server 8899
```

然后浏览器开 http://localhost:8899/duilian.html

关掉：在终端按 `Control + C`

---

## 四、Key 怎么处理（重要）

**默认方案：每人自己填一次。**

- `deploy.py` 默认**不往页面里写 Key**
- 新人第一次打开页面，粘一次 Key，浏览器就记住了

### 绝对不要做的事

**不要把 Key 写进页面然后推上 GitHub。** 这个仓库是公开的，有人专门扫这种 Key，几分钟内就会被盗刷（我们已经被盗刷过一次，100 元）。

如果你哪天真需要"别人打开就能用"，正确做法是搭中转（Cloudflare Worker），Key 存服务器上，**不要**用 `--embed-key`。

`--embed-key` 这个参数留着只是为了紧急调试，脚本会警告并需要额外确认。

---

## 五、常见问题

**Q：提示 `找不到文件：duilian.html`**
A：没 `cd` 到对的目录。先 `cd ~/Duilian`。

**Q：`python3: command not found`**
A：装一下 Xcode 命令行工具：`xcode-select --install`，然后重开终端。

**Q：上传报 401 / 403**
A：Token 失效或没勾 `repo`。重新跑 `python3 deploy.py --set-token`。

**Q：上传成功但线上没变**
A：GitHub Pages 有缓存，等 1-2 分钟；或者强制刷新（`Command + Shift + R`）。

**Q：想撤回某次改动**
A：打开 https://github.com/zjie8619-cpu/duilian/commits/main ，找到上一次提交，或者直接改文件再推一次。

---

## 六、这个包里还有什么

| 文件 | 用途 |
|---|---|
| `deploy.py` | 部署脚本（Mac / Windows 通用） |
| `duilian.html` | 主程序（单文件，含全部逻辑和样式） |
| `标尺.html` | 评分校准页（30 通录音 + 主管打分） |
| `rules.json` | 质检规则库（A+/A/B/C 共 19 条），改规则改这里 |
| `打开本地预览.command` | 双击启动本地服务器 |
| `部署.command` | 双击部署 |
| `迁移清单.md` | 还有什么东西要一起搬 |
