# Paper to WeChat · 把论文讲给圈外的朋友听

> 从家门口往东走五十米，再往回走二十米。现在你在哪儿？
>
> 换一道题。你在家门口以东三十米。现在你在哪儿？
>
> 第二道题，答案都写在题里了。可要弄清一个神经网络是怎么算出位置的，这道题还真有用。

这几句来自[一篇关于路径积分的示范稿](examples/article.md)。论文里有个对照实验，研究者把位置直接告诉网络，看看它还会学出什么。把这个实验挪到开头，读者自己做一遍题，就知道两种任务差在哪儿了。

**paper-to-wechat** 是一个写中文科普公众号文章的 Agent Skill。给它一篇论文，它会读图、查方法，挑出值得讲的实验，写成一篇推文。已经有稿子，也可以让它只改读着别扭的地方。

[看完整示范稿](examples/article.md) · [看配图和证据核对单](examples/editor-notes.md) · [看中文改稿示例](references/voice.md)

## 安装

仓库根目录就是技能目录。使用 Codex 时，在终端运行下面两行即可。已有同名目录时，请先检查本地改动。

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/yuling-wu/paper-to-wechat.git "${CODEX_HOME:-$HOME/.codex}/skills/paper-to-wechat"
```

也可以[下载 ZIP](https://github.com/yuling-wu/paper-to-wechat/archive/refs/heads/main.zip)，解压后把含有 `SKILL.md` 的那层文件夹改名为 `paper-to-wechat`，放进所用工具的技能目录。保留 `references` 和 `scripts` 子目录。

## 第一次用

打开新对话，附上 PDF，把下面这句话发给 Codex。

> 用 $paper-to-wechat 把这篇论文写成公众号文章。读者对这个话题有兴趣，但没学过这个专业。把最关键的对照讲透，另给我一份配图建议。

也可以给 DOI、论文链接或准确题名。能否读到全文取决于所用工具和访问权限。如果你要介绍的是某个特定版本，直接附上那份 PDF 最稳妥。

**只想改几段**

> 用 $paper-to-wechat 轻改这篇推文。保留我的开头和说话习惯。哪里一句话塞了好几层意思，就帮我拆开讲。科学上有疑问的地方另外告诉我。

**想讲清一张图**

> 用 $paper-to-wechat 给图 3 写一段读图说明。先说读者该看哪两条线，再讲为什么要这样比。把图注和正文分开。

**准备粘贴到公众号后台**

> 用 $paper-to-wechat 给我 Markdown 净稿和能复制的 HTML。标题、分享摘要、正文分开。图号和核对意见不要混进正文。

## 怎样改得自然一点

有时该多写一句。比如“两个模型的存储容量不同”，读者可能会想，是不是其中一个模型用了更多神经元？先把这点交代了，下一句话就好懂了。

> 两个网络都只给 1,000 个神经元。一个全用位置细胞，另一个拿出 200 个名额给网格细胞。

有时只要换个动词。“对误差的变化情况进行了分析”，写成“看误差怎么变”就够了。要是原句已经很顺，留着。

写完还要对照原文检查。模型算出来的结果，能不能写成动物真的这样做？那条看起来低得多的曲线，画的是平均误差，还是误差的波动？[编辑单里有具体例子](examples/editor-notes.md)。

## 试试排版

写文章不需要安装 Python 包。若要在本地生成预览，在仓库目录下运行以下命令，需要 Python 3.9 或更新版本。

```sh
python3 scripts/render_wechat.py examples/article.md \
  --summary '两道题的答案一样。换了道题重新训练，网络里却少了一种花纹。' \
  -o preview.html
```

用浏览器打开生成的 `preview.html`，分别复制标题、摘要和正文。脚本离线运行，不上传论文，不登录微信，也不群发文章。插图和链接请在公众号后台预览时复核。详见[排版说明](references/layout.md)。

运行排版测试可用 `python3 -m unittest discover -s tests`。

## 写作参考

语言编辑部分参考了 [blader/humanizer](https://github.com/blader/humanizer)、[op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh) 和 [MrGeDiao/shuorenhua](https://github.com/MrGeDiao/shuorenhua)。使用时无需另装这些项目。示范稿根据[公开的 NeurIPS 2025 论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/938fc9c39a6fc95ccf9dedb773363b52-Abstract-Conference.html)重新撰写，其他教学例子附在[改稿指南](references/voice.md)里。
