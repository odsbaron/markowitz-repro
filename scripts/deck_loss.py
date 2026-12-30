"""Static SVGs for slides 15 and 16. deck-loss.js updates their marked elements."""

NAVY, SLATE, GRID = "#0b163b", "#485570", "#c6d1e6"
BLUE, PLUM = "#143dff", "#a32874"
LEFT, RIGHT, BASE = 64, 800, 278


def _crossing(pair):
    uc, oc = pair["cov"]
    uj, oj = pair["both"]
    return (uc - uj) / (oj - oc)


def _start(name, description, heading):
    return [
        (
            f'<svg id="{name}-chart" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 350" '
            f'width="100%" role="img" aria-label="{description}" font-family="Arial, sans-serif" '
            f'font-size="20" fill="{SLATE}" text-anchor="middle">'
        ),
        '<rect width="820" height="350" fill="white"/>',
        f'<text x="4" y="26" text-anchor="start" fill="{NAVY}" font-weight="bold">{heading}</text>',
    ]


def _grid(y, label):
    return (
        f'<path d="M{LEFT} {y}H{RIGHT}" stroke="{GRID}"/>'
        f'<text x="{LEFT - 12}" y="{y + 7}" text-anchor="end">{label}</text>'
    )


def _axis(label):
    return (
        f'<path d="M{LEFT} 50V{BASE}H{RIGHT}" stroke="{NAVY}" stroke-width="1.5" fill="none"/>'
        f'<text x="{(LEFT + RIGHT) / 2}" y="341" fill="{NAVY}" font-size="21">{label}</text>'
    )


def loss(d):
    """Plot U + λO for the two fixed seed-1 paths, with the marker at λ = 2."""
    pair = d["windows"]["252-1"]
    crossing = _crossing(pair)
    dx, dy = (RIGHT - LEFT) / 4, 124
    origin = BASE + 1.5 * dy

    def y(arm, cost):
        under, over = pair[arm]
        return origin - dy * (under + cost * over)

    parts = _start(
        "loss",
        f"At seed 1, joint protection has lower loss below λ = {crossing:.3f}. "
        "Covariance alone has lower loss above it.",
        "Weighted loss (pp)",
    )
    parts += [
        f'<path d="M336 19h42" stroke="{BLUE}" stroke-width="4"/>',
        f'<text x="389" y="26" text-anchor="start" fill="{BLUE}">Covariance only</text>',
        f'<path data-from="2" d="M590 19h42" stroke="{PLUM}" stroke-width="4" stroke-dasharray="10 6"/>',
        f'<text data-from="2" x="643" y="26" text-anchor="start" fill="{PLUM}">Joint protection</text>',
    ]
    for tick in (1.5, 2.0, 2.5, 3.0):
        parts.append(_grid(origin - tick * dy, tick))
    parts.append(_axis("Relative cost of excess risk (λ)"))
    for i in range(9):
        x = LEFT + dx * i / 2
        parts.append(
            f'<path d="M{x} {BASE}v6" stroke="{NAVY}"/>'
            f'<text x="{x}" y="307">{i / 2:g}</text>'
        )
    cx, cy = LEFT + crossing * dx, y("cov", crossing)
    parts += [
        (
            f'<path class="trace" pathLength="1" d="M{LEFT} {y("cov", 0):.3f}L{RIGHT} {y("cov", 4):.3f}" '
            f'stroke="{BLUE}" stroke-width="4" fill="none"/>'
        ),
        (
            f'<g data-from="2" class="wipe" style="--delay:0.12s"><path d="M{LEFT} {y("both", 0):.3f}L{RIGHT} {y("both", 4):.3f}" '
            f'stroke="{PLUM}" stroke-width="4" stroke-dasharray="12 7" fill="none"/></g>'
        ),
        '<g data-from="4" class="appear" style="--delay:0.08s">',
        (
            f'<g id="loss-marker" transform="translate({LEFT + 2 * dx} 0)" '
            f'data-left="{LEFT}" data-dx="{dx}" data-origin="{origin}" data-dy="{dy}">'
        ),
        f'<path d="M0 50V{BASE}" stroke="{SLATE}" stroke-width="2" stroke-dasharray="4 5"/>',
        f'<circle cy="{y("cov", 2):.3f}" r="7.5" stroke="{BLUE}" stroke-width="3" fill="white"/>',
        f'<circle cy="{y("both", 2):.3f}" r="4.5" stroke="white" stroke-width="1.5" fill="{PLUM}"/>',
        "</g></g>",
        f'<g data-from="3" class="appear" style="--delay:0.08s" fill="{NAVY}">',
        f'<path d="M{cx:.3f} {cy:.3f}l-40 -54h-20" fill="none" stroke="{NAVY}" stroke-width="1.5"/>',
        f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="6" stroke="white" stroke-width="2"/>',
        (
            f'<text x="{cx - 68:.3f}" y="{cy - 47:.3f}" text-anchor="end" font-size="24" font-weight="bold" '
            f'paint-order="stroke" stroke="white" stroke-width="6">λ* = {crossing:.3f}</text>'
        ),
        "</g></svg>",
    ]
    return "\n".join(parts)


def seeds(d):
    """Keep a common zero-to-six scale across all three window lengths."""
    dy = 38
    step = (RIGHT - LEFT) / 10
    parts = _start(
        "seed",
        "Break-even costs by forecast seed for 252 returns, compared with λ = 2.",
        "Break-even cost (λ*)",
    )
    for x, color, name in [
        (325, BLUE, "Covariance only wins"),
        (594, PLUM, "Joint protection wins"),
    ]:
        parts.append(
            f'<rect x="{x}" y="10" width="17" height="17" fill="{color}"/>'
            f'<text x="{x + 26}" y="26" text-anchor="start" fill="{color}">{name}</text>'
        )
    for tick in (1, 3, 4, 5, 6):
        parts.append(_grid(BASE - tick * dy, tick))
    parts += [
        _axis("Forecast seed"),
        f'<text x="{LEFT - 12}" y="{BASE + 7}" text-anchor="end">0</text>',
        f'<path d="M{LEFT} {BASE - 2 * dy}H{RIGHT}" stroke="{NAVY}" stroke-width="2" stroke-dasharray="7 5"/>',
        f'<text x="{LEFT - 7}" y="{BASE - 2 * dy + 7}" text-anchor="end" font-weight="bold" fill="{NAVY}">λ = 2</text>',
        f'<g id="seed-bars" data-base="{BASE}" data-dy="{dy}">',
    ]
    for seed in range(1, 11):
        crossing = _crossing(d["windows"][f"252-{seed}"])
        color = PLUM if crossing > 2 else BLUE
        x, height = LEFT + (seed - 0.5) * step, crossing * dy
        top = BASE - height
        label_y = min(top, BASE - 2 * dy) - 9
        parts.append(
            f'<g data-from="{1 if seed == 1 else 2}" data-seed="{seed}" fill="{color}">'
            f'<rect class="bar-y" style="--delay:{seed * 0.04:.2f}s" x="{x - 22:.2f}" '
            f'y="{top:.3f}" width="44" height="{height:.3f}"/>'
            f'<text class="appear" style="--delay:{0.35 + seed * 0.04:.2f}s" '
            f'x="{x:.2f}" y="{label_y:.3f}" font-weight="bold" paint-order="stroke" '
            f'stroke="white" stroke-width="5">{crossing:.3f}</text>'
            f'<text x="{x:.2f}" y="307" fill="{SLATE}">{seed}</text></g>'
        )
    return "\n".join([*parts, "</g></svg>"])
