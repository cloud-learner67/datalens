'use strict';
const $ = id => document.getElementById(id);
const {dates, rates, retrieved, inactive} = JSON.parse($('historyData').textContent);
const codes = Object.keys(rates).sort();
const last = dates.length - 1;
const names = new Intl.DisplayNames('en', {type:'currency'});
const name = c => ({CNY:'Chinese Yuan Renminbi', SGD:'Singapore Dollar', USD:'US Dollar'}[c] || names.of(c));
const label = c => c + ' · ' + name(c);
const defaults = ['SGD','USD','EUR','JPY','MYR','CNY'];
const number = n => n.toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2});
const money = (n,currency) => n.toLocaleString('en-US', {style:'currency', currency, currencyDisplay:'code'});
const pct = n => (n > 0 ? '+' : '') + number(n) + '%';
const quote = n => n.toLocaleString('en-US',{maximumSignificantDigits:6});
const palette = ['#086c70','#3f63ac','#976518','#b44a50','#774ca3','#287841'];
function colour(c) {
  const i = defaults.indexOf(c);
  return i >= 0 ? palette[i] : `hsl(${codes.indexOf(c)*137.508} 53% 40%)`;
}
function onOrBefore(day) {
  let i = last;
  while (i >= 0 && dates[i] > day) i--;
  return i;
}
function anniversary(years) {
  if (!years) return 0;
  return onOrBefore((Number(dates[last].slice(0,4))-years) + dates[last].slice(4));
}
function cross(from,to,i) {
  return rates[from][i] && rates[to][i] ? rates[to][i]/rates[from][i] : null;
}
function convert() {
  const amount = $('amount').valueAsNumber, a = $('home').value, b = $('destination').value;
  const when = $('when');
  $('travel').textContent = '';
  if (!when.value || !when.validity.valid || !amount || !$('amount').validity.valid) {
    $('conversion').textContent = `Enter a positive amount up to one trillion and a date from ${dates[0]} to ${dates[last]}.`;
    return;
  }
  let i = onOrBefore(when.value);
  while (i >= 0 && !cross(a,b,i)) i--;
  if (i < 0) {
    $('conversion').textContent = 'No shared rate on or before this date. Choose a later date.';
    return;
  }
  const before = amount * cross(a,b,i), now = amount * cross(a,b,last);
  const change = now - before;
  const difference = money(Math.abs(change),b);
  const rounded = difference === money(0,b);
  const direction = change > 0 ? 'more' : 'less';
  const sentence = rounded
    ? `For ${money(amount,a)}, the difference in ${name(b)} rounds to ${difference}.`
    : `Exchanging ${money(amount,a)} on ${dates[last]} gives you ${difference} ${direction} than on ${dates[i]}.`;
  const bars = [['Then',i,before], ['Latest',last,now]].map(([title,day,value]) =>
    `<div class="amount-row"><span>${title} · ${dates[day]}</span><strong>${money(value,b)}</strong></div>
     <div class="amount-track" aria-hidden="true"><div style="width:${100*value/Math.max(before,now)}%"></div></div>`
  ).join('');
  $('conversion').innerHTML = `<div class="comparison"><div>${bars}</div>
    <div class="tile difference">Change in converted amount<strong>${pct(change/before*100)}</strong>
    ${rounded ? difference : difference+' '+direction}</div></div>` + sentence + (dates[i] === when.value ? '' :
      `<p class="note">No shared quote on ${when.value}. The last shared observation was ${dates[i]}.</p>`);
  $('travel').textContent = sentence;
}

// Natural Earth ADM0_A3 keys, present-day principal currency areas.
// Include selected shared tenders. No inference from pegs or geography.
const areas = {
  EUR:'AUT BEL BGR HRV CYP EST FIN FRA DEU GRC IRL ITA LVA LTU LUX MLT NLD PRT SVK SVN ESP MNE KOS ATF',
  USD:'USA PRI ECU SLV PAN TLS', DKK:'DNK GRL', CHF:'CHE', GBP:'GBR',
  JPY:'JPN', SGD:'SGP', MYR:'MYS', CNY:'CHN', AUD:'AUS', NZD:'NZL',
  BRL:'BRA', CAD:'CAN', CZK:'CZE', HKD:'HKG', HUF:'HUN', IDR:'IDN',
  ILS:'ISR', INR:'IND', ISK:'ISL', KRW:'KOR', MXN:'MEX', NOK:'NOR',
  PHP:'PHL', PLN:'POL', RON:'ROU', SEK:'SWE', THB:'THA', TRY:'TUR', ZAR:'ZAF'
};
const byCountry = {};
for (const [code,list] of Object.entries(areas)) {
  for (const country of list.split(' ')) byCountry[country] = code;
}
const regions = document.querySelectorAll('[data-country]');
for (const region of regions) {
  const show = () => $('mapInfo').textContent = region.getAttribute('aria-label');
  region.onpointerenter = region.onclick = show;
}
const bands = {
  losses: ['#922944','#d45c59','#f7b6a3'],
  gains: ['#00534e','#099582','#8adac1'],
  flat: '#ffdf88', benchmark: '#3c4499', unavailable: '#bbc6d0'
};
function mapFill(c,n) {
  if (c === ref) return bands.benchmark;
  if (n == null) return bands.unavailable;
  if (n === 0) return bands.flat;
  const size = Math.abs(n);
  return (n < 0 ? bands.losses : bands.gains)[size > 30 ? 0 : size >= 10 ? 1 : 2];
}
function paintMap(changes) {
  const key = (title,colors,labels) => `<div><b>${title}</b>${labels.map((text,i) =>
    `<span><i style="background:${colors[i]}"></i>${text}</span>`).join('')}</div>`;
  $('mapKey').innerHTML =
    key('Depreciation',bands.losses,['Below −30%','−30% to −10%','Above −10% to below 0%']) +
    key('Appreciation',bands.gains,['Above +30%','+10% to +30%','Above 0% to below +10%']) +
    key('Other areas',[bands.benchmark,bands.flat,bands.unavailable],[ref+' benchmark','Unchanged (0%)','Unavailable']);
  $('mapInfo').textContent = 'Select a country to see its currency movement.';
  for (const region of regions) {
    const c = byCountry[region.dataset.country], n = changes[c];
    region.setAttribute('fill', mapFill(c,n));
    const detail = n == null ? 'Unavailable' : pct(n);
    region.setAttribute('aria-label', [region.dataset.name, c ? label(c) : 'No mapped currency',
      c === ref ? 'Benchmark · '+detail : detail].join(' · '));
  }
}

let ref, start, selected, frames, mode = 'Race', timer;
const index = (c,i) => 100 * (cross(c,ref,i) / cross(c,ref,start));
const movement = (c,i) => index(c,i) - 100;
const performance = (c,i) => c === ref ? '0% benchmark' : pct(movement(c,i));
const compare = (a,b) => index(b,last)-index(a,last) || a.localeCompare(b);
function monthly() {
  const ends = new Map();
  for (let i = start+1; i <= last; i++) {
    if (selected.every(c => rates[c][i])) ends.set(dates[i].slice(0,7),i);
  }
  return [start,...ends.values()];
}
function monthNumber(i) {
  return Number(dates[i].slice(0,4))*12 + Number(dates[i].slice(5,7));
}
function coverage(c) {
  const first = rates[c].findIndex(Boolean);
  const missing = rates[c].slice(first).filter(v => v == null).length;
  return 'since ' + dates[first] + (missing ? ` · ${missing} missing quotes` : '');
}
function refresh() {
  pause();
  ref = $('ref').value;
  const years = Number($('period').value);
  start = anniversary(years);
  const valid = start >= 0 && rates[ref][start] != null;
  const chosen = codes.filter(c => $('pick'+c).checked);
  const eligible = valid ? codes.filter(c => rates[c][start] != null).sort(compare) : [];
  selected = eligible.filter(c => chosen.includes(c) || c === ref);
  frames = valid ? monthly() : [];
  const changes = Object.fromEntries(eligible.map(c => [c,movement(c,last)]));
  const span = `Against ${ref} · ${dates[start] || 'Before archive'} to ${dates[last]}`;
  const problem = valid ? '' : `No ${ref} rate at the requested start. First quote ${dates[rates[ref].findIndex(Boolean)]}. Choose a shorter period or another reference.`;
  $('span').textContent = span + ' ' + problem;
  $('basis').textContent = valid
    ? `Each percentage shows the total change in a currency’s value against ${name(ref)} (${ref}) since ${dates[start]}. A gain of 5% means one unit converts to 5% more ${ref} than on that date. ${ref} is the benchmark, so it shows 0% when compared with itself.`
    : span;
  $('selection').textContent = `Choose currencies · ${chosen.length} selected · reference always included`;
  const excluded = chosen.filter(c => !eligible.includes(c));
  $('limitations').textContent = problem || (excluded.length ? 'No starting quote for ' + excluded.join(', ') + '. Excluded for this period. See rankings for coverage.' : '');
  if (valid) {
    const skipped = monthNumber(last)-monthNumber(start)+1-new Set(frames.map(monthNumber)).size;
    if (skipped) {
      $('limitations').textContent += ` Skipped ${skipped} months without a common rate. All charts use the remaining shared observations.`;
    }
  }
  paintMap(changes);
  $('quote').textContent = ref + ' per unit · latest';
  $('rankNote').textContent = span + '. All available currencies, including the reference.';
  $('ranking').innerHTML = [...eligible,...codes.filter(c => !eligible.includes(c))].map(c => {
    const status = !valid ? 'Reference unavailable' : changes[c] == null ? 'Missing start' : 'Eligible';
    return '<tr>' + [label(c),quote(cross(c,ref,last)),dates[start] || '—',dates[last],
      changes[c] == null ? '—' : pct(changes[c]),status + ' · ' + coverage(c)].map(v => '<td>'+v+'</td>').join('') + '</tr>';
  }).join('');
  insights(eligible.filter(c => c !== ref),changes,years);
  draw();
}
function insights(list,changes,years) {
  if (!list.length) {
    $('insights').textContent = `0 currencies compared. The ${name(ref)} has no starting rate for this period. Try a shorter period or a different benchmark.`;
    return;
  }
  const best = list[0], worst = list.at(-1);
  const count = direction => list.filter(c => Math.sign(changes[c]) === direction).length;
  const excluded = codes.filter(c => c !== ref && changes[c] == null);
  const finding = (title,c) => `<div class="tile">${title}<strong>${pct(changes[c])}</strong>${label(c)}</div>`;
  const notes = [
    `<p><b>${list.length} currencies</b> compared with the ${label(ref)} from ${dates[start]} to ${dates[last]}. This includes all eligible currencies, even those outside your chart selection.</p>`,
    `<div class="grid">${finding('Strongest performance',best)}${finding('Weakest performance',worst)}</div>`,
    `<div class="counts"><span><b>${count(1)}</b> gained value</span><span><b>${count(-1)}</b> lost value</span><span><b>${count(0)}</b> stayed level</span></div>`
  ];
  if (excluded.length) {
    notes.push(`<p class="note">Missing rates on ${dates[start]} ruled out ${excluded.length} of the ${codes.length-1} other currencies. These were ${excluded.map(name).join(', ')}.</p>`);
  }
  const other = anniversary(years === 1 ? 10 : 1);
  const moves = list.filter(c => other >= 0 && cross(c,ref,other)).map(c => {
    const alt = 100*(cross(c,ref,last)/cross(c,ref,other)-1);
    return {c,alt,gap:Math.abs(alt-changes[c])};
  }).sort((a,b) => b.gap-a.gap);
  if (moves.length) {
    const {c,alt} = moves[0];
    notes.push(`<p><b>${name(c)} showed the biggest difference between periods.</b><br>
      ${label(c)} moved <b>${pct(alt)}</b> since ${dates[other]} and <b>${pct(changes[c])}</b> since ${dates[start]}. Both comparisons end on ${dates[last]}.</p>`);
  }
  $('insights').innerHTML = notes.join('');
}

function pause() {
  clearInterval(timer);
  timer = null;
  $('play').textContent = 'Play';
}
function showFrame() {
  const i = frames[Number($('timeline').value)];
  $('date').textContent = dates[i];
  $('timeline').setAttribute('aria-valuetext', dates[i]);
  [...selected].sort((a,b) => index(b,i)-index(a,i) || a.localeCompare(b)).forEach((c,rank) => {
    const row = $('row'+c), value = movement(c,i);
    row.style.transform = `translateY(${rank*52}px)`;
    row.querySelector('.bar').style.transform = `scaleX(${value / ceiling})`;
    row.querySelector('b').textContent = pct(value);
  });
}
let ceiling;
function draw() {
  pause();
  $('race').hidden = mode !== 'Race' || !frames.length;
  $('plot').replaceChildren();
  if (!frames.length) return;
  const values = selected.flatMap(c => frames.map(i => movement(c,i)));
  const max = Math.max(...values), min = Math.min(...values);
  const extent = Math.max(1, max, -min);
  const step = 10 ** Math.floor(Math.log10(extent)) / 2;
  if (mode === 'Race') {
    ceiling = Math.ceil(extent / step) * step;
    $('minimum').textContent = '-' + ceiling + '%';
    $('maximum').textContent = '+' + ceiling + '%';
    $('timeline').max = frames.length-1;
    $('timeline').value = $('timeline').max;
    $('bars').style.height = selected.length*52+'px';
    $('bars').innerHTML = selected.map(c => `<div class="row" id="row${c}"><span><strong>${c}${c === ref ? ' · Benchmark' : ''}</strong><br>${name(c)}</span><div class="track"><div class="bar" style="background:${colour(c)}"></div></div><b></b></div>`).join('');
    showFrame();
  } else {
    const individual = mode === 'Individual';
    const groups = individual ? selected.map(c => [c]) : [selected];
    const width = individual ? 360 : Math.max(335, $('plot').clientWidth);
    const height = individual ? 212 : 350;
    // Round the interval up to a readable multiple shared by every panel.
    const target = Math.max(1,max-min) / (individual ? 5 : 8);
    const unit = 10 ** Math.floor(Math.log10(target));
    const interval = [1,2,2.5,5,10].find(n => n*unit >= target) * unit;
    const firstTick = min === max ? -1 : Math.floor(min/interval);
    const lastTick = min === max ? 1 : Math.ceil(max/interval);
    const ticks = Array.from({length:lastTick-firstTick+1}, (_,i) => (firstTick+i)*interval);
    const lower = firstTick*interval, upper = lastTick*interval;
    const times = frames.map(i => Date.parse(dates[i]));
    const x = k => 58+(width-71)*(times[k]-times[0])/(times.at(-1)-times[0] || 1);
    const y = v => 15+(height-49)*(upper-v)/(upper-lower);
    function chart(group) {
      const legend = group.map(c => `<span><i style="background:${colour(c)}"></i>${individual ? label(c) : c} <b>${performance(c,last)}</b></span>`).join('');
      const lines = group.map(c => {
        const path = frames.map((i,k) => (k && monthNumber(i)-monthNumber(frames[k-1]) <= 1 ? 'L':'M') + x(k).toFixed(2)+' '+y(movement(c,i)).toFixed(2)).join(' ');
        return `<path d="${path}" stroke="${colour(c)}" stroke-width="2.4" fill="none" ${c === ref ? 'stroke-dasharray="6 4"' : ''}/>`;
      }).join('');
      const axis = ticks.map(v => `<text x="1" y="${y(v)+4}">${v>0?'+':''}${Number(v.toFixed(2))}%</text><path d="M58 ${y(v)}H${width-13}" stroke="${v===0?'#556576':'#d5dedf'}" stroke-dasharray="4 3"/>`).join('');
      return `<div><div class="latest">Latest · ${dates[last]} · Change since ${dates[start]}</div><div class="legend">${legend}</div><svg viewBox="0 0 ${width} ${height}" font-size="12" aria-label="Percentage change against ${ref} for ${group.join(', ')}">${axis}${lines}
        <text x="58" y="${height-8}">${dates[start]}</text><text text-anchor="end" x="${width-13}" y="${height-8}">${dates[last]}</text>
        <path class="cursor" stroke="#647b85"/></svg><div class="note reading">Hover or tap for monthly rates.</div></div>`;
    }
    $('plot').innerHTML = `<div class="${individual?'grid':''}">${groups.map(chart).join('')}</div>`;
    $('plot').querySelectorAll('svg').forEach((svg,g) => {
      svg.onpointermove = svg.onpointerdown = event => {
        const rect = svg.getBoundingClientRect();
        const pos = (event.clientX-rect.left)*width/rect.width;
        const k = frames.reduce((best,_,j) => Math.abs(x(j)-pos)<Math.abs(x(best)-pos)?j:best,0);
        const i = frames[k];
        svg.querySelector('.cursor').setAttribute('d',`M${x(k)} 10V${height-34}`);
        svg.nextElementSibling.innerHTML = '<b>'+(i === last ? 'Latest' : 'Historical')+' · '+dates[i]+'</b>' + groups[g].map(c =>
          `<br>${c} · ${performance(c,i)} · ${quote(cross(c,ref,i))} ${ref} per ${c}`).join('');
      };
    });
  }
}
$('play').onclick = () => {
  if (timer) return pause();
  const slider = $('timeline');
  if (slider.value === slider.max) slider.value = 0;
  showFrame();
  $('play').textContent = 'Pause';
  timer = setInterval(() => {
    slider.stepUp();
    showFrame();
    if (slider.value === slider.max) pause();
  },450);
};
$('restart').onclick = () => {
  pause();
  $('timeline').value = 0;
  showFrame();
};
$('timeline').oninput = () => { pause(); showFrame(); };
$('modes').onclick = event => {
  if (event.target.tagName !== 'BUTTON') return;
  mode = event.target.textContent;
  for (const b of $('modes').children) b.setAttribute('aria-pressed', b === event.target);
  draw();
};
for (const [id,value] of [['home','SGD'],['destination','JPY'],['ref','SGD']]) {
  for (const c of codes) $(id).add(new Option(label(c),c));
  $(id).value = value;
}
$('choices').innerHTML = codes.map(c => `<label><input type="checkbox" id="pick${c}">${label(c)}</label>`).join('');
$('reset').onclick = () => {
  codes.forEach(c => $('pick'+c).checked = defaults.includes(c));
  refresh();
};
$('choices').onchange = $('settings').onchange = refresh;
$('when').min = dates[0];
$('when').max = dates[last];
$('when').value = dates[anniversary(10)];
$('machine').oninput = convert;
const singapore = new Intl.DateTimeFormat('en-SG', {
  timeZone:'Asia/Singapore', day:'numeric', month:'short', year:'numeric',
  hour:'2-digit', minute:'2-digit', second:'2-digit', hourCycle:'h23'
});
$('asof').innerHTML = `<div>Latest ECB observation<strong>${dates[last]}</strong></div>
  <div>Data retrieved in Singapore time<strong>${singapore.format(new Date(retrieved))} SGT</strong></div>
  <div>Currencies<strong>${codes.length} including EUR</strong></div>`;
$('source').textContent = `${dates.length.toLocaleString('en')} publication dates from ${dates[0]} through ${dates[last]}. Retrieved ${retrieved} (UTC).`;
$('inactive').textContent = 'No quote on the latest date, including retired and suspended series: ' + inactive.join(', ') + '.';
convert();
$('reset').click();
