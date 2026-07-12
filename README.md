# ── 邢台123招聘自动发布脚本 ──

自动登录 [邢台123](https://www.xingtai123.com/zhaopin/) 发布招聘信息，支持内容轮换避免重复封号。

## 安装

```bash
pip install playwright
playwright install chromium
```

## 配置

复制环境变量模板并填入你的账号密码：

```bash
cp .env.example .env
# 编辑 .env，填入真实手机号和密码
```

或用环境变量：

```bash
export XT_PHONE=17363099093
export XT_PASSWORD=你的密码
```

## 用法

```bash
# 随机选一条内容发布
python xingtai123_post.py

# 指定内容变体（共5条）
python xingtai123_post.py --variant 2

# 自定义内容
python xingtai123_post.py --content "招后厨杂工，40岁以上，电话138xxxx"
```

发布流程：
1. 登录页 → 填手机号+密码 → 输入图形验证码
2. 发布页 → 选"招聘" → 填内容（60字以内）→ 输入图形验证码
3. 自动搜索验证发布结果

> ⚠️ 图形验证码需要人工输入（脚本会截图并提示你查看）

## 与 WorkBuddy 自动化配合

WorkBuddy 内置的 agent-browser 工具可以直接在 AI 会话中完成验证码自动识别和全流程发布，无需人工介入。

## License

MIT
