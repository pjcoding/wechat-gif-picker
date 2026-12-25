# 微信表情包导出助手 · WeChat GIF Picker

![微信表情包导出助手，01 号奶龙露齿憨笑，02 号橘白猫竖起两个大拇指](assets/cover.jpg)

**看预览，报编号，一句话导出 GIF。**

打开 **Codex** 或 **腾讯 WorkBuddy**，告诉它你的表情存在哪个文件夹。助手会把动图排好、标上编号。看中哪张，直接在对话里报编号就行。

> 我要第 2 张点赞的猫咪，帮我去掉黑边，保存成 GIF。

助手会另存完整动图，保留原文件。已经知道要哪张？直接把那张 GIF 发给助手就行。

[我用 Codex](#我用-codex) · [我用腾讯 WorkBuddy](#我用腾讯-workbuddy) · [下载技能 ZIP](https://github.com/pjcoding/wechat-gif-picker/archive/refs/heads/main.zip)

## 第一次选表情

1. 把已经保存到电脑的表情放在同一个文件夹里，把文件夹路径发给助手。
2. 说 **「用微信表情包导出助手给我看看这个文件夹里的动图。」** 每页最多 8 张，每张预览开头约 3 秒。想继续看就说「下一页」。
3. 看中哪张就报编号，例如 **「导出这一页的第 2 和第 5 张，去掉黑边，告诉我存在哪儿了。」** 导出的是整段动画。想留黑边，就说「保留原尺寸」。

## 把技能装进你的助手

### 我用 Codex

把下面这段话复制到能访问本机文件的 Codex 对话里。

> 请从 https://github.com/pjcoding/wechat-gif-picker 安装「微信表情包导出助手」到我的个人技能目录。请检查本机是否有 Python 3.9 或更高版本和 FFmpeg，缺什么就告诉我。

装好后新开一个对话，输入「用 $wechat-gif-picker 预览我的表情文件夹」。喜欢手动安装的话，也可以把含有 SKILL.md 和 scripts 的整个目录放到 `~/.agents/skills/wechat-gif-picker/`。[Codex 技能说明](https://developers.openai.com/codex/skills/)

### 我用腾讯 WorkBuddy

1. [下载技能 ZIP](https://github.com/pjcoding/wechat-gif-picker/archive/refs/heads/main.zip) 并解压，找到同时包含 `SKILL.md` 和 `scripts` 的文件夹。
2. 在 WorkBuddy 桌面端打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，选择这个文件夹。若窗口要求选择 ZIP，把该文件夹里的文件一起压成 ZIP 后上传。
3. 打开能访问表情文件夹的本地工作区，告诉助手「用微信表情包导出助手预览这个文件夹里的表情」。第一次使用可以先问「帮我检查这台电脑有没有 Python 3.9 或更高版本和 FFmpeg」。[WorkBuddy 技能说明](https://wb.tencentbuddy.com/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)

Python 和 FFmpeg 是在电脑上读取、处理动图的工具，装好后就可以直接在对话里选图。这个技能无需单独配置 API 密钥。

## 可处理的素材

- 本地 GIF，以及 FFmpeg 可以直接读取的 WXGF 文件。脚本只检查指定目录的当前层，按修改时间从新到旧排序。
- 只处理用户已经保存或导出的文件。脚本不会登录微信、读取聊天数据库或上传表情。聊天客户端如何处理预览图，取决于该客户端的设置。
- 默认只裁稳定、成对的黑边。深色背景或有意留黑的作品可以选择保留画布。裁边无法复原已丢失的透明通道。
- 对已有 GIF，脚本会检查裁剪区域的逐帧像素、时间戳、帧时长和循环次数。校验失败会保留原图并返回原因。重名输出自动追加序号。

<details>
<summary>进阶用法：直接运行脚本</summary>


在仓库根目录执行。将 `stickers` 替换为本地素材文件夹。

```sh
python scripts/pick.py preview "stickers" --out "work" --page 1
```

打开返回的 `preview` 动图，复制同一次返回的 `index` 路径替换下方的示例路径。

```sh
python scripts/pick.py export "stickers" --index "work/preview-xxxx/selection.json" --pick 2 5 --out "exports"
```

已确定文件时可以跳过预览。

```sh
python scripts/pick.py export "stickers/example.gif" --out "exports"
```

| 选项 | 效果 |
| --- | --- |
| `--crop auto` | 默认逐帧检测固定黑边 |
| `--crop off` | 保留原画布 |
| `--crop 160:160:80:80` | 从左侧和顶部各偏移 80 像素，保留 160 × 160 区域，仅用于已核对尺寸的素材 |

请将预览图、选图清单和导出文件保存在本地，避免提交私人素材。

</details>

## 许可证

[MIT](LICENSE) · WeChat GIF Picker contributors
