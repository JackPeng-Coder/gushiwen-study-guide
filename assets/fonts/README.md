# 排版字体

本项目的 PDF 使用以下两款开源字体（均为 SIL Open Font License 1.1）：

| 用途 | 字体 | 文件 | 来源 |
|---|---|---|---|
| 原文、标题 | 思源宋体 CN | `SourceHanSerifCN-Regular.otf`、`SourceHanSerifCN-Bold.otf` | https://github.com/adobe-fonts/source-han-serif |
| 译文、注释 | 霞鹜文楷 | `LXGWWenKai-Regular.ttf` | https://github.com/lxgw/LxgwWenKai |

字体文件较大，不纳入 Git 仓库。运行：

```powershell
python tools/download_fonts.py
```

即可下载到本目录。

- 思源宋体：Copyright 2014-2021 Adobe，SIL Open Font License 1.1。
- 霞鹜文楷：Copyright 2021 LXGW，SIL Open Font License 1.1。

PDF 中仅嵌入实际使用的字形子集，字体本身不随仓库分发。
