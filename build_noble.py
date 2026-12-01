#!/usr/bin/env python3
# Builds noble-metals/index.html -- the UNLISTED birthday gift page for Be Svendsen (Lasse) + Christina Mikelis.
# Dark, art-led, built around HER four artworks. Re-run:  python3 -I build_noble.py
#
# Owner split (her ruling 2026-11-29, one voice per item):
#   the claude.ai music/lyric session owns the foreword text and the three reading-version lyrics;
#   this Code session owns the page, the audio export, Artist Shine and publication.
#
# Art mapping, from her own words -- nothing invented:
#   cover  = the embrace in the surf on gold ground       -> "sounds and union"
#   His    = the copper disc, a waveform radiating        -> "The One of gold"
#   Hers   = the platinum iris folded out of typed paper  -> "The other, platinum"
#   Theirs = the embroidered eye with a real mirror pupil -> "A witness, a mirror, and an affirmation"
import json, os, re, datetime, html

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, 'noble-metals')
picks = json.load(open(os.path.join(R, 'noble_picks.json'), encoding='utf-8'))
intro = open(os.path.join(R, 'noble_intro.html'), encoding='utf-8').read().strip()
# Theirs is EMPTY on purpose: her ruling 2026-11-29, "I don't like the bronze eye,
# not my favorite. Let's not use that one." The embroidered copper-thread eye is out.
# She is making a gold-AND-platinum eye to replace it. Drop the file in and rebuild.
ART = {'His': 'art/his_gold_clean.jpg', 'Hers': 'art/hers_platinum_clean.jpg',
       'Theirs': 'art/theirs_gold-platinum-iris.jpg'}
# her words, 2026-11-29: "now we have a golden eye and we have a platinum eye"
ART_CAPTION = {
    'His': 'The golden eye',
    'Hers': 'The platinum eye',
    'Theirs': 'The gold and platinum eye',
}


def esc(s):
    return html.escape(s or '', quote=True)


tracks, cards = [], []
for i, p in enumerate(picks, 1):
    aud = p.get('audio') or ''
    if aud and not aud.startswith(('http', '..', '/')):
        aud = 'audio/' + aud
    lyr = re.sub(r'\[[^\]\n]*\]', '', p.get('lyrics') or '')
    lyr = re.sub(r'\n{3,}', '\n\n', lyr).strip()
    art = ART.get(p['strand'], '')
    tracks.append({'n': i, 'title': p.get('title', ''), 'strand': p['strand'],
                   'audio': aud, 'art': art, 'suno': p.get('suno', '')})

    media = f'<img src="{esc(art)}" alt="{esc(ART_CAPTION.get(p["strand"], ""))}" loading="lazy">' if art else ''
    if p.get('title'):
        play = (f'<button class="play" data-n="{i}">&#9654;&ensp;Play</button>'
                if aud else
                (f'<a class="play" href="{esc(p["suno"])}" target="_blank" rel="noopener">Listen &#8599;</a>'
                 if p.get('suno') else ''))
        dl = f'<a class="dl" href="{esc(aud)}" download>&#10515;&ensp;Take the file</a>' if aud else ''
        body = (f'<h3>{esc(p["title"])}</h3>'
                + (f'<p class="subt">{esc(p.get("sub", ""))}</p>' if p.get('sub') else '')
                + (f'<p class="line">{esc(p.get("line", ""))}</p>' if p.get('line') else '')
                + f'<div class="row">{play}{dl}</div>')
    else:
        body = f'<div class="slot"><b>Slot open.</b> {esc(p.get("slot_note", ""))}</div>'
    # the words are the STRAND's story, not the track's, so they show either way.
    # her ruling 2026-11-29: "the lyrics, the best lyricals, not necessarily the same
    # lyrics in the songs, but like the same stories, his, hers, theirs."
    if lyr:
        body += ('<div class="block"><div class="bar"><b>Words</b>'
                 '<button class="toggle" aria-expanded="false">Show</button></div>'
                 f'<div class="text">{esc(lyr)}</div></div>')

    cards.append(f'''<section class="strand" id="t{i}">
 <figure class="artwork">{media}<figcaption>{esc(ART_CAPTION.get(p["strand"], ""))}</figcaption></figure>
 <div class="words">
  <p class="glyph">{esc(p.get("glyph", ""))}</p>
  <h2>{esc(p["strand"])}</h2>
  <p class="whofor">{esc(p.get("about", ""))}</p>
  {body}
 </div>
</section>''')

have = [t for t in tracks if t['audio']]
files = ('<section class="files"><h2>The file is yours</h2>'
         '<p>This downloads as a file, not a stream. If you want the stems, '
         'say the word and I will send them &mdash; no expectation either way.</p><p class="row">'
         + (''.join(f'<a class="dl" href="{esc(t["audio"])}" download>&#10515;&ensp;{esc(t["title"] or t["strand"])}</a>'
                    for t in have) )
         + '</p></section>')

data = {'tracks': tracks}   # no 'built' date: her ruling 2026-11-29, no dates anywhere
DJSON = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')

TPL = open(os.path.join(R, 'noble_template.html'), encoding='utf-8').read()
page = (TPL.replace('%%INTRO%%', intro)
           .replace('%%CARDS%%', '\n'.join(cards))
           .replace('%%FILES%%', files)
           .replace('%%DATA%%', DJSON)
           .replace('%%BUILT%%', ''))

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
print('noble-metals/index.html:', len(tracks), 'strands,',
      sum(1 for t in tracks if t['title']), 'filled,', len(have), 'with audio')
