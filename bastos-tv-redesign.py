#!/usr/bin/env python3
"""Apply the Bastos TV redesign to an existing Free My TV checkout without replacing local work.
Run with --check first; run with --apply to edit the three files. No build, network, commit or deployment.
"""
from pathlib import Path
import argparse
import difflib
import re
import sys

MARK = '/* Bastos TV — living-room cinema */'
CSS = r'''
/* Bastos TV — living-room cinema */
/* Keep the existing 1920x1080 geometry, media loading and remote focus engine.
   A warm daylight surface and a deep blue night surface frame the actual film art.
   No new assets, filters, compositor hints, libraries or continuous animations. */
html, body { background: #F0ECE4; }
body { color: #202C32; }
#sky { background: #EAE5DB; }
#sky .day { background: -webkit-linear-gradient(top, #F6F2EA, #E1DAD0); background: linear-gradient(#F6F2EA, #E1DAD0); }
#sky .night { background: -webkit-linear-gradient(top, #192735, #0D151D); background: linear-gradient(#192735, #0D151D); }
#sky .grad { -webkit-transition: opacity .35s; transition: opacity .35s; }
#sky .veil { background: rgba(240,236,228,.79); -webkit-transition: none; transition: none; }
.night #sky .veil { background: rgba(13,21,29,.79); }
#sky .lift { -webkit-transition: opacity .22s; transition: opacity .22s; }

/* The family greeting remains visible even when no recommendation key is configured. */
#bastos-brand { position: absolute; left: 80px; top: 45px; font-size: 22px; font-weight: 700; line-height: 30px; letter-spacing: .14em; color: #70543C; }
#title { left: 76px; top: 82px; max-width: 1190px; font-size: 54px; font-weight: 600; line-height: 1.16; letter-spacing: -.035em; overflow: hidden; text-overflow: ellipsis; color: #202C32; -webkit-transition: none; transition: none; }
.no-key #title { visibility: visible; }
.night #bastos-brand { color: #E6BF8B; }
.night #title { color: #F6F1E9; }
.rtl #bastos-brand { left: auto; right: 80px; }
.rtl #title { left: auto; right: 76px; }
#tabs { left: 62px; top: 166px; height: 58px; }
.rtl #tabs { left: auto; right: 62px; }
.tab { height: 58px; line-height: 58px; padding: 0 23px; margin-right: 8px; border-radius: 14px; font-size: 28px; color: #4C5659; -webkit-transition: -webkit-transform .14s ease-out; transition: transform .14s ease-out; }
.tab.on { color: #202C32; background: rgba(32,44,50,.08); }
.night .tab { color: #B9C5CC; }
.night .tab.on { color: #F6F1E9; background: rgba(246,241,233,.11); }
.tab.focus, .night .tab.focus { background: #FFF9ED; color: #202C32; box-shadow: none; -webkit-transform: none; transform: none; }
#quotes { top: 181px; color: #4C5659; }
.night #quotes { color: #B9C5CC; }
#smallclock { font-weight: 600; -webkit-transition: none; transition: none; }

/* Controls are compact, stable and share the same unmistakable remote focus ring. */
.round { border-radius: 19px; background: #F9F5ED; color: #202C32; box-shadow: inset 0 0 0 1px rgba(32,44,50,.12); -webkit-transition: -webkit-transform .14s ease-out; transition: transform .14s ease-out; }
.night .round { background: #263441; color: #F6F1E9; box-shadow: inset 0 0 0 1px rgba(246,241,233,.14); }
.round.focus, .night .round.focus { background: #FFF9ED; color: #202C32; box-shadow: none; -webkit-transform: scale(1.04); transform: scale(1.04); }
.round .tip { top: 80px; font-size: 22px; color: #202C32; }
.night .round.focus .tip { color: #F6F1E9; }
.round.theme-control .sym { width: 30px; height: 30px; left: 19px; top: 19px; }
.round.theme-control.last .tip { width: 360px; }

/* Preserve the wide/narrow recommendation layout; emphasize the artwork, not the chrome. */
.card { -webkit-transition: -webkit-transform .16s ease-out; transition: transform .16s ease-out; }
.card .img, .night .card .img { border-radius: 14px; background-color: #D7D2C8; box-shadow: none; -webkit-transition: none; transition: none; }
.night .card .img { background-color: #263441; }
.card .img::after { border-radius: 14px; background: none; box-shadow: none; }
.card.focus { -webkit-transform: translateY(-4px) scale(1.025); transform: translateY(-4px) scale(1.025); }
.card.focus .img, .night .card.focus .img { box-shadow: none; }
.card .name { font-size: 33px; font-weight: 600; letter-spacing: -.018em; color: #202C32; -webkit-transition: none; transition: none; }
.card .meta { color: #4C5659; font-size: 25px; }
.night .card .name { color: #F6F1E9; }
.night .card .meta { color: #B9C5CC; }
#clock { font-weight: 300; color: #202C32; }
#clock .date { color: #4C5659; }
.night #clock { color: #F6F1E9; }
.night #clock .date { color: #B9C5CC; }

/* The dock is a quiet architectural surface; keep the recognizable original app logos. */
#platter { border-radius: 32px; background: rgba(251,248,241,.9); box-shadow: inset 0 0 0 1px rgba(32,44,50,.14); }
.night #platter { background: rgba(27,39,50,.94); box-shadow: inset 0 0 0 1px rgba(246,241,233,.15); }
.tile, .night .tile { border-radius: 16px; box-shadow: none; -webkit-transition: -webkit-transform .15s ease-out, opacity .18s; transition: transform .15s ease-out, opacity .18s; }
.tile.focus, .night .tile.focus, .layered .tile.focus, .layered .night .tile.focus, .night.layered .tile.focus { box-shadow: none !important; -webkit-transform: scale(1.10); transform: scale(1.10); }
.tile::after { background: none; }

/* Drawer and sheets use the same material and focus language as Home. */
.glass { background: #F9F5ED; box-shadow: inset 0 0 0 1px rgba(32,44,50,.14); }
.night .glass { background: #263441; box-shadow: inset 0 0 0 1px rgba(246,241,233,.14); }
.key { border-radius: 16px; -webkit-transition: -webkit-transform .15s ease-out; transition: transform .15s ease-out; }
.key.focus, .night .key.focus { background: #FFF9ED; color: #202C32; box-shadow: none; -webkit-transform: scale(1.04); transform: scale(1.04); }
.panel { border-radius: 24px; }
.row-title, .panel .head, .panel .side, #weather .extra, #weather .range, #weather .hour .t, #weather .hour .low, #weather .sun { color: #4C5659; }
.night .row-title, .night .panel .head, .night .panel .side { color: #B9C5CC; }
.sheet { background: rgba(10,17,24,.84); -webkit-transform: none; transform: none; -webkit-transition: opacity .18s, visibility 0s .18s; transition: opacity .18s, visibility 0s .18s; }
#settings .box, #shelfedit .box, #langpick .box, #citypick .box, #keypick .box, #about .box { border-radius: 24px; background: #202D39; box-shadow: inset 0 0 0 1px rgba(246,241,233,.18); }
.box .title, .sheet h2 { letter-spacing: -.025em; }
.box .row { border-radius: 12px; -webkit-transition: none; transition: none; }
.box .row.focus { background: #354654; box-shadow: none; }
.box .hint { color: #B9C5CC; }
.cell .face { border-radius: 16px; -webkit-transition: -webkit-transform .15s ease-out; transition: transform .15s ease-out; }
.cell.focus .face { box-shadow: none; -webkit-transform: scale(1.04); transform: scale(1.04); }

/* Explicit outlines survive the existing lite/flat/layered performance profiles. */
.tab.focus, .round.focus, .card.focus .img, .tile.focus, .key.focus { outline: 4px solid #795129; outline-offset: 3px; }
.night .tab.focus, .night .round.focus, .night .card.focus .img, .night .tile.focus, .night .key.focus, .cell.focus .face { outline-color: #F1CA92; }
.cell.focus .face { outline: 4px solid #F1CA92; outline-offset: 3px; }
.box .row.focus { outline: 3px solid #F1CA92; outline-offset: -3px; }
/* Keep the existing screensaver lifecycle and burn-in movement; only refine typography. */
#ambient .clock, #saver .clock .time { font-weight: 300; }
#ambient .date, #saver .clock .date { color: #D6DCE0; }
@media (prefers-reduced-motion: reduce) {
  #home, #drawer, #top, #cards, #tiles, .tab, .round, .card, .card .back, .tile, .key, .cell .face, .sheet, .box .rows, #apps .grid, #sky canvas, #sky .grad, #sky .lift { -webkit-transition: none !important; transition: none !important; }
}
'''

GREETING = '''  // Use the TV's local clock, not the configured weather city's time zone.
  function familyGreeting(hour) {
    return hour < 12 ? 'Bom dia, família Bastos!' : hour < 18 ? 'Boa tarde, família Bastos!' : 'Boa noite, família Bastos!';
  }

  function updateGreeting(now) {
    var title = $('title'), greeting = familyGreeting(now.getHours());
    if (title.textContent !== greeting) title.textContent = greeting;
  }

  // A single press selects the opposite visible theme; Automatic and Schedule remain in Home Settings.
  function quickThemeTarget(night) { return night ? 'light' : 'dark'; }

  function updateThemeButton(night) {
    var button = $('quick-theme');
    if (!button) return;
    var mode = Prefs.theme(), target = quickThemeTarget(night);
    var icon = night ? 'sunny' : 'clear_night';
    var state = mode + ':' + target;
    if (button.getAttribute('data-theme-state') === state) return;
    button.setAttribute('data-theme-state', state);
    var label = tr(mode === 'light' ? 'Light' : mode === 'dark' ? 'Dark' : mode === 'schedule' ? 'Schedule' : 'Automatic');
    label += ' → ' + tr(target === 'light' ? 'Light' : 'Dark');
    var mark = button.querySelector('.sym');
    mark.style.webkitMaskImage = 'url(symbols/' + icon + '.png)';
    mark.style.maskImage = 'url(symbols/' + icon + '.png)';
    button.querySelector('.tip').textContent = label;
    button.setAttribute('aria-label', tr('Theme') + ': ' + label);
  }

'''


def once(s, old, new, label):
    n = s.count(old)
    if n != 1:
        raise ValueError(f'{label}: expected one original anchor, found {n}; no files written. Review local changes first.')
    return s.replace(old, new, 1)


def redesign(js, html, css):
    if MARK in css or 'function familyGreeting(' in js or 'id="bastos-brand"' in html:
        raise ValueError('Bastos redesign marker already exists (or a partial application was found). No files written.')
    js = once(js, "  function renderTop() {\n    $('title').textContent = tr('For You');", GREETING + "  function renderTop() {\n    updateGreeting(new Date());", 'greeting')
    js = once(js, "['settings', tr('light|Settings')]];\n    for (var b = 0; b < 3; b++) {\n      var r = el('button', 'round' + (b === 2 ? ' last' : ''), buttons);", "['settings', tr('light|Settings')], ['clear_night', tr('Theme')]];\n    for (var b = 0; b < defs.length; b++) {\n      var r = el('button', 'round' + (b === defs.length - 1 ? ' last theme-control' : ''), buttons);\n      r.setAttribute('type', 'button');\n      r.setAttribute('aria-label', defs[b][1]);\n      if (b === defs.length - 1) r.id = 'quick-theme';", 'top controls')
    js = once(js, "    buttonsRoom = -1;\n    placeButtons();", "    buttonsRoom = -1;\n    placeButtons();\n    updateThemeButton(Data.isNight(Date.now()));", 'initial theme button')
    js = once(js, '1596 + 88 * b - room', '1772 - 88 * (list.length - 1 - b) - room', 'control placement')
    js = once(js, "    var d = new Date(), c = $('clock');", "    var d = new Date(), c = $('clock');\n    updateGreeting(d);", 'clock boundary refresh')
    js = once(js, "        else openSettings();\n        return;\n      case Z.CARDS:", "        else if (st.top === 5) openSettings();\n        else if (st.top === 6) {\n          Prefs.set('theme', quickThemeTarget(Data.isNight(Date.now())));\n          checkNight();\n        }\n        return;\n      case Z.CARDS:", 'remote OK dispatch')
    js = once(js, 'Math.min(5, st.top + dx)', "Math.min(2 + $('buttons').children.length, st.top + dx)", 'remote right boundary')
    js = once(js, "    setClass(body, 'night', night);\n    if (night === lastNight) return;", "    setClass(body, 'night', night);\n    updateThemeButton(night);\n    if (night === lastNight) return;", 'theme synchronization')
    js = once(js, "night ? '#0B0B0D' : ''", "night ? '#0D151D' : ''", 'night background')
    js = once(js, "    reset();\n    loadApps(function () { renderShelf(); renderDrawer(); restInDrawer(); Data.refresh(); });", "    reset();\n    renderClock();\n    checkNight();\n    loadApps(function () { renderShelf(); renderDrawer(); restInDrawer(); Data.refresh(); });", 'resume clock and theme')
    # Focus updates outside the recommendation row no longer repeat its unchanged geometry.
    js = once(js, "  function layoutCards() {\n    var holder = $('cards'), nodes = holder.children, left = 80, scroll = Math.max(0, st.card - 2) * 360;", "  var laidOutFirst = null, laidOutCount = -1, laidOutCard = -1, laidOutRtl = null;\n\n  function layoutCards() {\n    var holder = $('cards'), nodes = holder.children, left = 80, scroll = Math.max(0, st.card - 2) * 360;\n    var first = nodes[0] || null;\n    if (first === laidOutFirst && nodes.length === laidOutCount && st.card === laidOutCard && rtl === laidOutRtl) return;\n    laidOutFirst = first; laidOutCount = nodes.length; laidOutCard = st.card; laidOutRtl = rtl;", 'card layout cache')
    # Preserve any local branding title already present; set the final requested title.
    html, n = re.subn(r'<title>[^<]*</title>', '<title>Bastos TV</title>', html, count=1)
    if n != 1:
        raise ValueError('HTML title anchor not found. No files written.')
    html = once(html, '<h1 id="title"></h1>', '<div id="bastos-brand" aria-hidden="true">BASTOS TV</div>\n      <h1 id="title"></h1>', 'family brand lockup')
    html = once(html, "document.documentElement.style.background = '#0B0B0D';", "document.documentElement.style.background = '#0D151D';", 'early night background')
    return js, html, css.rstrip() + '\n\n' + CSS.strip() + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', default='.', help='Path to the existing project checkout')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='Validate all anchors without writing (default)')
    mode.add_argument('--apply', action='store_true', help='Apply the validated changes')
    mode.add_argument('--diff', action='store_true', help='Print a unified diff without writing')
    a = p.parse_args()
    root = Path(a.root).resolve()
    paths = [root / 'web' / name for name in ('home.js', 'index.html', 'home.css')]
    try:
        originals = [path.read_bytes() for path in paths]
        # Preserve line endings, including on Windows.
        eols = ['\r\n' if b'\r\n' in b else '\n' for b in originals]
        source = [b.decode('utf-8').replace('\r\n', '\n') for b in originals]
        changed = redesign(*source)
        if a.diff:
            for path, before, after in zip(paths, source, changed):
                name = path.relative_to(root).as_posix()
                sys.stdout.writelines(difflib.unified_diff(before.splitlines(True), after.splitlines(True), 'a/' + name, 'b/' + name))
            return 0
        if a.apply:
            # All anchors have passed before any file is edited. Roll back partial writes on an I/O error.
            written = []
            try:
                for path, original, after, eol in zip(paths, originals, changed, eols):
                    if path.read_bytes() != original:
                        raise OSError(f'{path} changed during preflight')
                    written.append((path, original))
                    path.write_bytes(after.replace('\n', eol).encode('utf-8'))
            except OSError:
                for path, original in reversed(written):
                    path.write_bytes(original)
                raise
            print('Applied the redesign to web/home.js, web/index.html and web/home.css. No deployment.')
        else:
            print('Preflight passed for all three files. Nothing written. Use --apply to proceed.')
        return 0
    except (OSError, UnicodeError, ValueError) as e:
        print('ERROR: ' + str(e), file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
