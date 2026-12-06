// Turns data-* timing attributes into CSS animations, so each scene file only states *when*.
// All times are absolute seconds in the final video.
const $$ = s => [...document.querySelectorAll(s)];
const anim = (el, ...parts) => { if (el) el.style.animation = parts.join(','); };

$$('.scene[data-a]').forEach(s => anim(s, `show ${s.dataset.b - s.dataset.a}s linear ${s.dataset.a}s 1 none`));

// captions: "word word / next *gold" — "/" breaks the line, "*" marks a gold word
$$('.cap[data-t]').forEach(c => {
  let t = +c.dataset.t; const step = +(c.dataset.step || 0.16);
  c.innerHTML = c.textContent.trim().split(/\s+/).map(w => {
    if (w === '/') { t += 0.25; return '<br>'; }
    const gold = w.startsWith('*'); const txt = gold ? w.slice(1) : w;
    const h = `<span style="animation-delay:${t.toFixed(2)}s">${gold ? `<em>${txt}</em>` : txt}</span>`;
    t += step; return h;
  }).join(' ');
});

$$('.st[data-t],.tap[data-t],.guy[data-t]').forEach(e => { e.style.animationDelay = e.dataset.t + 's'; });
$$('.hl[data-on]').forEach(e => anim(e, `fadeIn .3s ${e.dataset.on}s both`, `fadeOut .3s ${e.dataset.off}s forwards`));
$$('.notif[data-on]').forEach(e => anim(e, `slideDown .5s cubic-bezier(.2,.9,.3,1.15) ${e.dataset.on}s both`, `fadeOut .4s ${e.dataset.off}s forwards`));
$$('.ln[data-t]').forEach(e => { e.style.animationDelay = e.dataset.t + 's'; });
$$('.pop[data-t]').forEach(e => anim(e, `popIn .45s cubic-bezier(.2,.9,.3,1.2) ${e.dataset.t}s both`));
$$('.fade[data-t]').forEach(e => anim(e, `fadeIn .4s ${e.dataset.t}s both`));
$$('.phone.in[data-t]').forEach(e => anim(e, `phoneIn .7s cubic-bezier(.2,.8,.2,1) ${e.dataset.t}s both`));

// payment sheet: data-t opens, data-tap presses pay, data-ok shows success
$$('.paywrap').forEach(w => {
  const { t, tap, ok } = w.dataset;
  anim(w.querySelector('.dim'), `fadeIn .4s ${t}s both`);
  anim(w.querySelector('.pay'), `slideUp .55s cubic-bezier(.2,.9,.3,1) ${+t + 0.1}s both`);
  anim(w.querySelector('.b2'), `fadeIn .2s ${tap}s both`);
  anim(w.querySelector('.done'), `fadeIn .25s ${ok}s both`);
  anim(w.querySelector('.done .ok'), `okPop .5s cubic-bezier(.2,1.4,.4,1) ${+ok + 0.1}s both`);
});

$$('.confetti[data-t]').forEach(cf => {
  const cols = [getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#22C55E', '#ffffff', '#4ade80', '#60a5fa', '#f472b6', '#FFD84D'];
  const x = +cf.dataset.x || 540, y = +cf.dataset.y || 1000;
  for (let i = 0; i < 70; i++) {
    const c = document.createElement('div'); c.className = 'conf';
    const a = (i / 70) * Math.PI * 2, r = 380 + ((i * 37) % 320);
    c.style.cssText = `left:${x}px;top:${y}px;background:${cols[i % cols.length]};--x:${Math.cos(a) * r}px;--y:${Math.sin(a) * r + 260}px;--rot:${(i * 47) % 720}deg;animation-delay:${cf.dataset.t}s`;
    cf.appendChild(c);
  }
});

$$('.endc[data-t]').forEach(e => {
  const t = +e.dataset.t;
  anim(e, `fadeIn .4s ${t}s both`);
  anim(e.querySelector('.logo'), `popIn .6s cubic-bezier(.2,.9,.3,1.15) ${t + 0.2}s both`);
  anim(e.querySelector('.line'), `wordIn .5s ${t + 0.6}s both`);
  anim(e.querySelector('.cta'), `popIn .5s ${t + 1.1}s both`);
  anim(e.querySelector('.url'), `fadeIn .5s ${t + 1.5}s both`);
  anim(e.querySelector('.stores'), `fadeIn .5s ${t + 1.8}s both`);
});

// whip-in for the phone at a scene start
$$('.phone.whip[data-t]').forEach(e => anim(e, `whip .38s cubic-bezier(.2,.8,.2,1) ${e.dataset.t}s both`));

// characters: <div class="guy owner|manager|tech l|r" data-mood="shock|happy|cool|relief" data-t>bubble text</div>
const DEFS = `<svg width="0" height="0" style="position:absolute"><defs><pattern id="shmR" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="11" height="11" fill="#fff"/><rect width="5" height="5" fill="#d0262b"/><rect x="5.5" y="5.5" width="5" height="5" fill="#d0262b"/></pattern></defs></svg>`;
document.body.insertAdjacentHTML('afterbegin', DEFS);
const face = mood => {
  const brow = mood === 'shock' ? '<path d="M76 80 Q86 72 95 80M105 80 Q114 72 124 80" stroke="#2a1c12" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
    : '<path d="M77 86 L95 84M105 84 L123 86" stroke="#2a1c12" stroke-width="4.5" fill="none" stroke-linecap="round"/>';
  const eyes = {
    shock: '<circle cx="86" cy="97" r="9" fill="#fff"/><circle cx="114" cy="97" r="9" fill="#fff"/><circle cx="86" cy="98" r="4" fill="#111"/><circle cx="114" cy="98" r="4" fill="#111"/>',
    happy: '<path d="M79 99 Q86 90 93 99M107 99 Q114 90 121 99" stroke="#111" stroke-width="4.5" fill="none" stroke-linecap="round"/>',
    cool: '<rect x="71" y="88" width="26" height="16" rx="6" fill="#111"/><rect x="103" y="88" width="26" height="16" rx="6" fill="#111"/><path d="M97 93 L103 93" stroke="#111" stroke-width="4"/><path d="M75 91 L84 91" stroke="#fff" stroke-width="2.5" opacity=".6"/>',
    relief: '<path d="M79 96 Q86 102 93 96M107 96 Q114 102 121 96" stroke="#111" stroke-width="4.5" fill="none" stroke-linecap="round"/>',
  }[mood];
  const mouth = {
    shock: '<ellipse cx="100" cy="133" rx="7" ry="9" fill="#5a1d16"/>',
    happy: '<path d="M86 128 Q100 146 114 128 Z" fill="#7a2b22"/><path d="M88 129 L112 129 L110 133 L90 133Z" fill="#fff"/>',
    cool: '<path d="M89 132 Q102 139 113 129" stroke="#f1c9a8" stroke-width="4" fill="none" stroke-linecap="round"/>',
    relief: '<path d="M92 132 Q100 137 108 132" stroke="#f1c9a8" stroke-width="4" fill="none" stroke-linecap="round"/>',
  }[mood];
  const extra = mood === 'shock' ? '<path d="M146 70 C140 82 140 90 146 92 C152 90 152 82 146 70Z" fill="#7cc4ff"/>'
    : mood === 'relief' ? '<g fill="#e8eef6" opacity=".95"><circle cx="150" cy="134" r="9"/><circle cx="163" cy="128" r="11"/><circle cx="176" cy="136" r="8"/></g>' : '';
  return brow + eyes + mouth + extra;
};
const guySvg = (who, mood) => {
  const skin = '#e3b083', beardC = '#2a1c12';
  if (who === 'tech') return `<svg viewBox="0 0 200 230">
    <path d="M14 230 C18 192 56 172 100 172 C144 172 182 192 186 230 Z" fill="#1f5fae"/><path d="M84 174 L100 200 L116 174" fill="#fff"/>
    <rect x="86" y="150" width="28" height="26" fill="${skin}"/>
    <g transform="translate(100 104) scale(1.16) translate(-100 -104)"><circle cx="65" cy="108" r="9" fill="${skin}"/><circle cx="135" cy="108" r="9" fill="${skin}"/>
    <ellipse cx="100" cy="106" rx="35" ry="42" fill="${skin}"/>
    <path d="M82 123 C90 116 110 116 118 123 C110 127 90 127 82 123Z" fill="${beardC}"/>
    ${face(mood)}
    <path d="M58 80 C58 42 80 30 100 30 C120 30 142 42 142 80 Z" fill="#f5b301"/><rect x="94" y="30" width="12" height="50" rx="5" fill="#ffd24a"/>
    <rect x="46" y="74" width="108" height="12" rx="6" fill="#e0a000"/></g></svg>`;
  const cloth = who === 'owner' ? 'url(#shmR)' : '#fbfbfb';
  return `<svg viewBox="0 0 200 230">
    <path d="M14 230 C18 192 56 172 100 172 C144 172 182 192 186 230 Z" fill="#fff" stroke="#d9dee6" stroke-width="3"/>
    <path d="M48 80 C44 40 72 18 100 18 C128 18 156 40 152 80 L170 196 C158 204 146 196 138 182 L62 182 C54 196 42 204 30 196 Z" fill="${cloth}" stroke="#cfd5dd" stroke-width="2"/>
    <g transform="translate(100 104) scale(1.16) translate(-100 -104)"><ellipse cx="100" cy="106" rx="35" ry="42" fill="${skin}"/>
    <path d="M65 104 C63 148 84 158 100 158 C116 158 137 148 135 104 C131 130 118 138 100 138 C82 138 69 130 65 104Z" fill="${beardC}"/>
    <path d="M82 123 C90 116 110 116 118 123 C110 127 90 127 82 123Z" fill="${beardC}"/>
    ${face(mood)}
    <path d="M60 88 C60 56 80 46 100 46 C120 46 140 56 140 88 C132 74 118 67 100 67 C82 67 68 74 60 88Z" fill="${cloth}" stroke="#cfd5dd" stroke-width="2"/>
    <ellipse cx="100" cy="52" rx="37" ry="6" fill="none" stroke="#16181d" stroke-width="6"/>
    <ellipse cx="100" cy="60" rx="39" ry="6" fill="none" stroke="#16181d" stroke-width="5.5"/></g></svg>`;
};
$$('.guy').forEach(g => {
  const who = ['owner', 'manager', 'tech'].find(c => g.classList.contains(c));
  const txt = g.textContent.trim();
  g.innerHTML = guySvg(who, g.dataset.mood || 'happy') + (txt ? `<div class="bub">${txt}</div>` : '');
});
