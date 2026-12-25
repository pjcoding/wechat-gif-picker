# 微信表情包导出助手 · WeChat GIF Picker

**在对话里挑表情，按编号导出完整 GIF，自动裁掉固定黑边。**

一个给 AI 智能体用的本地表情选图工具。支持微信表情和普通 GIF，也能把 FFmpeg 可直接读取的 **WXGF** 转成 GIF。

![微信表情包导出助手，1 号是奶龙，2 号是点赞的猫咪](assets/cover.jpg)

## 使用示例

记不清表情的文件名？把文件夹告诉助手。

> 帮我预览桌面「微信表情」文件夹里的动图。

助手会生成一张带编号的动图预览。比如 1 号是奶龙，2 号是点赞的猫咪。想两张都留下，就这样回复。

> 把 1 号和 2 号存成 GIF，放到桌面。

如果刚在对话里选中了那张奶龙，这句话就够了。

> 帮我导出刚刚的奶龙 GIF。

预览只播放开头约 3 秒，**导出会保留整段动画**。原文件不会被修改。

| 想做什么 | 直接说 |
| --- | --- |
| 继续找 | 下一页。 |
| 转换格式 | 把这个 WXGF 文件转成 GIF。 |
| 去掉黑边 | 帮我把这张 GIF 的黑边裁掉，另存一份。 |
| 保留原画布 | 导出 2 号，保留黑边。 |

## 哪些智能体可以用？

只要智能体能读写你指定的本地文件、运行 **Python 3.9+** 和 **FFmpeg**，就可以调用这个工具。无需额外配置 API 密钥。

下方提供 **Codex、Claude Code、OpenCode、腾讯 WorkBuddy** 的安装说明。其他智能体也可以直接运行脚本。

## 安装

把下面这段话发给能访问 GitHub 和本机文件的智能体。

```text
请帮我安装「微信表情包导出助手」并检查 Python 和 FFmpeg 能否使用。
https://github.com/pjcoding/wechat-gif-picker
如果需要手动导入，请把它做成本地技能包放到桌面，告诉我从哪里导入。
```

装好后，新开一个能访问表情文件夹的对话，试试上面的例子。

<details>
<summary>各平台的安装位置和导入方式</summary>

手动安装时，将包含 `SKILL.md` 和 `scripts/` 的整个文件夹命名为 `wechat-gif-picker`。`~` 表示当前用户的主目录。

| 智能体 | 个人技能目录或导入入口 |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/wechat-gif-picker/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/wechat-gif-picker/` |
| [OpenCode](https://opencode.ai/docs/skills/) | `~/.config/opencode/skills/wechat-gif-picker/` |
| [腾讯 WorkBuddy](https://wb.tencentbuddy.com/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | 桌面端打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，选择本地技能包。包的根目录应包含 `SKILL.md` 和 `scripts/`。 |

其他支持 [Agent Skills](https://agentskills.io/specification) 的工具可以按各自的规则导入。如果没有技能安装入口，也可以把仓库放在本地，请智能体阅读 [SKILL.md](SKILL.md)，按里面的步骤运行脚本。

</details>

## 常见问题

**能直接从微信聊天记录里找表情吗？**

不能。请先把表情保存到电脑。这个 Skill 只处理你指定的本地 GIF 和 FFmpeg 能直接读取的 WXGF 文件。脚本不会上传表情，聊天中的预览图由你使用的客户端处理。

**为什么有些表情没出现在预览里？**

每页最多 8 张，按修改时间从新到旧排列。子文件夹里的表情需要单独预览。

**为什么有些黑边会保留？**

助手只自动裁掉整段动画中位置固定、成对出现的黑边。裁剪无法恢复已经丢失的透明背景。

<details>
<summary>命令行用法</summary>

在仓库根目录运行以下命令。需要 Python 3.9+ 和 FFmpeg。将 `stickers` 换成素材目录。

```sh
python scripts/pick.py preview "stickers" --out "work" --page 1
```

打开返回的 `preview` 查看编号。将下面的 `work/preview-xxxx/selection.json` 替换为同一次返回的 `index` 路径，再导出选中的动图。

```sh
python scripts/pick.py export "stickers" --index "work/preview-xxxx/selection.json" --pick 1 2 --out "exports"
```

导出单个文件时可跳过预览。

```sh
python scripts/pick.py export "stickers/example.gif" --out "exports"
```

| 导出选项 | 效果 |
| --- | --- |
| `--crop auto` | 默认逐帧检测固定黑边 |
| `--crop off` | 保留原画布 |
| `--crop 160:160:80:80` | 从左侧和顶部各偏移 80 像素，保留 160 × 160 区域，仅用于已核对尺寸的素材 |

裁剪已有 GIF 时，脚本会校验保留区域的逐帧像素、时间戳、帧时长和循环次数。重名输出自动追加序号。预览图和选图清单可能包含私人素材及文件名，请勿提交到公开仓库。

</details>

## 许可证

[MIT](LICENSE) · WeChat GIF Picker contributors
