"""Build the English presentation, full article and bilingual interactive overviews."""

import csv
import json
import re
from html import escape

from build_article import ART, REPORT, ROOT, export_figures, render_article

SITE = ROOT / "docs/site"
REPO = "https://github.com/odsbaron/markowitz-repro"
ZH = "鲁棒投资组合优化中的均值与协方差不确定性"
BLUE, PLUM = "#303984", "#8b386f"


def rows(name):
    with (ROOT / "evidence" / f"{name}.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def render_page(title, authors, toc, article, english):
    lang = "en" if english else "zh-CN"
    links = "".join(
        f'<a href="#{anchor}"><span>{i:02}</span>{label}</a>'
        for i, (anchor, label) in enumerate(toc, 1)
    )
    heading = (
        f"<h1>{title}</h1>"
        if english
        else f'<h1>{ZH}</h1><p lang="en" class="subtitle">{title}</p>'
    )
    byline = "".join(f"<span>{escape(name)}</span>" for name in authors)
    affiliation = (
        "HSBC Business School, Peking University &nbsp; · &nbsp; Optimization Methods in Finance"
        if english
        else "北京大学汇丰商学院　·　金融优化"
    )

    def nav_labels(zh, en):
        return en if english else zh

    downloads = [
        ("report/Report.pdf", nav_labels("报告 PDF", "Report PDF")),
        ("presentation/Portfolio_Risk.pdf", nav_labels("课堂汇报", "Slides")),
        (
            "presentation/Portfolio_Risk.pptx"
            if english
            else "report/Markowitz-Collection.pdf",
            nav_labels("合订本", "PowerPoint"),
        ),
        (
            REPO
            + (
                "/blob/main/docs/reproduce.md"
                if english
                else "/blob/main/docs/reproduction.md"
            ),
            nav_labels("复现代码", "Reproduction"),
        ),
    ]
    actions = "".join(f'<a href="{url}">{label}</a>' for url, label in downloads)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title if english else ZH} · Markowitz</title>
<meta name="description" content="{title if english else ZH}">
<meta name="author" content="{", ".join(authors)}">
<link rel="icon" href="docs/site/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="docs/site/article.css">
<script src="docs/site/article.js" defer></script>
</head>
<body id="top" class="{lang}">
<a class="skip" href="#content">{nav_labels("跳至正文", "Skip to article")}</a>
<header>
 <div class="masthead">
  <a class="brand" href="index.html">{nav_labels("金融优化", "Financial Optimization")} <i>/</i> MARKOWITZ</a>
  <nav aria-label="Main">
   <a href="{nav_labels("zh", "overview")}.html#abstract">{nav_labels("研究摘要", "Overview")}</a>
   <a href="article.html">{nav_labels("英文全文", "Full article")}</a>
   <a href="{nav_labels("zh", "overview")}.html#materials">{nav_labels("复现资料", "Materials")}</a>
   <a href="{REPO}">GitHub ↗</a>
  </nav>
 </div>
</header>
<main>
 <div class="title">
  {heading}
  <div class="byline">{byline}</div>
  <p class="affiliation">{affiliation}</p>
  <div class="links">{actions}</div>
 </div>
 <div class="layout">
  <aside><nav aria-label="{nav_labels("目录", "Contents")}">
   <strong>{nav_labels("目录", "Contents")}</strong>{links}
  </nav></aside>
  <article id="content">
{article}
  </article>
 </div>
</main>
<footer><a href="{nav_labels("overview", "zh")}.html">{nav_labels("English edition", "Chinese edition")}</a><a href="#top">{nav_labels("返回页首", "Back to top")} ↑</a></footer>
</body>
</html>
"""


def drawdown(data, english):
    """Monthly troughs, preserving gaps in magnitude and time; no smoothing."""
    left, right, top, height = 58, 882, 24, 224

    def xy(i, v):
        return left + i * (right - left) / (len(data) - 1), top + height * v / 60

    def label(x, y, t, anchor="middle", color="#485371", weight=400):
        return f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{t}</text>'

    title = (
        "Worst daily drawdown each month"
        if english
        else "等比例缩仓与重新优化的月内最深回撤"
    )
    desc = (
        "September 2006 to September 2023. Larger losses plot lower. The solid line is proportional scaling and the dashed line covariance protection."
        if english
        else "2006 年 9 月至 2023 年 9 月，按损失幅度向下绘制。紫色代表等比例缩仓，蓝色代表协方差保护。"
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 321" role="img" aria-labelledby="dd-title dd-desc">',
        f'<title id="dd-title">{title}</title>',
        f'<desc id="dd-desc">{desc}</desc>',
        '<rect width="900" height="321" fill="white"/>',
        '<g font-family="Arial, Kaiti SC, STKaiti, KaiTi, serif" font-size="16">',
    ]
    for loss in range(0, 61, 10):
        x, y = xy(0, loss)
        parts.extend(
            [
                f'<path d="M{x} {y}H{right}" stroke="#d3d8e1"/>',
                label(x - 11, y + 5, f"{loss}%", "end"),
            ]
        )
    for i, row in enumerate(data):
        if (i % 24 == 0 and i < len(data) - 15) or i == len(data) - 1:
            x, y = xy(i, 60)
            if i == len(data) - 1:
                x -= 11
            parts.append(label(x, y + 27, row["month"][:4]))
    for col, key, color, dash, name in [
        (0, "scaled_none", PLUM, "none", "Scaled basic" if english else "等比例缩仓"),
        (
            1,
            "cov",
            BLUE,
            "7 3",
            "Covariance only" if english else "重新优化（协方差保护）",
        ),
    ]:
        values = [float(row[key]) for row in data]
        points = " ".join(
            "{:.2f},{:.2f}".format(*xy(i, v)) for i, v in enumerate(values)
        )
        parts.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" stroke-dasharray="{dash}"/>'
        )
        i = values.index(max(values))
        x, y = xy(i, values[i])
        dy = 18
        parts.extend(
            [
                f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.5" fill="{color}"/>',
                f'<path d="M{x:.2f} {y:.2f}l15 {dy}h9" fill="none" stroke="{color}"/>',
                label(
                    x + 28,
                    y + dy + 5,
                    f"{data[i]['month']} · {values[i]:.2f}%",
                    "start",
                    color,
                    700,
                ),
            ]
        )
        x = 242 + col * 200
        parts.extend(
            [
                f'<path d="M{x} 305h39" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>',
                label(x + 48, 310, name, "start", color, 700),
            ]
        )
    return "\n".join(parts + ["</g></svg>"])


def comparison(english):
    strategies = {
        "Equal weight": ("Equal weight", "等权"),
        "Basic Markowitz": ("Basic", "基础组合"),
        "Weight-limited": ("Weight limit", "权重受限"),
        "Leverage-limited": ("Leverage limit", "杠杆受限"),
        "Turnover-limited": ("Turnover limit", "换手受限"),
        "Robust": ("Joint protection", "联合保护"),
        "Markowitz++": ("Markowitz++", "Markowitz++"),
        "Tuned Markowitz++": ("Annual replay", "年度参数回放"),
    }
    labels = {k: v[0 if english else 1] for k, v in strategies.items()}
    stats = {
        "Return": "收益率",
        "Volatility": "波动率",
        "Sharpe": "夏普比率",
        "Turnover": "换手",
        "Leverage": "最大杠杆",
        "Drawdown": "最大回撤",
    }
    if english:
        stats = {k: ("Peak leverage" if k == "Leverage" else k) for k in stats}
    rep = rows("replication")
    result = []
    for row in rep:
        if row["display_match"] == "True":
            continue
        m = row["metric"]
        pct = row["unit"] == "%"
        unit = (
            "%"
            if pct
            else (("×" if english else " 倍") if m in ("Leverage", "Turnover") else "")
        )

        def value(n, row=row):
            return float(row[n])

        digits = 2 if m == "Sharpe" else 1
        result.append(
            f"<tr><td>{labels[row['strategy']]}</td><td>{stats[m]}</td>"
            f"<td>{value('paper'):.{digits}f}{unit}</td><td>{value('local'):.3f}{unit}</td>"
            f"<td>{value('delta'):+.3f}</td></tr>"
        )
    if len(result) != 9:
        raise ValueError(
            "Update the discussion of the original table before publishing"
        )
    return "\n".join(result)


def cost_series():
    result = {}
    for r in rows("windows"):
        if r["arm"] not in ("both", "cov") or float(r["eta"]) != 0.02:
            continue
        if float(r["percentile"]) != (20 if r["arm"] == "both" else 0):
            continue
        key = r["length"] + "-" + r["seed"]
        result.setdefault(key, {})[r["arm"]] = [float(r[k]) for k in ("under", "over")]
    if len(result) != 30 or not all(len(pair) == 2 for pair in result.values()):
        raise ValueError("Incomplete paired windows")
    return result


def overview(english):
    months = rows("drawdown")
    (ART / ("monthly.svg" if english else "monthly-zh.svg")).write_text(
        drawdown(months, english)
    )
    values = {r["arm"]: r for r in rows("scaling") if r["seed"] == "1"}
    lines = []
    for arm, label in [
        ("scaled_none", "基础组合缩仓"),
        ("cov", "协方差保护"),
        ("scaled_mean", "均值组合缩仓"),
        ("both", "联合保护"),
    ]:
        if english:
            label = {
                "scaled_none": "Scaled basic",
                "cov": "Covariance only",
                "scaled_mean": "Scaled mean only",
                "both": "Joint protection",
            }[arm]
        r = values[arm]
        lines.append(
            f'<tr data-arm="{arm}"><td>{label}</td>'
            + "".join(
                f"<td>{float(r[key]):.{digits}f}{suffix}</td>"
                for key, digits, suffix in (
                    ("vol_pct", 2, "%"),
                    ("dd_pct", 2, "%"),
                    ("mae_pp", 3, ""),
                    ("exceed_pct", 2, "%"),
                )
            )
            + "</tr>"
        )
    data = {
        "costs": cost_series(),
        "months": [
            [r["month"], float(r["scaled_none"]), float(r["cov"])] for r in months
        ],
    }
    body = (
        (SITE / ("overview.inc" if english else "overview-zh.inc"))
        .read_text()
        .replace("@SCALING@", "\n".join(lines))
        .replace("@GAPS@", comparison(english))
    )
    body += f'\n<script type="application/json" id="observations">{json.dumps(data, separators=(",", ":"))}</script>'

    # On narrow screens expose each metric above the value in the same cell.
    def mobile_labels(match):
        table = match[0]
        names = re.findall(r"<th>([^<]+)</th>", table)
        short = {
            "Max drawdown": "Max DD",
            "Above target": "Above 10%",
            "Replication": "Local",
            "Difference": "Change",
            "Published": "Paper",
        }
        row_count = table.count("<tr") - 1
        if not names or table.count("<td>") != len(names) * row_count:
            raise ValueError("Unexpected overview table dimensions")
        labels = iter([short.get(label, label) for label in names] * row_count)

        def annotate(m):
            label = next(labels)
            return (
                "<td>"
                if label in ("Portfolio", "策略")
                else f'<td data-label="{label}">'
            )

        return re.sub(r"<td>", annotate, table)

    body = re.sub(r"<table .*?</table>", mobile_labels, body, flags=re.DOTALL)
    sections = re.findall(
        r'<section id="([\w-]+)">\s*<h2><span>\d+</span>(.*?)</h2>', body
    )
    if len(sections) != 5:
        raise ValueError("Invalid contents")
    return sections, body


def main():
    source = (REPORT / "Report.tex").read_text()
    title = re.search(r"\\newcommand\{\\papername\}\{([^}]+)\}", source)[1]
    authors = re.findall(r"(\w+)\\enspace\(\d+\)", source)
    if len(authors) != 3:
        raise ValueError("Check byline")
    toc, article = render_article(source)
    export_figures()
    (ROOT / "article.html").write_text(render_page(title, authors, toc, article, True))
    for english, name in [(True, "overview.html"), (False, "zh.html")]:
        toc, article = overview(english)
        (ROOT / name).write_text(render_page(title, authors, toc, article, english))

    import build_deck

    build_deck.main()


if __name__ == "__main__":
    main()
