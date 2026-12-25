# 微信表情包导出助手 · WeChat GIF Picker

在 **Codex** 或 **腾讯 WorkBuddy** 里预览电脑上保存的微信表情，按编号导出完整 GIF，自动裁掉固定黑边。

![微信表情包导出助手，1 号是奶龙，2 号是点赞的猫咪](assets/cover.jpg)

## 使用示例

想找一张点赞的猫咪，记不清文件名？把表情所在的文件夹告诉助手。

> 用微信表情包导出助手，给我看看桌面「微信表情」文件夹里的动图。

助手会发来一张带编号的动图预览。如果点赞的猫咪是 2 号，就这样回复。

> 把 2 号存成 GIF，放到桌面。

预览只播放开头约 3 秒，**导出时会保留整段动画**。原文件不会被修改。

| 想做什么 | 直接说 |
| --- | --- |
| 继续找 | 下一页。 |
| 一次导出多张 | 把 1 号和 2 号都存到桌面的「常用表情」里。 |
| 保留原画布 | 导出 2 号，保留黑边。 |
| 已经有选好的 GIF | 帮我把这张 GIF 的黑边裁掉，另存一份。 |

## 安装

这个 Skill 用 **Python 3.9+** 和 **FFmpeg** 处理动图。下面的安装提示会让助手一起检查这两个工具，无需额外配置 API 密钥。

### Codex

复制下面这段话发给 Codex。

```text
请把这个 Skill 安装到我的个人技能目录，并按 SKILL.md 检查运行环境。
https://github.com/pjcoding/wechat-gif-picker
```

### 腾讯 WorkBuddy

如果你还没有本地技能包，先把下面这段话发给 WorkBuddy。

```text
请把这个仓库打包成可导入 WorkBuddy 的本地技能包，放到桌面。
把 SKILL.md 和 scripts 放在包的根目录，并按 SKILL.md 检查运行环境。
https://github.com/pjcoding/wechat-gif-picker
```

在桌面端打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，选中桌面上的技能包。

装好后，新开一个能访问表情文件夹的对话，试试上面的例子。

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
