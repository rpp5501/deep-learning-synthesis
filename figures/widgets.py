"""Interactive experiments and image descriptions. Both state results, so they are reviewed content."""

EXPERIMENT = """<details class="experiment"><summary>Try it · Change one measurement</summary>
<p>Leave the scores fixed. Predict the three answers before moving the slider.</p>
<label>Measurement <select id="which"><option value="0">First</option>
<option value="1">Middle</option><option value="2" selected>Last</option></select></label>
<label for="reading">Value <strong id="value">6</strong></label>
<input id="reading" type="range" min="0" max="16" value="6" step="1">
<output for="which reading" id="reads" aria-live="polite"></output>
<script>
(() => {
  const which = document.getElementById('which'), reading = document.getElementById('reading');
  function read() {
    const v = [2,4,6];
    v[Number(which.value)] = Number(reading.value);
    document.getElementById('value').textContent = reading.value;
    document.getElementById('reads').textContent = 'Values ' + v.join(', ') + ' · Copier ' + v[1]
      + ' · Mean ' + ((v[0]+v[1]+v[2])/3).toFixed(2)
      + ' · Attention ' + ((2*v[0]+v[1]+2*v[2])/5).toFixed(2);
  }
  which.addEventListener('change', () => { reading.value = [2,4,6][Number(which.value)]; read(); });
  reading.addEventListener('input', read);
  read();
})();
</script></details>"""


COOLING = """<details class="experiment"><summary>Try it · Cool the same head twice</summary>
<p>Which read will move as the temperature falls? Compare the two value columns.</p>
<label for="tau">Temperature <strong id="heat">1.00</strong></label>
<input id="tau" type="range" min="0.25" max="2" step="0.05" value="1">
<output for="tau" id="effect" aria-live="polite"></output>
<script>
(() => {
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
})();
</script></details>"""


SCALING = """<details class="experiment"><summary>Try it · Double the input</summary>
<p>Will both residual coordinates scale together? Watch the weight on the first record in head two.</p>
<label for="scale-x">Input multiplier <strong id="multiple">1.00</strong></label>
<input id="scale-x" type="range" min="0" max="2" step="0.05" value="1">
<output id="residuals" for="scale-x" aria-live="polite"></output>
<script>
(() => {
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
})();
</script></details>"""


FORK = """<details class="experiment"><summary>Try it · Move the first fork</summary>
<p>Keep the second choices fixed. Where do AA and BA exchange places?</p>
<label for="fork">Probability of A first <strong id="first-a">0.60</strong></label>
<input id="fork" type="range" min="0" max="100" value="60" step="1">
<output id="leaves" for="fork" aria-live="polite"></output>
<script>
(() => {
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
})();
</script></details>"""


PACKET = """<details class="experiment"><summary>Try it · Move the packet boundary</summary>
<p>Keep four inputs. Predict which keys the first new query can read.</p>
<label for="prefixLength">Saved positions <strong id="savedCount">2</strong></label>
<input id="prefixLength" type="range" min="0" max="3" value="2" step="1">
<output id="packetRows" for="prefixLength" aria-live="polite"></output>
<script>
(() => {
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
})();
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
(() => {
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
})();
</script></details>"""


SEATS = """<details class="experiment"><summary>Try it · Move both copies of go</summary>
<p>Read values 0 and 1. Which move will change the second weight?</p>
<label for="origin">First seat <strong id="seat">0</strong></label>
<input id="origin" type="range" min="0" max="6" value="0" step="1">
<output id="moved" for="origin" aria-live="polite"></output>
<script>
(() => {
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
})();
</script></details>"""


ALT = {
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
    "read": ("Three records carry weights 0.4, 0.2 and 0.4 and values 2, 4 and 6. "
             "Their contributions 0.8, 0.8 and 2.4 add to the output 4."),
    "weights": ("Weights of three queries over three keys. Query one has 0.40, 0.20, 0.40 and reads 4.0. "
                "Query two has 0.20, 0.40, 0.40 and reads 4.4. Query three has 0.25, 0.25, 0.50 and reads 4.5."),
    "norms": ("The weight on the other token falls from 0.50 at common norm zero to 0.269 at one "
              "and 0.018 at two. By three it is almost zero."),
    "bottleneck": ("Left, messages A with states 2, 4, 6 and B with states 4, 4, 6 both end at 6. "
                   "Right, attention over all three states reads 4.0 for A and 4.8 for B."),
    "bptt": ("Inputs 2, 3 and 4 produce states 2, 4 and 6 from left to right. The gradient starts at one "
             "on the last state and halves at each step back, to one half and one quarter."),
    "cell": ("The old cell state is multiplied by the forget gate. The input gate times the candidate is added "
             "to give the new cell state. The output gate times its tanh gives the hidden state. "
             "The gates and candidate depend on the current input and the previous hidden state."),
    "paths": ("The stored values contribute 0.4 + 0.1 + 0.1, or plus 0.6. The first score contributes "
              "0.4 times (2 minus 4), or minus 0.8. The net slope is minus 0.2."),
    "windows": ("Two equal bumps of height about 1.52 peak at queries minus one and plus one. "
                "They cross at query zero, where the larger score changes from one center to the other."),
    "heads": ("With both heads the update is (0, 8) and adding (1, 0) gives (1, 8). With the uniform head alone "
              "the update is (-4, 4) and the sum is (-3, 4). Both have gap 7 and center to (-3.5, 3.5)."),
    "orders": ("Pre-LN normalizes, applies the branch, then adds the untouched input. "
               "Post-LN applies the branch, adds the input, then normalizes the sum."),
    "center": ("Left, removing the shift along the mean projects x onto its centered part z. Right, within the "
               "centered plane a radial move changes the length of z and a tangent move turns it."),
    "independent": ("Each of two heads takes 3 by 2 queries and keys and 3 by 1 values to 3 by 3 weights and a "
                    "3 by 1 read. The joined 3 by 2 reads pass through a 2 by 2 output projection, add and norm, "
                    "a feed-forward layer of hidden width one, and a second add and norm. The output is 3 by 2."),
    "rotation": ("Three circles show the same two arrows, 60 degrees apart. Turning both by 90 or 180 degrees "
                 "moves the pair and keeps the angle between them."),
    "cache": ("The keys and values of positions 0 and 1 are reused. "
              "Only the key and value of position 2 are computed and appended."),
    "memory": ("Cache size by number of key-value heads. MHA with 32 takes 2,048 MiB, "
               "GQA with 8 takes 512 MiB and MQA with 1 takes 64 MiB."),
    "mask": ("Two new queries over four absolute positions. Query 2 reads keys 0, 1 and 2, with key 3 hidden. "
             "Query 3 reads all four."),
    "merge": ("The middle key has origin 0 and local pair (1, 4). The two outer keys have origin ln 2 and local "
              "pair (2, 8). Moved to ln 2 the middle pair becomes (0.5, 2). The sums give 10/2.5 = 4."),
    "tiles": ("Six queries by nine keys, cut into tiles of two rows by three columns. Only one score tile is "
              "held at a time. Two summaries travel across the strip of three tiles."),
    "queues": ("Expert A has two places and expert B has two. Arrival a, b, c, d fills A with a and b, so c "
               "keeps its value 6. Arrival c, b, a, d fills A with c and b, so a keeps its value 2. "
               "B serves d and leaves one place free both times."),
    "retry": ("Three fates of slip c, whose value is 6. With no limit A adds 6 to give 12. "
              "Dropped, it stays at 6. Retried at B, it gains 12 to give 18."),
    "bets": ("Against the probability of A, the mean loss on a draw falls in a straight line from 16 to 4. "
             "The loss on the mean is a curve below it that reaches zero at two thirds, where the gap is 8."),
}
