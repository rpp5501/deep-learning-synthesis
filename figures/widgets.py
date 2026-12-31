"""Interactive experiments and image descriptions. Both state results, so they are reviewed content."""

EXPERIMENT = """<details class="experiment"><summary>Try it · Change the last measurement</summary>
<p>Leave the scores fixed. Predict the three answers before moving the slider.</p>
<label for="last">Last value <strong id="value">6</strong></label>
<input id="last" type="range" min="0" max="16" value="6" step="1">
<output for="last" id="reads" aria-live="polite">Copier 4 · Mean 4 · Attention 4</output>
<script>
const last = document.getElementById('last');
function updateRead() {
  const x = Number(last.value);
  document.getElementById('value').textContent = x;
  document.getElementById('reads').textContent =
    'Copier 4 · Mean ' + ((6+x)/3).toFixed(2) + ' · Attention ' + ((8+2*x)/5).toFixed(2);
}
last.addEventListener('input',updateRead);
updateRead();
</script></details>"""


COOLING = """<details class="experiment"><summary>Try it · Cool the same head twice</summary>
<p>Which read will move as the temperature falls? Compare the two value columns.</p>
<label for="tau">Temperature <strong id="heat">1.00</strong></label>
<input id="tau" type="range" min="0.25" max="2" step="0.05" value="1">
<output for="tau" id="effect" aria-live="polite"></output>
<script>
const tau = document.getElementById('tau');
function compareReads() {
  const t = Number(tau.value);
  const a = 1 / (2 + 2 ** (-1/t));
  document.getElementById('heat').textContent = t.toFixed(2);
  document.getElementById('effect').textContent =
    'Each outer weight ' + a.toFixed(3) + ' · Last value 6 gives 4.000 · Last value 9 gives ' +
    (4 + 3*a).toFixed(3);
}
tau.addEventListener('input', compareReads);
compareReads();
</script></details>"""


SCALING = """<details class="experiment"><summary>Try it · Double the input</summary>
<p>Will both residual coordinates scale together? Watch the weight on the first record in head two.</p>
<label for="scale-x">Input multiplier <strong id="multiple">1.00</strong></label>
<input id="scale-x" type="range" min="0" max="2" step="0.05" value="1">
<output id="residuals" for="scale-x" aria-live="polite"></output>
<script>
const scaleX = document.getElementById('scale-x');
function compareResiduals() {
  const s = Number(scaleX.value);
  const mass = 2 ** (s*s);
  const weight = 1 / (1+2*mass);
  const second = s * (1+7*mass) * weight;
  const pair = (a,b) => '(' + a.toFixed(3) + ', ' + b.toFixed(3) + ')';
  document.getElementById('multiple').textContent = s.toFixed(2);
  document.getElementById('residuals').textContent =
    'Frozen ' + pair(2*s,7*s) + ' · Recomputed ' + pair(5*s-second,4*s+second) +
    ' · First weight ' + weight.toFixed(3);
}
scaleX.addEventListener('input', compareResiduals);
compareResiduals();
</script></details>"""


FORK = """<details class="experiment"><summary>Try it · Move the first fork</summary>
<p>Keep the second choices fixed. Where do AA and BA exchange places?</p>
<label for="fork">Probability of A first <strong id="first-a">0.60</strong></label>
<input id="fork" type="range" min="0" max="100" value="60" step="1">
<output id="leaves" for="fork" aria-live="polite"></output>
<script>
const fork = document.getElementById('fork');
function moveFork() {
  const n = Number(fork.value);
  const paths = {AA:55*n, AB:45*n, BA:90*(100-n), BB:10*(100-n)};
  const greedy = n >= 50 ? 'AA' : 'BA';
  const best = paths.AA > paths.BA ? 'AA' : 'BA';
  document.getElementById('first-a').textContent = (n/100).toFixed(2);
  document.getElementById('leaves').textContent =
    Object.entries(paths).map(([key,v]) => key+' '+(v/10000).toFixed(4)).join(' · ') +
    ' — Greedy ' + greedy + (n === 50 ? ' (tie broken toward A)' : '') + ' · Best ' + best;
}
fork.addEventListener('input', moveFork);
moveFork();
</script></details>"""


PACKET = """<details class="experiment"><summary>Try it · Move the packet boundary</summary>
<p>Keep four inputs. Predict which keys the first new query can read.</p>
<label for="prefixLength">Saved positions <strong id="savedCount">2</strong></label>
<input id="prefixLength" type="range" min="0" max="3" value="2" step="1">
<output id="packetRows" for="prefixLength" aria-live="polite"></output>
<script>
const prefixLength = document.getElementById('prefixLength');
function showPacket() {
  const p = Number(prefixLength.value);
  document.getElementById('savedCount').textContent = p;
  const out = document.getElementById('packetRows');
  out.replaceChildren();
  for (let i = 0; i < 4-p; i++) {
    const row = document.createElement('p');
    const keys = [0,1,2,3];
    row.textContent = 'Query ' + (p+i) + ' · Correct keys ' + keys.slice(0,p+i+1).join(', ')
      + ' · Upper-left keys ' + keys.slice(0,i+1).join(', ');
    out.append(row);
  }
  out.append('Missing pairs ' + p*(4-p) + ' · Cache before append ' + 256*p + ' bytes');
}
prefixLength.addEventListener('input', showPacket);
showPacket();
</script></details>"""


ROUTE = """<details class="experiment"><summary>Try it · Exchange the slips</summary>
<p>Keep the scores fixed. Which letter will come back with a different number?</p>
<label>Arrival <select id="arrival"><option value="abcd">a b c d</option>
<option value="cbad">c b a d</option></select></label>
<label>Policy <select id="policy"><option value="drop">Drop</option>
<option value="retry">Retry</option><option value="all">No limit</option></select></label>
<output id="dispatch" for="arrival policy" aria-live="polite"></output>
<script>
(() => {
  const arrival = document.getElementById('arrival'), policy = document.getElementById('policy');
  function route() {
    const x = {a:2,b:4,c:6,d:9}, order = [...arrival.value];
    const a = order.filter(id => x[id] <= 7), b = order.filter(id => x[id] > 7);
    const waiting = policy.value === 'all' ? [] : a.splice(2);
    if (policy.value === 'retry') b.push(...waiting.splice(0,2-b.length));
    const results = Object.keys(x).map(id => id+' = '+x[id]*(a.includes(id)?2:b.includes(id)?3:1));
    document.getElementById('dispatch').textContent =
      'A takes '+a.join(', ')+'. B takes '+b.join(', ')+'. Bypass: '+(waiting.join(', ')||'none')+
      '. In letter order: '+results.join(', ')+'.';
  }
  arrival.addEventListener('change',route);
  policy.addEventListener('change',route);
  route();
})();
</script></details>"""


BUOY = """<details class="experiment"><summary>Try it · Change the tide record</summary>
<p>Keep the keys fixed. Which reader can detect the change at query one?</p>
<label for="tide">Change to the first reading <strong id="delta">0</strong></label>
<input id="tide" type="range" min="-2" max="2" value="0" step="1">
<output id="transmission" for="tide" aria-live="polite"></output>
<script>
function changeTide() {
  const d = Number(document.getElementById('tide').value);
  const v = [2+d, 4-2*d, 6+d];
  const k = [0, Math.log(2), Math.log(4)];
  function read(weights) {
    const total = weights.reduce((s,w,i) => s+w*v[i], 0);
    return (total/weights.reduce((s,w) => s+w, 0)).toFixed(3);
  }
  document.getElementById('delta').textContent = d;
  document.getElementById('transmission').textContent =
    'Readings '+v.join(', ')+' · Degree one '+read(k.map(x => 1+x))
    +' · Exponential '+read(k.map(Math.exp));
}
document.getElementById('tide').addEventListener('input', changeTide);
changeTide();
</script></details>"""


SEATS = """<details class="experiment"><summary>Try it · Move both copies of go</summary>
<p>Read values 0 and 1. Which move will change the second weight?</p>
<label for="origin">First seat <strong id="seat">0</strong></label>
<input id="origin" type="range" min="0" max="6" value="0" step="1">
<output id="moved" for="origin" aria-live="polite"></output>
<script>
function shiftSeats() {
  const m = Number(document.getElementById('origin').value);
  const rows = [[2,0],[1,1],[0,0],[1,-1]];
  const [x,y] = rows[m%4], [u,v] = rows[(m+1)%4];
  const earlier = x*u+y*v, later = u*u+v*v;
  const weight = gap => (1/(1+Math.exp(-gap))).toFixed(3);
  document.getElementById('seat').textContent = m;
  document.getElementById('moved').textContent =
    'Seats '+m+' and '+(m+1)+' · Additive scores ('+earlier+', '+later+') · Second weight '
    + weight(later-earlier)+' · Rotary '+weight(1)+' · Linear penalty '+weight(0.5);
}
document.getElementById('origin').addEventListener('input', shiftSeats);
shiftSeats();
</script></details>"""


STRUCTURES = """<details class="experiment"><summary>Try it · Move the 9</summary>
<p>Exchange the 2 and the 9. Predict the answer before choosing what moves with them.</p>
<label>Records <select id="slips"><option value="old">Original card</option>
<option value="all">Move complete records</option>
<option value="values">Move values alone</option></select></label>
<label>Query <select id="direction"><option value="1">Top</option>
<option value="-1">Bottom</option><option value="0">Neither</option></select></label>
<output for="slips direction" id="patchRead" aria-live="polite"></output>
<script>
(() => {
  const slips = document.getElementById('slips'), word = document.getElementById('direction');
  function read() {
    const values = slips.value === 'old' ? [2,4,6,9] : [9,4,6,2];
    const keys = slips.value === 'all' ? [-1,1,-1,1] : [1,1,-1,-1];
    const votes = keys.map(k => k * Number(word.value) > 0 ? 3 : 1);
    const total = votes.reduce((a,b) => a+b);
    const sum = votes.reduce((a,b,i) => a+b*values[i], 0);
    document.getElementById('patchRead').textContent =
      'Values ' + values.join(', ') + ' · Votes ' + votes.join(', ') +
      ' · Read ' + sum + '/' + total + ' = ' + (sum/total).toFixed(3);
  }
  slips.onchange = word.onchange = read;
  read();
})();
</script></details>"""

ALT = {
    "crease": "All three patches have mean two. Only the vertical crease changes the right minus left mean.",
    "seams": "The middle four pixels cross both seams and become 5.25. The corners remain 2, 4, 6 and 9.",
    "strings": "The 9 reaches the third slip in one round and the second slip after two rounds.",
    "words": "The top query gives each top patch three eighths and each bottom patch one eighth. Bottom reverses them.",
    "drawer": "Exponentials 32 and 8 above 1 and 16 give first diagonal probabilities 4/5 by row and 32/33 by column.",
    "frozen": ("A shared square value matrix W occurs on the three diagonal blocks, with zeros elsewhere. "
               "After mixing, the first block column is 2W/5, W/5, 2W/5. All nine blocks now contribute."),
    "temperature": ("Cooling from 1 to 0.5 changes weights from (2,1,2)/5 to (4,1,4)/9. "
                    "The read stays at 4 with 6 last, but rises from 5.20 to 5.33 with 9 last."),
    "bias": ("Two queries read three records. Adding a query bias changes the first "
             "probability row from (2,1,2)/5 to (4,1,4)/9 while both means equal four."),
    "segments": ("Go home takes seven characters including the space or two words, IDs 3 and 4. "
                 "The tables have ten and six rows respectively, each eight features wide."),
    "counts": ("After START, go and home, the counts over go, home and STOP are "
               "(3,0,0), (1,1,2) and (0,0,1). Divide each row by its own total."),
    "shifted": ("Inputs begin with START and targets end with STOP. The three messages have 3, 2 and "
                "3 scored positions. Each real query can read only its prefix including itself."),
    "paths2": ("The first fork favors A at 0.60. The four leaves AA, AB, BA and BB have "
               "probabilities 0.33, 0.27, 0.36 and 0.04. Greedy AA loses to BA."),
    "phasegrid": ("Sixteen positions by eight features. Four cosine-sine pairs turn at 1, 0.1, 0.01 "
                  "and 0.001 radians per position. At position 15 the slowest sine is about 0.015."),
    "stretch": ("Halving the rotation rate moves the score at gap two from minus one to zero. "
                "The first full return moves from gap four to eight."),
    "groups": ("Four query heads use four, two or one key-value lists. With four tokens and "
               "two coordinates per key and per value the lists hold 64, 32 or 16 scalars."),
    "patterns": ("Eight causal rows contain 36 pairs. A window of three keeps 21. "
                 "Giving rows three through seven access to key zero raises this to 26."),
    "kernel": ("All three reads start at four. At query one exponential attention gives 4.857, "
               "the cubic approximation 4.823 and the linear approximation 4.546."),
    "gates": ("ReLU and SiLU with signals of opposite signs. At gate input minus one ReLU is zero "
              "and the products are minus 0.269 for signal one and plus 0.269 for signal minus one."),
    "tworeads": ("At go the first head weights START and go by one quarter and three quarters. "
                 "The second weights both equally. In units of a their joined read is (1, 0.5, 0, -1)."),
    "offsetmask": ("With two saved positions, the new queries need keys 0 through 2 and 0 through 3. "
                   "The upper-left triangle admits only key 0 and keys 0 through 1 respectively."),
    "contexts": ("Predict home from the prefix, from a masked slot with both neighbors, or from the "
                 "target prefix and a source message. Cross-attention reads source keys and values."),
}
