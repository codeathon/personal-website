import json,sys
R='/home/claude/personal-website/journal/'; P=R+'thousand-island-lake/'; M=json.load(open('map.json')); o=open(R+'did-not-suck/index.html').read()
def sub(a,b,c=1):
    global o; assert o.count(a)>=1,a[:60]; o=o.replace(a,b)
head,rest=o.split('<style>',1); head=head.replace('Did Not Suck','Thousand Island Lake').replace('did-not-suck','thousand-island-lake').replace('I walked up a river in December.','It\u2019s magical up there. I can\u2019t describe it.')
css='''<style>
/* A day on the trails above Mammoth, kept for its lakes. Each lake on the map fills when the walk reaches it.
   story.txt has the words, photos and film, each at its time of day. The map comes from tools/journal/lakes/. */
*{box-sizing:border-box}
html{--bar:#060b14;background:#060b14}
body{margin:0;color:#ece8df;font:20px/1.6 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;overflow-x:hidden}
a{color:inherit;text-underline-offset:4px}
#walk{position:relative}
#stage{position:sticky;top:0;height:100vh;height:100svh;overflow:hidden}
#view{position:absolute;inset:0 0 0 auto;width:62vw}
#view>*{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity 1.2s ease}#view>.on{opacity:1}
#map{position:absolute;left:3.4vw;bottom:5.5vh;width:31vw;max-height:36vh;overflow:visible}
#map .lake{fill:#2f7fae;fill-rule:evenodd;fill-opacity:.1;stroke:#5f9fbd;stroke-opacity:.5;stroke-width:1.6;transition:fill-opacity 1.6s ease}#map .lake.on{fill-opacity:.95}
#map .all,#map .gone{fill:none;stroke:#f3e6c4;stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round;opacity:.26}#map .gone{opacity:.85;stroke-width:3.4}
#map circle{fill:#fff3d6;filter:drop-shadow(0 0 8px #ffe9b8)}
#words{position:absolute;inset:0;pointer-events:none}
#words>*{position:absolute;left:max(24px,4vw);width:min(430px,29vw);pointer-events:auto}
#title{top:0;padding-top:max(70px,10vh)}
h1{margin:0 0 16px;font-weight:400;font-size:clamp(34px,3.5vw,58px);line-height:1.1;text-wrap:balance}
#title p{margin:0;color:#c9c8c0;line-height:1.45}#title .more{margin-top:1em;color:#ece8df;text-wrap:pretty}#title .hint{margin-top:20px;color:#9c9f9b;font-size:17px}.back{font-size:17px}#title .back{margin-top:4px}
.card>*{margin:0 0 .9em;text-wrap:pretty}.card>:last-child{margin:0}.card h2,#after h2{font-weight:400;font-size:clamp(27px,2.3vw,36px);line-height:1.2;margin-bottom:.4em}.card .time{font-size:18px;color:#9db6c6;margin-bottom:.2em}
#after{width:min(640px,100% - 44px);margin:0 auto;padding:12vh 0 16vh}#after>*{margin:0 0 1.15em}
@media(max-width:900px),(max-aspect-ratio:1/1){
  body{font-size:18px}#view{width:100%}#stage::after{content:"";position:absolute;inset:0;background:linear-gradient(rgb(6 11 20/.72),rgb(6 11 20/.12) 46%,rgb(6 11 20/.25) 60%,rgb(6 11 20/.8))}
  #map{left:20px;bottom:30px;width:calc(100% - 40px);max-height:27vh;z-index:1}
  #words{z-index:1}#words>*{left:20px;width:min(480px,calc(100vw - 40px))}#title{padding-top:84px}h1{font-size:36px;margin-bottom:10px}#title .hint{margin-top:12px;color:#d5d5cd}
  .card,#title{text-shadow:0 0 14px rgb(6 11 20/.95),0 0 4px rgb(6 11 20/.8)}.card .time,#title p{color:#dbe3e6}
}
@media(max-height:780px) and (min-width:901px){body{font-size:18px}h1{font-size:34px}#map{max-height:25vh}#title .hint{margin-top:12px}}
@media(prefers-reduced-motion:reduce){#view>*,#map .lake{transition:none}}
</style>'''
body=rest.split('</style>',1)[1]; o=body
a,b=o.index('<svg id="river"'),o.index('</svg>')+6
svg=f'<svg id="map" viewBox="-12 -12 1024 {M["h"]+24}" role="img" aria-label="The loop that was walked, and the lakes beside it">'+''.join(f'<path class="lake" data-at="{f}" d="{d}"/>' for f,d in M['lakes'])+f'<path class="all" d="{M["line"]}"/><path class="gone" d="{M["line"]}"/><circle r="10"/></svg>'
o=o[:a]+svg+o[b:]
sub('<h1>I walked up a river in December.</h1><p>Zion, Utah<br>December 2024</p><p class="hint">Scroll to go upstream.</p>','<h1>It\u2019s magical up there. I can\u2019t describe it.</h1><p>Mammoth Lakes, California<br>July 2022</p><p class="hint">Scroll to start walking.</p>')
i=o.index('const AT = '); j=o.index('\n',i); o=o[:i]+'const AT = '+json.dumps(M['at'],separators=(',',':'))+';      // [minutes after midnight, how much of the loop], from the recording'+o[j:]
sub("water = $('.water'), thread = $('.thread'), dot = $('circle')","line = $('.gone'), lakes = [...document.querySelectorAll('.lake')], dot = $('circle')"); sub("/photos/journal/did-not-suck/","/photos/journal/thousand-island-lake/")
sub("const L = water.getTotalLength(); water.style.strokeDasharray = thread.style.strokeDasharray = L;","const L = line.getTotalLength(); line.style.strokeDasharray = L;")
sub("water.style.strokeDashoffset = thread.style.strokeDashoffset = L * (1 - f); const p = water.getPointAtLength(L * f);","line.style.strokeDashoffset = L * (1 - f); for (const l of lakes) l.classList.toggle('on', f >= +l.dataset.at - .004); const p = line.getPointAtLength(L * f);")
sub("(small ? .30 : .5)","(small ? .27 : .33)"); sub("f = i === tops.length - 1 && k === 1 ? 1 : share(","f = share(")
import os; os.makedirs(P,exist_ok=True); open(P+'index.html','w').write(head+css+o)
if not os.path.exists(P+'story.txt'): open(P+'story.txt','w').write('''// It's magical up there. I can't describe it. (Thousand Island Lake)
// The words here are the ones you wrote on Strava that day. Change them, or write more. Lines that start with // don't show on the page.
//
// A time of day on a line of its own, such as [11:16 am], starts a new place on the walk. Its photo or film fills the side of the page, and the words under it stand beside it.
// Each time has one photo or film:  [photo 0280]  or, for a film without sound,  [clip 0283].  After a colon goes what is in it, for people who can't see it.
// Leave an empty line between paragraphs. A line that starts with "# " is a heading.
// Words before the first time go under the title. Words after [end] go at the very end.

[photo 0281: A deep blue lake between two rocky slopes]

I wanted a long day. A local sports store employee was extremely kind to give me all the details for this hike, and he gave a banger of a route!

[9:55 am]

[photo 0170: A still pool, clear to the stones on the bottom, with trees reflected in it]

The altitude got to me for the first 45 mins, it was also all uphill. But then the body got used to it and I never felt it again.

[11:07 am]

[photo 0273: A dark blue lake under snowy peaks, seen from the rocks above it]

# Garnet Lake

[11:16 am]

[photo 0280: Blue water turning green toward the shore]

[11:18 am]

[photo 0282: Clear shallow water with stones under it]

[11:22 am]

[clip 0283: Crossing a log bridge where the lake runs out over the rocks]

[1:10 pm]

[photo 0303: Pale green water with a strip of rock in it, between trees]

# Shadow Lake

[1:12 pm]

[photo 0304: The lake with two peaks behind it and a fallen trunk in the clear water]
''')
