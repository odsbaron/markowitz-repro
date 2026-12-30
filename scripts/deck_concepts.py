"""Inline vector demonstrations for slides 3–8. Each starts in its final state."""

INK, BLUE, PLUM, RULE, SLATE = "#0b163b", "#143dff", "#a32874", "#b8c6e2", "#485570"
STYLE = """<style>
@keyframes mcTrace{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes mcReveal{from{opacity:0}to{opacity:1}}
@keyframes mcTangent{from{transform:translate(-264px,27px)}to{transform:none}}
@keyframes mcScale{from{transform:scaleX(2)}to{transform:none}}
.running .mc-trace{stroke-dasharray:1;animation:mcTrace var(--mc-time,.95s) ease both}
.running .mc-reveal{animation:mcReveal .38s ease both}
.running .mc-tangent{animation:mcTangent 1.25s ease-in-out both}
.running .mc-scale{transform-origin:124px 0;animation:mcScale 1.18s ease-in-out both}
.running .mc-trace,.running .mc-reveal{animation-delay:var(--mc-delay,0s)}
</style>"""


def _svg(title, content, style=""):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 350" role="img" '
        f'aria-label="{title}" fill="{INK}" text-anchor="middle" font-size="24" '
        'font-family="Helvetica Neue, Arial, sans-serif">'
        f'<title>{title}</title>{style}<rect width="820" height="350" fill="white"/>{content}</svg>'
    )


def _geometry():
    # Normalized contact (4/5, -3/5) gives tangent slope 3/4 in screen coordinates.
    return _svg(
        "A line of equal expected return reaches the risk ellipse at the optimal weights.",
        f"""
<ellipse cx="310" cy="175" rx="240" ry="135" fill="{BLUE}" fill-opacity=".055" stroke="{BLUE}" stroke-width="3"/>
<path d="M20 175H597 M310 335V15" stroke="{RULE}" stroke-width="2"/>
<g font-family="Georgia,serif" font-size="26" font-style="italic">
  <text x="581" y="205">w₁</text><text x="280" y="32">w₂</text>
</g>
<text x="202" y="230" fill="{SLATE}">Feasible weights</text>
<path data-from="2" class="mc-tangent" d="M400 17.5L792 311.5" stroke="{PLUM}" stroke-width="4"/>
<text data-from="2" transform="translate(678 201) rotate(36.8699)" fill="{PLUM}">Equal return</text>
<path data-from="4" class="mc-trace" pathLength="1" d="M310 175L502 94" stroke="{BLUE}" stroke-width="5"/>
<circle cx="310" cy="175" r="5" fill="{INK}"/>
<g data-from="3" class="mc-reveal" style="--mc-delay:1.13s" font-weight="600">
  <circle cx="502" cy="94" r="10" stroke="white" stroke-width="3" fill="{BLUE}"/>
  <text x="528" y="74" fill="{BLUE}" text-anchor="start">Optimal weights</text>

</g>""",
        STYLE,
    )


def _errors():
    gauges = []
    for index, y, label, end, color in [
        ("₁", 103, "Long stock 1", 476, BLUE),
        ("₂", 259, "Short stock 2", 776, PLUM),
    ]:
        gauges.append(f"""
<g data-from="{1 if end == 476 else 2}" transform="translate(0 {y})">
  <text x="626" y="-38" font-weight="600" fill="{color}">{label}</text>
  <path d="M476 0H776 M476 -8V8 M626 -8V8 M776 -8V8" stroke="{RULE}" stroke-width="3"/>
  <path class="mc-trace" pathLength="1" d="M626 0H{end}" stroke="{color}" stroke-width="6"/>
  <circle class="mc-reveal" style="--mc-delay:.84s" cx="{end}" r="9" fill="{color}"/>
  <g font-family="Georgia,serif" font-size="26">
    <text x="476" y="40" fill="{color if end == 476 else SLATE}">−ρ{index}</text>
    <text x="626" y="40" fill="{SLATE}">0</text>
    <text x="776" y="40" fill="{color if end == 776 else SLATE}">+ρ{index}</text>
  </g>
</g>""")
    return _svg(
        "The worst error is negative for the long and positive for the short.",
        f"""
<rect x="58" y="71" width="284" height="214" fill="{BLUE}" fill-opacity=".05" stroke="{BLUE}" stroke-width="3"/>
<path d="M20 178H366 M200 323V31" stroke="{RULE}" stroke-width="2"/>
<g font-family="Georgia,serif" font-size="26" font-style="italic">
  <text x="386" y="186">δ₁</text><text x="224" y="39">δ₂</text>
</g>
<path data-from="3" class="mc-trace" pathLength="1" d="M200 178L58 71" stroke="{PLUM}" stroke-width="4"/>
<circle cx="200" cy="178" r="5"/>
<g data-from="3" class="mc-reveal" style="--mc-delay:.84s" fill="{PLUM}">
  <circle cx="58" cy="71" r="10"/><text x="112" y="46" font-weight="600">Worst case</text>
</g>"""
        + "".join(gauges),
    )


def _outer_product():
    cells = []
    for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        color = BLUE if i == j else PLUM
        term = ("s₁²" if i == 0 else "s₂²") if i == j else "−s₁s₂"
        cells.append(f"""
<g data-from="3" class="mc-reveal" style="--mc-delay:{0.55 + 0.3 * (2 * i + j):.2f}s" fill="{color}">
  <rect x="{533 + 130 * j}" y="{90 + 96 * i}" width="126" height="92" fill-opacity=".085"/>
  <text x="{596 + 130 * j}" y="{146 + 96 * i}">{term}</text>
</g>""")
    return _svg(
        "Multiplying the signed volatility vector by its transpose gives a rank-one positive semidefinite matrix.",
        f"""
<g font-weight="600">
  <text x="104" y="51">Signed volatility</text>
  <text data-from="2" x="351" y="51">Transpose</text>
  <text data-from="3" x="660" y="51">Rank-one matrix</text>
</g>
<text x="15" y="144" text-anchor="start" fill="{SLATE}">Long</text>
<text x="15" y="240" text-anchor="start" fill="{SLATE}">Short</text>
<g font-family="Georgia,serif" font-size="33">
  <path d="M116 88H99V280H116 M172 88H189V280H172" stroke="{INK}" stroke-width="3" fill="none"/>
  <text x="144" y="146" fill="{BLUE}">+s₁</text><text x="144" y="242" fill="{PLUM}">−s₂</text>
  <text data-from="2" x="223" y="195">×</text>
  <g data-from="2" class="mc-reveal" style="--mc-delay:.1s">
    <path d="M276 138H259V230H276 M427 138H444V230H427" stroke="{INK}" stroke-width="3" fill="none"/>
    <text x="308" y="195" fill="{BLUE}">+s₁</text><text x="395" y="195" fill="{PLUM}">−s₂</text>
  </g>
  <text data-from="3" x="480" y="195">=</text>
  <path data-from="3" d="M537 79H520V289H537 M785 79H802V289H785" stroke="{INK}" stroke-width="3" fill="none"/>
{"".join(cells)}
  <g font-style="italic" font-size="27" fill="{SLATE}">
    <text x="144" y="330">v</text><text data-from="2" x="351" y="330">vᵀ</text><text data-from="3" x="661" y="330">vvᵀ</text>
  </g>
</g>""",
    )


def _triangle():
    # 42 units per percentage point. Horizontal 336, vertical 252, hypotenuse 420.
    return _svg(
        "Eight percent nominal risk and six percent uncertainty combine to ten percent stressed risk.",
        f"""
<path data-from="3" class="mc-reveal" style="--mc-delay:1.2s" d="M166 284H502V32Z" fill="{BLUE}" fill-opacity=".055"/>
<path data-from="2" d="M474 284V256H502" stroke="{RULE}" stroke-width="3" fill="none"/>
<g stroke-width="5" stroke-linecap="round" style="--mc-time:.6s">
  <path class="mc-trace" pathLength="1" d="M166 284H502" stroke="{BLUE}"/>
  <path data-from="2" class="mc-trace" pathLength="1" style="--mc-delay:.44s" d="M502 284V32" stroke="{PLUM}"/>
  <path data-from="3" class="mc-trace" pathLength="1" style="--mc-delay:.96s" d="M166 284L502 32" stroke="{INK}"/>
</g>
<g font-weight="600" font-size="25">
  <text x="334" y="327" fill="{BLUE}">8% nominal risk</text>
  <text data-from="2" x="526" y="167" text-anchor="start" fill="{PLUM}">6% uncertainty term</text>
  <text data-from="3" transform="translate(318 137) rotate(-36.8699)" class="mc-reveal" style="--mc-delay:1.14s">10% stressed risk</text>
</g>""",
    )


def _scale():
    return _svg(
        "Halving stock weights of 60 and 40 percent leaves 50 percent cash and halves stressed risk.",
        f"""
<g font-weight="600">
  <text x="404" y="42" fill="{SLATE}">Portfolio weights</text>
  <text x="753" y="42" fill="{SLATE}">Risk</text>
  <text x="60" y="114">Original</text><text data-from="2" x="60" y="264">Scaled</text>
  <text x="753" y="114">20%</text>
</g>
<rect x="124" y="67" width="336" height="78" fill="{BLUE}"/>
<rect x="460" y="67" width="224" height="78" fill="{PLUM}"/>
<text x="292" y="114" fill="white" font-weight="600">A 60%</text>
<text x="572" y="114" fill="white" font-weight="600">B 40%</text>
<path data-from="2" d="M124 145V217 M460 145L292 217 M684 145L404 217" stroke="{RULE}" stroke-width="2" stroke-dasharray="6 5"/>
<rect data-from="3" x="404" y="217" width="280" height="78" fill="{RULE}" fill-opacity=".5"/>
<g data-from="2" class="mc-scale">
  <rect x="124" y="217" width="168" height="78" fill="{BLUE}"/>
  <rect x="292" y="217" width="112" height="78" fill="{PLUM}"/>
</g>
<g data-from="3" class="mc-reveal" style="--mc-delay:1s" font-weight="600">
  <text x="208" y="264" fill="white">A 30%</text><text x="348" y="264" fill="white">B 20%</text>
  <text x="544" y="264">Cash 50%</text><text x="753" y="264">10%</text>
</g>""",
    )


def _timeline():
    points = []
    for j in range(1, 6):
        points.append(f"""
<circle cx="{410 - 74 * j}" cy="172" r="7" fill="{BLUE}"/>
<g data-from="2" class="mc-reveal" style="--mc-delay:{0.26 * j:.2f}s" fill="{PLUM}">
  <circle cx="{410 + 74 * j}" cy="172" r="8"/>
  <text x="{410 + 74 * j}" y="223" font-family="Georgia,serif">t + {j}</text>
</g>""")
    return _svg(
        "Covariance uses prices through the trading close. The synthetic forecast uses the next five returns.",
        f"""
<path d="M40 172H410" stroke="{BLUE}" stroke-width="4"/>
<path d="M410 172H780" stroke="{RULE}" stroke-width="2"/>
<path data-from="2" class="mc-trace" style="--mc-time:1.5s" pathLength="1" d="M410 172H780" stroke="{PLUM}" stroke-width="4"/>
<path d="M410 62V305" stroke="{INK}" stroke-width="2"/>
<circle cx="410" cy="172" r="10"/>
<g font-weight="600">
  <text x="410" y="42">Trade at close</text>
  <text x="207" y="113" fill="{BLUE}">Covariance estimate</text>
  <text data-from="2" x="614" y="113" fill="{PLUM}">Synthetic forecast</text>
</g>
<text x="389" y="222" font-family="Georgia,serif" font-style="italic" font-size="28">t</text>
{"".join(points)}
<g fill="{SLATE}">
  <text x="207" y="285">125-row half-life</text>
  <text data-from="2" class="mc-reveal" style="--mc-delay:1.35s" x="614" y="285">Five future returns</text>
</g>""",
    )


def diagram(n: int) -> str:
    """Return a standalone SVG. Slide 3 supplies the shared, namespaced keyframes."""
    return {
        3: _geometry,
        4: _errors,
        5: _outer_product,
        6: _triangle,
        7: _scale,
        8: _timeline,
    }[n]()
