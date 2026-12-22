/* Turns an adventure's story.txt into its page. How to write one is in README.md, under "Adventure Journal". */
{
  const css = document.createElement('style'); css.textContent = `
*{box-sizing:border-box}html{--bar:#0b1024;background:#10131f}
body{margin:0;color:#f3ece0;font:22px/1.62 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif}a{color:inherit}
header{position:relative;height:100vh;min-height:520px}header.plain{height:52vh;min-height:320px}header img{width:100%;height:100%;object-fit:cover;object-position:50% 72%;display:block}
header::after{content:"";position:absolute;inset:0;background:linear-gradient(rgb(6 14 40/.42),transparent 55%)}
header div{position:absolute;z-index:1;left:0;right:0;top:15vh;padding:0 22px;text-align:center;text-shadow:0 1px 14px rgb(6 14 40/.45)}
h1{margin:0;font-weight:400;font-size:clamp(46px,7vw,104px);line-height:1.02;text-wrap:balance}header p{margin:16px 0 0;font-size:clamp(19px,1.7vw,24px)}
main{padding:clamp(56px,11vh,120px) 0 14vh}main>p,main>h2,main>figure{width:min(680px,100% - 44px);margin:0 auto 1.15em;text-wrap:pretty}
main>h2{font-weight:400;font-size:34px;line-height:1.2;margin-top:1.6em;margin-bottom:.5em}
main>figure{width:min(1080px,100%);margin:3.2em auto}main>figure.tall{width:min(560px,100% - 44px)}main img{display:block;width:100%;height:auto;background:#1b2030}
figcaption{margin-top:10px;font-size:17px;line-height:1.4;color:#c3bdc4}@media(max-width:1124px){figure:not(.tall) figcaption{padding:0 22px}}
html #mark{position:absolute}body{position:relative}main>p.end{margin-top:3.6em}@media(max-width:820px){body{font-size:20px}header{height:82vh}}`; document.head.append(css);
  const main = document.querySelector('main'), at = main.dataset.photos, el = (t, text) => { const e = document.createElement(t); if (text) e.textContent = text; return e; };
  const picture = (name, big) => { const i = el('img'); i.src = `${at}${name}-1600.jpg`; if (big) { i.srcset = `${at}${name}-1600.jpg 1600w, ${at}${name}-2400.jpg 2400w`; i.sizes = '100vw'; } return i; };
  fetch('story.txt', { cache: 'no-cache' }).then(r => { if (!r.ok) throw r.status; return r.text(); }).then(text => {
    const [top, ...rest] = text.replace(/\r/g, '').trim().split(/\n\s*\n/), lines = top.split('\n').map(l => l.trim()), head = el('header'), words = el('div'), cover = lines.map(l => /^\[cover (\S+?)\]$/i.exec(l)).find(Boolean);
    const [title, under] = lines.filter(l => !/^\[cover/i.test(l)); if (cover) { const i = picture(cover[1], true); i.alt = ''; head.append(i); } else head.className = 'plain';
    words.append(el('h1', title)); if (under) words.append(el('p', under)); head.append(words); main.before(head);
    for (const part of rest) {
      const s = part.trim(), p = /^\[photo ([^\s:\]]+)(?::\s*([^\]]*))?\]$/i.exec(s); if (!s) continue;
      if (p) { const f = el('figure'), i = picture(p[1]); i.alt = p[2] || ''; i.loading = 'lazy'; i.onload = () => { if (i.naturalHeight > i.naturalWidth) f.className = 'tall'; }; f.append(i); if (p[2]) f.append(el('figcaption', p[2])); main.append(f); }
      else if (s.startsWith('# ')) main.append(el('h2', s.slice(2))); else main.append(el('p', s.replace(/\s*\n\s*/g, ' ')));
    }
    const end = el('p'), a = el('a', 'Pick another adventure'); end.className = 'end'; a.href = '/journal/'; end.append(a); main.append(end);
  }).catch(() => { const p = el('p', 'The story didn’t load. Reload the page to try again.'); main.append(p); });
}
