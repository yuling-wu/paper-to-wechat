#!/usr/bin/env python3
"""Build a standalone WeChat draft from clean, small-subset Markdown. No network calls."""
import argparse
import html
import re
from pathlib import Path
from urllib.parse import urlsplit

TOKEN = re.compile(r'\*\*([^*\n]+?)\*\*|\[([^\]\n]+)\]\((https?://[^\s()]+)\)')
PROSE = 'margin:0 0 20px;font-size:16px;line-height:1.95;letter-spacing:.035em;color:#252f32;text-align:left;overflow-wrap:anywhere;'
TITLE = 'margin:36px 0 16px;padding:0 0 0 12px;border-left:4px solid #247363;font-size:20px;line-height:1.5;color:#164f47;font-weight:bold;'
SMALL = 'margin:24px 0 11px;font-size:17px;line-height:1.65;color:#164f47;font-weight:bold;'
CAPTION = 'margin:4px 0 22px;font-size:14px;line-height:1.75;color:#556b70;overflow-wrap:anywhere;'

EDITOR_MARK = re.compile(
    r"!\[|<!--|[【\[]\s*(?:待补|待核|插图)|:codex-file-citation|\ue200cite"
)
UNSUPPORTED = re.compile(
    r"^(?:# |####|~~~|```|---$|\||[-*+] |\d+\. |"
    r"(?:#{2,3} )?(?:给编辑|编辑备注|核对单|备选标题|配图建议)(?:[：: ]|$))"
)
BLOCKS = (("## ", "h2", TITLE), ("### ", "h3", SMALL), ("> ", "p", CAPTION))


def inline(text):
    """Allow emphasis and HTTP(S) links, escaping all user-supplied HTML."""
    parts = []
    cursor = 0
    for match in TOKEN.finditer(text):
        parts.append(html.escape(text[cursor:match.start()]))
        bold, label, target = match.groups()
        if bold:
            parts.append(
                f'<strong style="color:#154f47;font-weight:bold">{html.escape(bold)}</strong>'
            )
        else:
            url = urlsplit(target)
            if not url.hostname or url.username is not None or url.password is not None:
                raise ValueError("请确认文中的公开链接。")
            parts.append(
                '<a style="color:#146755;text-decoration:underline" '
                f'href="{html.escape(target)}">{html.escape(label)}</a>'
            )
        cursor = match.end()
    parts.append(html.escape(text[cursor:]))
    return "".join(parts)


def check_line(line, number):
    if EDITOR_MARK.search(line) or UNSUPPORTED.match(line):
        raise ValueError(f"第 {number} 行疑似编辑说明、占位符或不支持的格式，请另存或改写。")


def parse(raw):
    """Split the page title from publishable paragraphs."""
    rows = raw.strip().splitlines()
    if not rows or not rows[0].startswith("# ") or not rows[0][2:].strip():
        raise ValueError("首行需要一个以 # 和空格开头的标题。")
    title = rows[0][2:].strip()
    check_line(title, 1)
    chunks, paragraph = [], []

    def emit(tag, style, text):
        chunks.append(f'<{tag} style="{style}">{inline(text)}</{tag}>')

    def flush():
        if paragraph:
            emit("p", PROSE, " ".join(paragraph))
            paragraph.clear()

    for number, line in enumerate(rows[1:], 2):
        line = line.strip()
        if not line:
            flush()
            continue
        check_line(line, number)
        for prefix, tag, style in BLOCKS:
            if line.startswith(prefix):
                flush()
                emit(tag, style, line[len(prefix):].strip())
                break
        else:
            paragraph.append(line)
    flush()
    if not chunks:
        raise ValueError("标题下缺少正文。")
    return title, "\n".join(chunks)


PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@TITLE@@</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eff3f1;color:#203835;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:760px;margin:auto;background:white;padding:42px clamp(22px,6vw,68px) 68px}
header{margin:0 auto 20px;max-width:760px;padding:30px clamp(22px,6vw,68px) 0}
nav{position:sticky;top:0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:#eff3f1f5;padding:12px 0}
h1{font-size:clamp(24px,4vw,31px);line-height:1.5;margin:0 0 14px;letter-spacing:.015em}
#summary{font-size:16px;line-height:1.8;color:#445e59;margin:0 0 10px}
.label{display:block;font-size:12px;letter-spacing:.14em;color:#486660;margin:0 0 8px}
button{font:inherit;font-size:14px;color:#16544c;padding:8px 12px;border:1px solid #9fbbb5;border-radius:6px;background:white;cursor:pointer}
button:first-child{color:white;background:#185b50;border-color:#185b50}
button:hover{box-shadow:0 1px 5px #14382b20}
.helper,#status{font-size:13px;color:#486660;line-height:1.6;margin:0}#status{color:#0b6153;font-weight:600}
@media print{nav,.helper,#status,.label{display:none}body{background:#fff}main,header{padding:0}h2,h3{break-after:avoid}p{orphans:2;widows:2}}
</style></head>
<body><header>
<span class="label">公众号标题</span><h1 id="title">@@TITLE@@</h1>
<span class="label">分享摘要</span><p id="summary">@@SUMMARY@@</p>
<nav><button type="button" data-target="body">复制正文和出处</button><button type="button" data-target="title">复制标题</button><button type="button" data-target="summary">复制摘要</button></nav>
<p id="status" role="status" aria-live="polite"></p>
<p class="helper">正文从下方开始。粘贴到公众号编辑器后，请用手机预览段落、插图和链接。</p>
</header><main><section id="body" style="font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;">@@BODY@@</section></main>
<script>
function selectNodeContents(node) {
  const range = document.createRange();
  range.selectNodeContents(node);
  const selected = window.getSelection();
  selected.removeAllRanges();
  selected.addRange(range);
}
async function copyBlock(id, label) {
  const node=document.getElementById(id);
  const status=document.getElementById('status');
  let done=false;
  try {
    if (id === 'body') {
      const item = new ClipboardItem({
        'text/html': new Blob([node.outerHTML], {type:'text/html'}),
        'text/plain': new Blob([node.innerText], {type:'text/plain'})
      });
      await navigator.clipboard.write([item]);
    } else {
      await navigator.clipboard.writeText(node.innerText);
    }
    done=true;
  } catch (error) {
    selectNodeContents(node);
    try { done=document.execCommand('copy'); } catch (ignored) {}
    if(done) window.getSelection().removeAllRanges();
  }
  status.textContent=done ? '已复制'+label+'。' : '已选中'+label+'，请按 ⌘C 或 Ctrl+C。';
}
for(const btn of document.querySelectorAll('button[data-target]')){
  btn.addEventListener('click',()=>copyBlock(btn.dataset.target,btn.textContent.slice(2)));
}
</script></body></html>"""


def render(raw, summary):
    title, body = parse(raw)
    if not summary.strip() or EDITOR_MARK.search(summary):
        raise ValueError("请提供不含占位符的分享摘要。")
    values = {
        "TITLE": html.escape(title),
        "SUMMARY": html.escape(summary.strip()),
        "BODY": body,
    }
    return re.sub(r"@@(TITLE|SUMMARY|BODY)@@", lambda m: values[m[1]], PAGE)


def main():
    parser = argparse.ArgumentParser(description="将公众号净稿排成独立的 HTML 文件。")
    parser.add_argument("source", type=Path)
    parser.add_argument("--summary", required=True, help="单独的分享摘要")
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".html" or args.output.resolve() == args.source.resolve():
        parser.error("请为预览指定独立的 .html 文件。")
    try:
        page = render(args.source.read_text(encoding="utf-8-sig"), args.summary)
        with args.output.open("x", encoding="utf-8") as out:
            out.write(page)
    except FileExistsError:
        parser.error("预览文件已存在，请选择新的文件名。")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(args.output)


if __name__ == "__main__":
    main()
