"""Build the static profile graphics: hero, session and the app tiles, each in a wide and a phone cut.

Run: python3 scripts/build_profile.py
The contribution graph (assets/grind.svg) is data and comes from update_stats.py.
"""
import math

from kit import (BG, CREAM, DIM, FAINT, GREEN, HOT, INK, NARROW, ORANGE, VIVID, W, Svg, n)

# (role, frames as (col, row) on the Clawd sheet, seconds per frame, extra motion)
CREW = [
    ('BUILD', [(8, 4), (9, 4), (0, 5), (1, 5)], 0.18, ''),
    ('SHIP', [(3, 8), (4, 8)], 0.35, 'bounce'),
    ('COFFEE', [(0, 0), (4, 6), (5, 6), (5, 6), (4, 6), (0, 0)], 0.45, ''),
    ('VIBE', [(3, 5), (4, 5), (5, 5), (6, 5)], 0.22, ''),
    ('HELLO', [(7, 5), (8, 5)], 0.3, ''),
    ('FOCUS', [(0, 0), (6, 4), (6, 4), (6, 4), (1, 0), (0, 0)], 0.4, ''),
    ('REST', [(2, 5)], 1.0, 'breathe'),
]
IDLE = [(0, 0)] * 9 + [(1, 0)]
MOTION = {
    'bounce': '.bounce{animation:bounce .7s ease-in-out infinite}@keyframes bounce{50%{transform:translateY(-7px)}}',
    'breathe': '.breathe{animation:breathe 2.4s ease-in-out infinite}@keyframes breathe{50%{transform:scaleY(.93)}}',
}


def lerp(ramp, t):
    """Colour at position t (0..1) of a ramp of (offset, '#rrggbb')."""
    for (o1, c1), (o2, c2) in zip(ramp, ramp[1:]):
        if t <= o2:
            f = (t - o1) / (o2 - o1)
            a, b = (int(c1[i:i + 2], 16) for i in (1, 3, 5)), (int(c2[i:i + 2], 16) for i in (1, 3, 5))
            return '#' + ''.join(f'{round(x + (y - x) * f):02x}' for x, y in zip(a, b))
    return ramp[-1][1]


def keyframes(name, points, total, prop=lambda v: v):
    """@keyframes from [(seconds, value), ...]."""
    return f'@keyframes {name}{{' + ''.join(f'{t / total * 100:.3f}%{{{prop(v)}}}' for t, v in points) + '}'


# ---------------------------------------------------------------- hero ------
def hero(narrow=False):
    w, height = (NARROW, 420) if narrow else (W, 400)
    s = Svg(w, height, 'PixelCursor. Apps, games and tools, shipped with a crew of seven Clawds: build, ship, coffee, vibe, hello, focus, rest. The pixel hand clicks through the crew.')
    s.still = 30  # everything typed, the hand resting on HELLO
    ground, loop, beat = height - 54, 17.5, 2.5
    centers = [37 + i * 59.3 if narrow else 79 + i * 112 for i in range(7)]
    pill, role_size, role_ls = (56, 11, .6) if narrow else (82, 10.5, 2.2)
    tips = [(cx + (12 if narrow else 22), ground + 21) for cx in centers]  # where the fingertip presses each role

    # ground: dots that light up under a slow drift and under every click
    s.defs.append('<radialGradient id="ring"><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset=".8" stop-color="#ffe3f6" stop-opacity="1"/>'
                  '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
                  '<radialGradient id="soft"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
    s.css.append('.drift{animation:drift 24s ease-in-out infinite alternate}@keyframes drift{from{transform:translate(-80px,330px)}to{transform:translate(900px,60px)}}'
                 f'.rip{{opacity:0;animation:rip {loop}s ease-out infinite}}@keyframes rip{{0%{{opacity:1;transform:scale(.06)}}8%{{opacity:0;transform:scale(1)}}100%{{opacity:0;transform:scale(1)}}}}')
    lights = '<g class="drift"><circle r="210" fill="url(#soft)"/></g>'
    for i, (x, y) in enumerate(tips):
        lights += f'<g transform="translate({x} {y})"><circle class="rip" style="animation-delay:{n(i * beat + 1)}s" r="190" fill="url(#ring)"/></g>'
    back = (s.glow(0, height, w / 2 + 15, 250, '#f050f0', .2) + s.glow(w, 0, w / 2 + 15, 250, '#6e6ec8', .2) + s.glow(w / 2, height + 10, w / 2 + 15, 110, ORANGE, .13)
            + s.dots(r=1.2, base=1, lights=lights) + s.glow(w * .36, 140, w * .48 + 60, 120, BG, .94))

    # the lockup: hand + wordmark, typed once, then a slow shine
    size, x0, base = (48, 106, 130) if narrow else (70, 142, 143)
    adv = 600 * size / 1000 - 1.5
    s.defs.append('<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="900" y2="-260"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
                  '<animateTransform attributeName="gradientTransform" type="translate" values="-1600 0;-1600 0;8200 0" keyTimes="0;.6;1" dur="7s" repeatCount="indefinite"/></linearGradient>')
    word = 'PixelCursor'
    s.css.append(f'.caret{{animation:caret {n(len(word) * .07)}s steps({len(word)},end) .4s backwards}}@keyframes caret{{from{{transform:translateX({n(-len(word) * adv)}px)}}}}'
                 '.blink{animation:blink 1.1s step-end infinite}@keyframes blink{50%{opacity:0}}')
    mark = (f'<g transform="translate({24 if narrow else 36} 80)">{s.hand(64 if narrow else 90)}</g>'
            + s.text(word, x0, base, size, 'x', ls=-1.5, each=lambda i, ch: s.reveal(.4 + i * .07))
            + f'<g class="moving">{s.text(word, x0, base, size, "x", fill="url(#shine)", ls=-1.5)}</g>'
            + f'<g class="caret"><rect class="blink" x="{n(x0 + len(word) * adv + 6)}" y="{n(base - size * .74)}" width="{10 if narrow else 15}" height="{n(size * .76)}" fill="{ORANGE}"/></g>')
    stack = ['REACT · VITE · NODE · PYTHON', 'GODOT · DOCKER · LINUX']
    if narrow:
        first, second = 'apps · games · tools', 'shipped with a crew of clawds'
        words = (s.text('>', 24, 62, 15, 'b', fill=ORANGE) + s.text('whoami', 43, 62, 15, fill=ORANGE)
                 + s.text(first, 24, 188, 19, fill=CREAM, each=lambda i, ch: s.reveal(1.5 + i * .04))
                 + s.text(second, 24, 216, 19, fill=CREAM, each=lambda i, ch: s.reveal(2.3 + i * .04))
                 + s.text(stack[0], 24, 250, 13, 'b', fill=DIM, ls=1.6) + s.text(stack[1], 24, 270, 13, 'b', fill=DIM, ls=1.6))
    else:
        words = (s.text('>', 36, 64, 14, 'b', fill=ORANGE) + s.text('whoami', 54, 64, 14, fill=ORANGE)
                 + s.text('apps · games · tools · shipped with a crew of clawds', 36, 192, 16.5, fill=CREAM, each=lambda i, ch: s.reveal(1.5 + i * .04))
                 + s.text(' · '.join(stack), 36, 218, 10.5, 'b', fill=DIM, ls=2.4))

    # the crew: the hand presses a role, the role lights up, its Clawd hops
    s.css.append(MOTION['bounce'] + MOTION['breathe']
                 + f'.hop{{animation:hop {loop}s ease-out infinite}}@keyframes hop{{0%{{transform:none}}1.3%{{transform:translateY(-10px)}}2.8%{{transform:none}}100%{{transform:none}}}}'
                 '.dash{animation:dash 1.6s linear infinite}@keyframes dash{to{stroke-dashoffset:-20}}'
                 '.rocket{animation:rocket 2.8s ease-in infinite}@keyframes rocket{0%,30%{transform:none;opacity:1}85%{transform:translateY(-62px);opacity:1}100%{transform:translateY(-74px);opacity:0}}')
    crew = [f'<line class="dash" x1="{12 if narrow else 24}" y1="{ground + 3}" x2="{w - (12 if narrow else 24)}" y2="{ground + 3}" stroke="#2b2b3b" stroke-width="2" stroke-dasharray="10 10"/>']
    for i, (role, frames, step, extra) in enumerate(CREW):
        cx, at = centers[i], i * beat + 1
        size_up = 1.5 if narrow else 2
        body = f'<g transform="translate({n(-24 * size_up)} {n(-41 * size_up)})">{s.sprite(role.lower(), frames, step, size_up)}</g>'
        if extra:
            body = f'<g class="{extra}">{body}</g>'
        body = f'<g transform="translate({cx} {ground})">{body}</g>'
        if role == 'SHIP':
            s.uses_sheet = True
            crew.append(f'<g class="rocket"><g transform="translate({n(cx + (18 if narrow else 26))} {ground - (42 if narrow else 54)}) scale({size_up})"><svg width="11" height="25" viewBox="338 384 11 25" overflow="hidden"><use href="#sheet"/></svg></g></g>')
        crew.append(f'<g class="hop" style="animation-delay:{n(at)}s">{body}</g>')
        win = s.window(loop, at, beat)
        crew.append(s.text(role, cx, ground + 27, role_size, 'b', fill=DIM, anchor='middle', ls=role_ls)
                    + f'<g{win}><rect x="{n(cx - pill / 2)}" y="{ground + 11}" width="{pill}" height="24" rx="12" fill="{BG}"/>'
                    f'<rect x="{n(cx - pill / 2 + .5)}" y="{ground + 11.5}" width="{pill - 1}" height="23" rx="11.5" fill="{ORANGE}" fill-opacity=".16" stroke="{ORANGE}" stroke-opacity=".75"/>'
                    + s.text(role, cx, ground + 27, role_size, 'b', fill=HOT, anchor='middle', ls=role_ls) + '</g>')

    # the cursor
    path = [(0, tips[-1])]
    for i, tip in enumerate(tips):
        path += [(i * beat + .9, tip), ((i + 1) * beat, tip)]
    s.css.append(f'.cur{{animation:cur {loop}s ease-in-out infinite}}' + keyframes('cur', path, loop, lambda p: f'transform:translate({p[0]}px,{p[1]}px)')
                 + f'.press{{animation:press {beat}s ease-out infinite}}@keyframes press{{0%,36%{{transform:none}}40%{{transform:scale(.8)}}48%,100%{{transform:none}}}}')
    cursor = f'<g class="cur"><g class="press">{s.hand(28 if narrow else 36)}</g></g>'

    s.add(s.card(back + s.chrome('~/pixelcursor', 'ONLINE · SHIPPING') + words + mark + ''.join(crew) + cursor))
    s.save(f'assets/{"narrow/" if narrow else ""}hero.svg')


# ------------------------------------------------------------- session ------
SCENES = [
    (['a chess app. stockfish in the', 'browser, no account.'], ['analysis · game review', 'puzzles · play'], 'relentchess.pixel-cursor.com'),
    (['a hydration tracker with water', 'that really moves.'], ['quick add · goal calculator', 'streaks · reminders'], 'drinkbro.pixel-cursor.com'),
    (['a game where every level', 'is a real dark pattern.'], ['20 forms · 20 dark patterns', 'say no'], 'iagree.pixel-cursor.com'),
]


def session(narrow=False):
    w, height = (NARROW, 390) if narrow else (W, 270)
    s = Svg(w, height, 'A Claude session, looping through three apps that were built this way: a prompt, a plan, the build, the checks, and a live address. '
                       'RelentChess, DrinkBro and I Have Read and Agree.')
    each, loop = 10, 10 * len(SCENES)
    work, live = 2.9, 8.4  # seconds into a scene: Claude starts working / the app is live
    stay = 14  # how long a line stays on; its scene fades out before that
    s.still = loop + 9  # the first app, shipped
    s.css.append(f'.scene{{opacity:0;animation:scene {loop}s linear infinite}}@keyframes scene{{0%{{opacity:0}}.6%{{opacity:1}}{(each - .5) / loop * 100:.2f}%{{opacity:1}}{(each - .1) / loop * 100:.2f}%{{opacity:0}}100%{{opacity:0}}}}'
                 '.sp{opacity:0;animation:sp .56s step-end infinite}@keyframes sp{0%{opacity:1}25%{opacity:0}100%{opacity:0}}' + MOTION['bounce'])
    # sizes: text, prompt left edge, detail column, build cells, check spacing
    size, left, col, pitch, gap = (16, 24, 112, 14.5, 108) if narrow else (13, 36, 122, 12, 82)
    psize = 17 if narrow else 14
    bar = s.gradient(VIVID, col, 0, col + 20 * pitch, 0)
    star = ''.join(f'<g class="sp" style="animation-delay:{n(i * .14)}s" stroke="{ORANGE}" stroke-linecap="round" fill="none">{shape}</g>' for i, shape in enumerate([
        f'<circle r="1.6" fill="{ORANGE}" stroke="none"/>',
        '<path stroke-width="2" d="M-4 0H4M0-4V4"/>',
        '<path stroke-width="2" d="M-6 0H6M-3-5.2L3 5.2M3-5.2L-3 5.2"/>',
        '<path stroke-width="2.2" d="M-7 0H7M0-7V7M-5-5L5 5M5-5L-5 5"/>']))
    # rows: plan, build, check, deploy, status (baselines)
    ys = (142, 198, 232, 268, 362) if narrow else (114, 140, 166, 192, 234)
    out = []
    for k, (prompt_lines, plan_lines, host) in enumerate(SCENES):
        t0 = k * each
        on = lambda t, length=stay: s.window(loop, t0 + t, length)
        adv = 600 * psize / 1000
        prompts = prompt_lines if narrow else [' '.join(prompt_lines)]
        rows = [s.text('>', left, 76, psize, 'b', fill=ORANGE)]
        begin = .4
        for j, prompt in enumerate(prompts):
            py = 76 + j * 26
            rows.append(s.text(prompt, left + 22, py, psize, fill=CREAM, each=lambda i, ch, b=begin: on(b + i * .042)))
            car = s.uid('c')
            end = begin + len(prompt) * .042
            last = j == len(prompts) - 1
            s.css.append(f'.{car}{{animation:{car} {loop}s linear infinite;animation-delay:{t0}s}}@keyframes {car}{{0%{{transform:none}}{begin / loop * 100:.3f}%{{transform:none;animation-timing-function:steps({len(prompt)},end)}}'
                         f'{end / loop * 100:.3f}%{{transform:translateX({n(len(prompt) * adv)}px)}}100%{{transform:translateX({n(len(prompt) * adv)}px)}}}}')
            caret = f'<rect class="{car}" x="{left + 23}" y="{py - psize + 1}" width="{n(adv - .4)}" height="{psize + 2}" fill="{ORANGE}"/>'
            start = 0 if j == 0 else begin
            rows.append(f'<g{on(start, (work if last else end) - start)}>{caret}</g>')
            begin = end

        def line(y, t, verb, detail):
            return (f'<g{on(t)}><circle cx="{left + 5}" cy="{y - 4.5}" r="3.2" fill="#8b93ff"/>' + s.text(verb, left + 20, y, size, 'b', fill=INK) + '</g>' + detail)

        y_plan, y_build, y_check, y_deploy, y_end = ys
        plan = plan_lines if narrow else [' · '.join(plan_lines)]
        plan_text = ''.join(s.text(text, col, y_plan + j * 23, size - (1 if narrow else 0), fill=DIM) for j, text in enumerate(plan))
        side = 11 if narrow else 9
        cell = lambda j, fill, extra='': f'<rect x="{n(col + j * pitch)}" y="{y_build - side}" width="{side}" height="{side}" rx="1.5" fill="{fill}"{extra}/>'
        cells = ''.join(cell(j, '#23232f') for j in range(20))
        fill = ''.join(cell(j, f'url(#{bar})', on(4.5 + j * .09)) for j in range(20))
        checks = ''.join(f'<g{on(6.75 + j * .3)}>' + s.text(word, col + j * gap, y_check, size, fill=DIM)
                         + s.text('✓', col + j * gap + len(word) * size * .6 + 6, y_check, size, 'b', fill=GREEN) + '</g>'
                         for j, word in enumerate(['lint', 'tests', 'build']))
        url_w = s.width(host, size)
        live_x, live_y = (col, y_deploy + 28) if narrow else (col + url_w + 16, y_deploy)
        rows += [line(y_plan, 3.5, 'Plan', f'<g{on(3.6)}>{plan_text}</g>'),
                 line(y_build, 4.3, 'Build', f'<g{on(4.3)}>{cells}</g>{fill}'),
                 line(y_check, 6.6, 'Check', checks),
                 line(y_deploy, 7.8, 'Deploy', f'<g{on(7.9)}>' + s.text(host, col, y_deploy, size, 'b', fill=CREAM) + '</g>'
                      + f'<g{on(live)}><circle cx="{n(live_x + 3)}" cy="{live_y - 4.5}" r="3.5" fill="{GREEN}"/>' + s.text('live', live_x + 13, live_y, size, 'b', fill=GREEN) + '</g>'),
                 f'<g{on(work, live - work)}><g transform="translate({left + 6} {y_end - 5})">{star}</g>' + s.text('Shipping…', left + 20, y_end, size, fill=ORANGE) + '</g>',
                 f'<g{on(live)}>' + s.text('✓', left, y_end, size, 'b', fill=GREEN) + s.text('shipped', left + 20, y_end, size, fill=GREEN) + '</g>']
        out.append(f'<g class="scene" style="animation-delay:{t0}s">{"".join(rows)}</g>')

        # the Clawd at the desk: waits for the prompt, types while Claude works, cheers when it is live
        zoom, cx, top = (3, 262, 248) if narrow else (4, 606, 54)
        states = [(0, work, s.sprite('idle', IDLE, .28, zoom), ''), (work, live - work, s.sprite('build', CREW[0][1], .18, zoom), ''),
                  (live, each - live, s.sprite('ship', CREW[1][1], .35, zoom), 'bounce')]
        for start, length, body, extra in states:
            body = f'<g transform="translate({cx} {top})">{body}</g>'
            out.append(f'<g{s.window(loop, t0 + start, length)}>' + (f'<g class="{extra}">{body}</g>' if extra else body) + '</g>')

    desk = 334 if narrow else 702
    back = (s.glow(0, height, 380, 200, '#f050f0', .14) + s.glow(w, 0, 380, 200, '#6e6ec8', .2) + s.glow(desk, height - 20, 200, 80, ORANGE, .24)
            + s.dots(base=.7) + s.glow(w * .36, 150, w * .54, 170, BG, .95))
    x1, x2, fy = (262, 406, 374) if narrow else (596, 806, 222)
    floor = f'<line x1="{x1}" y1="{fy}" x2="{x2}" y2="{fy}" stroke="#2b2b3b" stroke-width="2" stroke-dasharray="10 10"/>'
    s.add(s.card(back + s.chrome('~/pixelcursor · claude') + floor + ''.join(out)))
    s.save(f'assets/{"narrow/" if narrow else ""}session.svg')


# --------------------------------------------------------------- tiles ------
MX, MY = 340, 75  # centre of the motif area on a tile


def m_sort(s):
    """Seven bars bubble-sort themselves into the brand ramp, then shuffle back."""
    vals, bw, pitch, base = [4, 2, 6, 1, 7, 3, 5], 10, 15, 118
    x0 = MX - (6 * pitch + bw) / 2
    slot_of, arr, ids = {i: i for i in range(7)}, vals[:], list(range(7))
    track, t = {i: [(0, i)] for i in range(7)}, .7
    for a in range(6):
        for b in range(6 - a):
            if arr[b] > arr[b + 1]:
                arr[b], arr[b + 1] = arr[b + 1], arr[b]
                ids[b], ids[b + 1] = ids[b + 1], ids[b]
                for bar, new in ((ids[b], b), (ids[b + 1], b + 1)):
                    track[bar] += [(t, slot_of[bar]), (t + .3, new)]
                    slot_of[bar] = new
                t += .4
    total = t + 2.6
    s.still = total - 1.5  # sorted
    out = []
    for i, v in enumerate(vals):
        name = s.uid('b')
        pts = track[i] + [(total - 1, slot_of[i]), (total - .35, i), (total, i)]
        s.css.append(f'.{name}{{animation:{name} {n(total)}s ease-in-out infinite}}' + keyframes(name, pts, total, lambda sl: f'transform:translateX({sl * pitch}px)'))
        h = 12 + v * 11
        out.append(f'<rect class="{name}" x="{n(x0)}" y="{base - h}" width="{bw}" height="{h}" rx="2" fill="{lerp(VIVID, (v - 1) / 6)}"/>')
    return ''.join(out) + f'<rect x="{n(x0 - 4)}" y="{base + 4}" width="{6 * pitch + bw + 8}" height="2" rx="1" fill="#2b2b3b"/>'


KNIGHT = ['...##....', '..####...', '.######..', '###.####.', '########.', '.##.####.', '...#####.', '..#####..', '..#####..', '.#######.', '.#######.']


def m_chess(s):
    """A pixel knight tours a small board while the evaluation bar follows."""
    cell, x0, y0 = 22, 300, 31
    board = ''.join(f'<rect x="{x0 + c * cell}" y="{y0 + r * cell}" width="{cell}" height="{cell}" fill="#fff" fill-opacity="{.13 if (c + r) % 2 == 0 else .045}"/>'
                    for r in range(4) for c in range(4))
    px = ''.join(f'M{c} {r}h1v1h-1z' for r, row in enumerate(KNIGHT) for c, bit in enumerate(row) if bit == '#')
    stops_, beat, total = [(0, 3), (1, 1), (3, 0), (2, 2)], 1.5, 6
    pts, bar = [], []
    for i, (c, r) in enumerate(stops_):
        pts += [(i * beat, (c, r)), (i * beat + 1, (c, r))]
        bar += [(i * beat, [.5, .6, .42, .68][i]), (i * beat + 1, [.5, .6, .42, .68][i])]
    pts.append((total, stops_[0]))
    bar.append((total, .5))
    s.css.append(f'.kn{{animation:kn {total}s ease-in-out infinite}}' + keyframes('kn', pts, total, lambda p: f'transform:translate({p[0] * cell}px,{p[1] * cell}px)')
                 + f'.ev{{animation:ev {total}s ease-in-out infinite}}' + keyframes('ev', bar, total, lambda f: f'transform:scaleY({f})'))
    g = s.gradient(VIVID, 0, y0 + 88, 0, y0)
    return (f'<rect x="{x0}" y="{y0}" width="88" height="88" rx="3" fill="#101018"/>{board}'
            f'<rect x="{x0 - 12}" y="{y0}" width="5" height="88" rx="2.5" fill="#23232f"/>'
            f'<g transform="translate({x0 - 12} {y0 + 88})"><rect class="ev" y="-88" width="5" height="88" rx="2.5" fill="url(#{g})" transform="translate(0 0)"/></g>'
            f'<g transform="translate({x0 + 3.8} {y0 + 2.2})"><g class="kn"><path transform="scale(1.6)" d="{px}" fill="{INK}"/></g></g>')


def m_water(s):
    """A round glass: two waves run against each other while the level breathes."""
    r, period = 44, 56
    wave = 'M-140 0' + ''.join(f'L{x} {n(4 * math.sin(x / period * 2 * math.pi))}' for x in range(-136, 201, 4)) + 'V120H-140Z'
    cid = s.uid('k')
    g = s.gradient([(0, '#9d9bff'), (1, '#4f46e5')], 0, -20, 0, 60)
    s.defs.append(f'<clipPath id="{cid}"><circle cx="{MX}" cy="{MY}" r="{r}"/></clipPath>')
    s.css.append(f'.w1{{animation:w1 2.6s linear infinite}}@keyframes w1{{to{{transform:translateX(-{period}px)}}}}'
                 f'.w2{{animation:w2 3.8s linear infinite}}@keyframes w2{{from{{transform:translateX(-{period}px)}}}}'
                 '.lvl{animation:lvl 9s ease-in-out infinite alternate}@keyframes lvl{from{transform:translateY(26px)}to{transform:translateY(-20px)}}')
    return (f'<circle cx="{MX}" cy="{MY}" r="{r}" fill="#101018"/>'
            f'<g clip-path="url(#{cid})"><g transform="translate({MX} {MY})"><g class="lvl"><path class="w2" d="{wave}" fill="#8b93ff" opacity=".4" transform="translate(0 0)"/>'
            f'<g transform="translate(14 3)"><path class="w1" d="{wave}" fill="url(#{g})"/></g></g></g></g>'
            f'<circle cx="{MX}" cy="{MY}" r="{r}" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.5"/>'
            f'<path d="M{MX - 30} {MY - 18}A35 35 0 0 1 {MX - 12} {MY - 33}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-linecap="round"/>')


def m_agree(s):
    """The hand unticks the consent box. The box ticks itself again."""
    total, bx, by = 6.5, 282, 34
    g = s.gradient(VIVID, bx, 0, bx + 104, 0)
    pct = lambda t: f'{t / total * 100:.2f}%'
    s.css.append(f'.tick{{animation:tick {total}s step-end infinite}}@keyframes tick{{0%{{opacity:1}}{pct(1.7)}{{opacity:0}}{pct(3.5)}{{opacity:1}}}}'
                 f'.wig{{animation:wig {total}s ease-in-out infinite}}@keyframes wig{{0%,{pct(3.45)}{{transform:none}}{pct(3.6)}{{transform:rotate(-12deg) scale(1.15)}}{pct(3.75)}{{transform:rotate(9deg) scale(1.15)}}'
                 f'{pct(3.9)}{{transform:rotate(-5deg)}}{pct(4.05)},100%{{transform:none}}}}'
                 f'.ac{{animation:ac {total}s ease-in-out infinite}}' + keyframes('ac', [(0, (140, 126)), (.5, (140, 126)), (1.5, (12, 12)), (2, (12, 12)), (2.9, (140, 126)), (total, (140, 126))], total,
                                                                                lambda p: f'transform:translate({p[0]}px,{p[1]}px)')
                 + f'.ap{{animation:ap {total}s ease-out infinite}}@keyframes ap{{0%,{pct(1.6)}{{transform:none}}{pct(1.7)}{{transform:scale(.8)}}{pct(1.85)},100%{{transform:none}}}}')
    return (f'<g transform="translate({bx + 10} {by + 10})"><g class="wig"><rect x="-10" y="-10" width="20" height="20" rx="5" fill="#101018" stroke="#fff" stroke-opacity=".3" stroke-width="1.5"/>'
            f'<path class="tick" d="M-5 0l3.5 3.8L5.5-4.2" fill="none" stroke="#ff66c6" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
            + s.text('Share my data', bx + 28, by + 9, 10, 'b', fill=INK) + s.text('with 847 partners', bx + 28, by + 22, 8.5, fill=DIM)
            + f'<rect x="{bx}" y="{by + 40}" width="104" height="27" rx="13.5" fill="url(#{g})"/>' + s.text('ACCEPT ALL', bx + 52, by + 57.5, 10, 'x', fill='#14091f', anchor='middle', ls=1)
            + s.text('reject', bx + 52, by + 84, 7.5, fill=FAINT, anchor='middle')
            + f'<g transform="translate({bx} {by})"><g class="ac"><g class="ap">{s.hand(24)}</g></g></g>')


def m_seats(s):
    """Guests take their seats around a table, one by one."""
    total, s.still = 7, 5
    s.css.append(f'.seat{{transform:scale(0);animation:seat {total}s ease-out infinite}}@keyframes seat{{0%{{transform:scale(0)}}3.5%{{transform:scale(1.25)}}6%{{transform:scale(1)}}80%{{transform:scale(1)}}85%{{transform:scale(0)}}100%{{transform:scale(0)}}}}')
    out = [f'<circle cx="{MX}" cy="{MY}" r="25" fill="#14141d" stroke="#fff" stroke-opacity=".2" stroke-width="1.5"/>', s.text('T1', MX, MY + 4, 10.5, 'b', fill=DIM, anchor='middle')]
    for i in range(8):
        a = -math.pi / 2 + i * math.pi / 4
        out.append(f'<g transform="translate({n(MX + 41 * math.cos(a))} {n(MY + 41 * math.sin(a))})"><circle r="7.5" fill="none" stroke="#fff" stroke-opacity=".14" stroke-dasharray="2.5 2.5"/>'
                   f'<circle class="seat" style="animation-delay:{n(.4 + i * .38)}s" r="7.5" fill="{lerp(VIVID, i / 7)}"/></g>')
    return ''.join(out)


def m_graph(s):
    """A small graph: the shortest path lights up, node by node."""
    total, s.still = 6, 4
    nodes = {'a': (292, 104), 'b': (314, 52), 'c': (340, 98), 'd': (364, 46), 'e': (390, 90), 'f': (352, 124)}
    edges, path = ['ab', 'ac', 'bc', 'bd', 'cd', 'ce', 'de', 'cf', 'fe'], ['ac', 'cd', 'de']
    out = [f'<path d="{"".join(f"M{nodes[u][0]} {nodes[u][1]}L{nodes[v][0]} {nodes[v][1]}" for u, v in edges)}" stroke="#fff" stroke-opacity=".16" stroke-width="1.5" fill="none"/>']
    for i, (u, v) in enumerate(path):
        (x1, y1), (x2, y2) = nodes[u], nodes[v]
        length, name, a = math.hypot(x2 - x1, y2 - y1), s.uid('e'), .6 + i * .7
        s.css.append(f'.{name}{{stroke-dasharray:{n(length)};animation:{name} {total}s linear infinite}}@keyframes {name}{{0%,{a / total * 100:.2f}%{{stroke-dashoffset:{n(length)};opacity:1}}'
                     f'{(a + .6) / total * 100:.2f}%,85%{{stroke-dashoffset:0;opacity:1}}93%,100%{{stroke-dashoffset:0;opacity:0}}}}')
        out.append(f'<path class="{name}" d="M{x1} {y1}L{x2} {y2}" stroke="{lerp(VIVID, i / 2)}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    lit = {'a': .5, 'c': 1.2, 'd': 1.9, 'e': 2.6}
    for i, (key, (x, y)) in enumerate(nodes.items()):
        out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#16161f" stroke="#fff" stroke-opacity=".3" stroke-width="1.5"/>')
        if key in lit:
            out.append(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{lerp(VIVID, list(lit).index(key) / 3)}"{s.window(total, lit[key], 5.3 - lit[key])}/>')
    return ''.join(out)


def m_belt(s):
    """Ore rides a belt into a smelter that glows as it takes each piece."""
    y = MY + 14
    s.css.append('.ore{animation:ore 1.2s linear infinite}@keyframes ore{to{transform:translateX(30px)}}'
                 '.roll{animation:roll .9s linear infinite}@keyframes roll{to{stroke-dashoffset:-12}}'
                 '.heat{animation:heat 1.2s ease-in-out infinite}@keyframes heat{50%{opacity:.35}}')
    cid = s.uid('k')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{MX - 60}" y="{y - 20}" width="84" height="20"/></clipPath>')
    ore = ''.join(f'<rect x="{MX - 86 + i * 30}" y="{y - 13}" width="11" height="11" rx="2.5" fill="{lerp(VIVID, i / 3)}"/>' for i in range(4))
    return (f'<rect x="{MX - 60}" y="{y}" width="90" height="10" rx="5" fill="#16161f" stroke="#fff" stroke-opacity=".2"/>'
            f'<path class="roll" d="M{MX - 56} {y + 5}H{MX + 24}" stroke="#6fe3d6" stroke-opacity=".6" stroke-width="2" stroke-dasharray="6 6"/>'
            f'<g clip-path="url(#{cid})"><g class="ore">{ore}</g></g>'
            f'<rect x="{MX + 22}" y="{y - 36}" width="34" height="46" rx="5" fill="#14141d" stroke="#fff" stroke-opacity=".3" stroke-width="1.5"/>'
            f'<rect class="heat" x="{MX + 29}" y="{y - 18}" width="20" height="14" rx="3" fill="{ORANGE}"/>'
            f'<path d="M{MX + 39} {y - 36}V{y - 74}" stroke="#6fe3d6" stroke-width="2" stroke-dasharray="3 5"/><circle class="heat" cx="{MX + 39}" cy="{y - 76}" r="4" fill="#6fe3d6"/>')


def m_dashboard(s):
    """A file drops in, the chart grows out of it."""
    total, s.still = 6, 4
    s.css.append(f'.bar{{transform-origin:0 {MY + 36}px;animation:bar {total}s ease-out infinite}}@keyframes bar{{0%,8%{{transform:scaleY(.04)}}28%,88%{{transform:scaleY(1)}}100%{{transform:scaleY(.04)}}}}'
                 f'.doc{{animation:doc {total}s ease-in infinite}}@keyframes doc{{0%{{transform:translateY(-26px);opacity:0}}5%{{opacity:1}}12%{{transform:none;opacity:1}}20%,100%{{transform:translateY(8px);opacity:0}}}}')
    x0 = MX - 40
    bars = ''.join(f'<rect class="bar" style="animation-delay:{n(i * .12)}s" x="{x0 + i * 17}" y="{MY + 36 - h}" width="11" height="{h}" rx="2" fill="{lerp(VIVID, i / 4)}"/>'
                   for i, h in enumerate([30, 46, 38, 62, 74]))
    return (f'<rect x="{x0 - 10}" y="{MY + 40}" width="99" height="2" rx="1" fill="#2b2b3b"/>{bars}'
            f'<g class="doc"><path d="M{MX - 14} {MY - 46}h20l10 10v28h-30z" fill="#14141d" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<path d="M{MX - 8} {MY - 28}h16M{MX - 8} {MY - 21}h16M{MX - 8} {MY - 14}h10" stroke="{DIM}" stroke-width="1.5"/></g>')


def m_squish(s):
    """A picture gets squished while its file size bar shrinks."""
    total = 5
    s.css.append(f'.sq{{animation:sq {total}s ease-in-out infinite}}@keyframes sq{{0%,20%{{transform:none}}45%,75%{{transform:scale(.62)}}100%{{transform:none}}}}'
                 f'.kb{{animation:kb {total}s ease-in-out infinite}}@keyframes kb{{0%,20%{{transform:none}}45%,75%{{transform:scaleX(.3)}}100%{{transform:none}}}}')
    s.still = 3  # squished
    return (f'<g transform="translate({MX} {MY - 10})"><g class="sq"><rect x="-38" y="-32" width="76" height="62" rx="7" fill="#14141d" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="-16" cy="-12" r="7" fill="{ORANGE}"/><path d="M-32 24L-8 2 6 14 18 4 32 24Z" fill="#e5322d"/></g></g>'
            f'<rect x="{MX - 40}" y="{MY + 36}" width="80" height="6" rx="3" fill="#23232f"/>'
            f'<g transform="translate({MX - 40} {MY + 36})"><rect class="kb" width="80" height="6" rx="3" fill="#e5322d"/></g>')


def m_chat(s):
    """A question, three thinking dots, then the answer arrives word by word."""
    total, s.still = 6, 4.5
    s.css.append('.dot{animation:dot 1s ease-in-out infinite}@keyframes dot{50%{transform:translateY(-4px)}}')
    dots = ''.join(f'<circle class="dot" style="animation-delay:{n(i * .15)}s" cx="{MX - 34 + i * 12}" cy="{MY + 16}" r="3.5" fill="{DIM}"/>' for i in range(3))
    words = [(0, 0, 26), (30, 0, 34), (68, 0, 18), (0, 14, 40), (44, 14, 24), (0, 28, 30)]
    answer = ''.join(f'<rect x="{MX - 42 + x}" y="{MY + 2 + y}" width="{wd}" height="7" rx="3.5" fill="{lerp(VIVID, i / 5)}"{s.window(total, 1.8 + i * .3, 3.9 - i * .3)}/>'
                     for i, (x, y, wd) in enumerate(words))
    return (f'<rect x="{MX - 22}" y="{MY - 40}" width="74" height="28" rx="12" fill="#26263a"/>'
            f'<rect x="{MX - 10}" y="{MY - 30}" width="50" height="7" rx="3.5" fill="{INK}" fill-opacity=".8"/>'
            f'<g{s.window(total, .4, 1.4)}>{dots}</g>{answer}')


# (file, name, two lines for the wide tile, host, motif, name and tagline for the phone tile)
TILES = [
    ('workstation', 'Workstation', ['25 tools in one place: algorithm', 'visualizers, math, crypto, games.'], 'workstation.pixel-cursor.com', m_sort, ['Workstation'], '25 tools in one'),
    ('relentchess', 'RelentChess', ['Stockfish in your browser:', 'analysis, game review, puzzles.'], 'relentchess.pixel-cursor.com', m_chess, ['RelentChess'], 'chess + Stockfish'),
    ('drinkbro', 'DrinkBro', ['Hydration tracker with water', 'that moves. Web and Android.'], 'drinkbro.pixel-cursor.com', m_water, ['DrinkBro'], 'drink more water'),
    ('iagree', 'I Have Read and Agree', ['A game about the fine print.', '20 forms, 20 dark patterns.'], 'iagree.pixel-cursor.com', m_agree, ['I Have Read', 'and Agree'], 'dark pattern game'),
    ('seatsketch', 'Seatsketch Studio', ['Seating plan editor: rooms,', 'tables, guests. Web and desktop.'], 'seatsketch.pixel-cursor.com', m_seats, ['Seatsketch'], 'seating plans'),
    ('tetherline', 'Tetherline', ['A factory builder in the browser:', 'drills, belts, a space elevator.'], 'tetherline.pixel-cursor.com', m_belt, ['Tetherline'], 'factory game'),
    ('bieverything', 'BI Everything', ['Drop any file, get a dashboard.', 'It all stays in your browser.'], 'everybi.pixel-cursor.com', m_dashboard, ['BI Everything'], 'file to dashboard'),
    ('squish', 'Squish', ['Convert, compress, edit and', 'trace images. Nothing uploaded.'], 'squish.pixel-cursor.com', m_squish, ['Squish'], 'image tools'),
    ('chat', 'PixelCursor Chat', ['AI chat with two tiny models,', 'running on plain CPU cores.'], 'chat.pixel-cursor.com', m_chat, ['PixelCursor', 'Chat'], 'tiny AI models'),
    ('youtube', 'PixelCursor on YouTube', ['Simulating things nobody asked for:', 'wild questions, run in real code.'], 'youtube.com/@PixelCursor', m_graph, ['YouTube'], 'simulations'),
]


def tiles():
    for i, (slug, name, lines, host, motif, short, tagline) in enumerate(TILES):
        for narrow in (False, True):
            w, h = (210, 200) if narrow else (410, 150)
            s = Svg(w, h, f'{name}. {" ".join(lines)} {host}')
            s.pad = (5, 0) if i % 2 else (0, 5)  # two tiles at 50 % each share a gutter and line up with the wide cards
            back = s.glow(w, 0, 230, 150, '#6e6ec8', .22) + s.glow(0, h, 200, 110, '#f050f0', .1) + s.dots(pitch=12, r=.9, base=.6)
            if narrow:
                first = 146 if len(short) == 1 else 138
                words = ''.join(s.text(part, 105, first + j * 22, 19, 'x', ls=-.4, anchor='middle') for j, part in enumerate(short))
                words += s.text(tagline, 105, 184, 15, fill=DIM, anchor='middle')
                back += s.glow(105, 160, 150, 80, BG, .96)
                art = f'<g transform="translate({105 - MX} {65 - MY})">{motif(s)}</g>'
            else:
                words = (s.text(name, 20, 45, 19, 'x', ls=-.4) + ''.join(s.text(line, 20, 69 + j * 18, 12, fill=DIM) for j, line in enumerate(lines))
                         + s.text('↗', 20, 127, 12, 'b', fill=ORANGE) + s.text(host, 36, 127, 11.5, fill=CREAM))
                back += s.glow(120, 75, 250, 120, BG, .96)
                art = motif(s)
            s.add(s.card(back + words + art, rx=10))
            s.save(f'assets/{"narrow/" if narrow else ""}apps/{slug}.svg')


if __name__ == '__main__':
    for phone in (False, True):
        hero(phone)
        session(phone)
    tiles()
