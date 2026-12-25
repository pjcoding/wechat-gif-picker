# WeChat GIF Picker

在聊天里预览本地微信表情，按编号选出想要的动图，导出 GIF 时自动检测固定黑边。

> **你**　给我看看这个文件夹里的表情。
>
> **助手**　展示一张带编号的动图预览，每页最多 8 张。
>
> **你**　只导出第 2 和第 5 张，去掉黑边。
>
> **助手**　返回两张完整的 GIF，并说明哪些裁掉了黑边。

预览只播放开头约 3 秒。导出时使用原始文件，保留完整动画。即使文件夹里后来增加了新图，编号也和当时的预览一致。如果选中的文件被修改或改名，脚本会提示重新预览。

## 安装

需要 Python 3.9 或更高版本以及 FFmpeg。脚本只使用 Python 标准库，无需配置 API 密钥。使用 `ffmpeg -version` 检查命令是否可用，也可以将 `FFMPEG` 环境变量设为可执行文件路径。

1. 在 GitHub 选择 **Code → Download ZIP** 并解压，或使用 Git 克隆本仓库。
2. 将包含 [SKILL.md](SKILL.md) 的文件夹命名为 `wechat-gif-picker`，放入客户端的 Skills 目录。以 Codex 的用户级目录为例，文件路径应为 `~/.agents/skills/wechat-gif-picker/SKILL.md`。
3. 重新加载技能或开启新会话。输入 `用 $wechat-gif-picker 预览我指定的表情文件夹`，再提供本地文件夹路径。也可以直接提供单个 GIF。

## 可处理的素材

- 本地 GIF，以及 FFmpeg 可以直接读取的 WXGF 文件。脚本只检查指定目录的当前层，按修改时间从新到旧排序。
- 只处理用户已经保存或导出的文件。脚本不会登录微信、读取聊天数据库或上传表情。聊天客户端如何处理预览图，取决于该客户端的设置。
- 默认只裁稳定、成对的黑边。深色背景或有意留黑的作品可以选择保留画布。裁边无法复原已丢失的透明通道。
- 对已有 GIF，脚本会检查裁剪区域的逐帧像素、时间戳、帧时长和循环次数。校验失败会保留原图并返回原因。重名输出自动追加序号。

## 直接运行脚本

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

## 许可证

[MIT](LICENSE) · WeChat GIF Picker contributors
