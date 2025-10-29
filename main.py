# main.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, conint
from typing import Dict, List

# 1) KHAI BÁO APP TRƯỚC
app = FastAPI(title="Personality Test", version="3.1")

# ================= PSI-32 =================
PSI_ITEMS = {
    1:{"a":"Making decisions after finding out what others think.","b":"Making decisions without consulting others."},
    2:{"a":"Being called imaginative or intuitive.","b":"Being called factual and accurate."},
    3:{"a":"Decisions about people based on data and systematic analysis.","b":"Decisions about people based on empathy and needs/values."},
    4:{"a":"Allowing commitments to occur if others want them.","b":"Pushing for definite commitments."},
    5:{"a":"Quiet, thoughtful time alone.","b":"Active, energetic time with people."},
    6:{"a":"Using known effective methods.","b":"Thinking of new methods when confronted with tasks."},
    7:{"a":"Conclusions via unemotional logic and step-by-step analysis.","b":"Conclusions via what I feel and believe from experiences."},
    8:{"a":"Avoid making deadlines.","b":"Seek a schedule and stick to it."},
    9:{"a":"Talk awhile then think to myself.","b":"Talk freely for long and think later."},
    10:{"a":"Thinking about possibilities.","b":"Dealing with actualities."},
    11:{"a":"Being thought of as a thinking person.","b":"Being thought of as a feeling person."},
    12:{"a":"Consider every angle a long time before/after deciding.","b":"Get info, consider awhile, then decide fairly quickly and firmly."},
    13:{"a":"Inner thoughts/feelings others cannot see.","b":"Activities and occurrences in which others join."},
    14:{"a":"The abstract or theoretical.","b":"The concrete or real."},
    15:{"a":"Helping others explore their feelings.","b":"Helping others make logical decisions."},
    16:{"a":"Change and keeping options open.","b":"Predictability and knowing in advance."},
    17:{"a":"Communicating little of my inner thinking and feelings.","b":"Communicating freely my inner thinking and feelings."},
    18:{"a":"Possible views of the whole.","b":"The factual details available."},
    19:{"a":"Using data, analysis and reason to make decisions.","b":"Using common sense and conviction to make decisions."},
    20:{"a":"Planning ahead based on projections.","b":"Planning as necessities arise, just before actions."},
    21:{"a":"Meeting new people.","b":"Being alone, or with one close person."},
    22:{"a":"Ideas.","b":"Facts."},
    23:{"a":"Verifiable conclusions.","b":"Convictions."},
    24:{"a":"Keep appointments/notes in planners as much as possible.","b":"Use planners as little as possible."},
    25:{"a":"Discuss a new unconsidered issue at length in a group.","b":"Puzzle it out in my mind, then share with one person."},
    26:{"a":"Carry out detailed plans with precision.","b":"Design plans/structures without necessarily carrying them out."},
    27:{"a":"Logical people.","b":"Feeling people."},
    28:{"a":"Be free to do things on the spur of the moment.","b":"Know well in advance what I am expected to do."},
    29:{"a":"Being the centre of attraction.","b":"Being reserved."},
    30:{"a":"Imagining the non-existent.","b":"Examining details of the actual."},
    31:{"a":"Experiencing emotional situations and discussions.","b":"Using my ability to analyse situations."},
    32:{"a":"Starting meetings at a pre-arranged time.","b":"Starting meetings when all are comfortable/ready."},
}
PSI_MAP = {
    "I":["1b","5a","9a","13a","17a","21b","25b","29b"],
    "E":["1a","5b","9b","13b","17b","21a","25a","29a"],
    "N":["2a","6b","10a","14a","18a","22a","26b","30a"],
    "S":["2b","6a","10b","14b","18b","22b","26a","30b"],
    "T":["3a","7a","11a","15b","19b","23b","27a","31b"],
    "F":["3b","7b","11b","15a","19a","23a","27b","31a"],
    "P":["4a","8a","12a","16a","20b","24b","28a","32b"],
    "J":["4b","8b","12b","16b","20a","24a","28b","32a"],
}
class PSIAnswer(BaseModel):
    item: conint(ge=1, le=32)
    a: conint(ge=0, le=5)
    b: conint(ge=0, le=5)

def _sum_tags(m: Dict[int, Dict[str,int]], tags: List[str])->int:
    s=0
    for t in tags:
        n=int(t[:-1]); side=t[-1]; s+=m[n][side]
    return s

@app.get("/psi/questions")
def psi_questions():
    return [{"item":i,"a":PSI_ITEMS[i]["a"],"b":PSI_ITEMS[i]["b"],"rule":"a+b=5"} for i in range(1,33)]

@app.post("/psi/score")
def psi_score(answers: List[PSIAnswer]):
    if len(answers)!=32: raise HTTPException(400,"Require 32 answers")
    m={x.item:{"a":x.a,"b":x.b} for x in answers}
    for i in range(1,33):
        if i not in m: raise HTTPException(400,f"Missing item {i}")
        if m[i]["a"]+m[i]["b"]!=5: raise HTTPException(400,f"Item {i}: a+b must equal 5")
    I=_sum_tags(m,PSI_MAP["I"]); E=_sum_tags(m,PSI_MAP["E"])
    N=_sum_tags(m,PSI_MAP["N"]); S=_sum_tags(m,PSI_MAP["S"])
    T=_sum_tags(m,PSI_MAP["T"]); F=_sum_tags(m,PSI_MAP["F"])
    P=_sum_tags(m,PSI_MAP["P"]); J=_sum_tags(m,PSI_MAP["J"])
    letters=("I" if I>=E else "E")+("N" if N>=S else "S")+("T" if T>=F else "F")+("P" if P>=J else "J")
    return {"letters":letters,"raw":{"I":I,"E":E,"N":N,"S":S,"T":T,"F":F,"P":P,"J":J}}

# ================= MBTI-70 =================
# Mapping cột→chiều theo phiếu chấm 7 cột
COLUMN_TO_DIM={1:("E","I"),2:("S","N"),3:("N","S"),4:("T","F"),5:("J","P"),6:("F","T"),7:("P","J")}

# >>> ĐIỀN CÂU HỎI TẠI ĐÂY <<<
# Paste 70 mục từ PDF của bạn. Mỗi mục có 2 lựa chọn A/B.
MBTI70_ITEMS: Dict[int, Dict[str,str]] = {
    1:  {"a":"At a party do you: Interact with many, including strangers",
         "b":"At a party do you: Interact with a few, known to you"},
    2:  {"a":"Are you more: Realistic than speculative",
         "b":"Are you more: Speculative than realistic"},
    3:  {"a":"Is it worse to: Have your 'head in the clouds'",
         "b":"Is it worse to: Be 'in a rut'"},
    4:  {"a":"Are you more impressed by: Principles",
         "b":"Are you more impressed by: Emotions"},
    5:  {"a":"Are more drawn toward the: Convincing",
         "b":"Are more drawn toward the: Touching"},
    6:  {"a":"Do you prefer to work: To deadlines",
         "b":"Do you prefer to work: Just 'whenever'"},
    7:  {"a":"Do you tend to choose: Rather carefully",
         "b":"Do you tend to choose: Somewhat impulsively"},
    8:  {"a":"At parties do you: Stay late, with increasing energy",
         "b":"At parties do you: Leave early with decreased energy"},
    9:  {"a":"Are you more attracted to: Sensible people",
         "b":"Are you more attracted to: Imaginative people"},
    10: {"a":"Are you more interested in: What is actual",
         "b":"Are you more interested in: What is possible"},
    11: {"a":"In judging others are you more swayed by: Laws than circumstances",
         "b":"In judging others are you more swayed by: Circumstances than laws"},
    12: {"a":"In approaching others is your inclination to be somewhat: Objective",
         "b":"In approaching others is your inclination to be somewhat: Personal"},
    13: {"a":"Are you more: Punctual",
         "b":"Are you more: Leisurely"},
    14: {"a":"Does it bother you more having things: Incomplete",
         "b":"Does it bother you more having things: Completed"},
    15: {"a":"In your social groups do you: Keep abreast of others' happenings",
         "b":"In your social groups do you: Get behind on the news"},
    16: {"a":"In doing ordinary things are you more likely to: Do it the usual way",
         "b":"In doing ordinary things are you more likely to: Do it your own way"},
    17: {"a":"Writers should: 'Say what they mean and mean what they say'",
         "b":"Writers should: Express things more by use of analogy"},
    18: {"a":"Which appeals to you more: Consistency of thought",
         "b":"Which appeals to you more: Harmonious human relationships"},
    19: {"a":"Are you more comfortable in making: Logical judgments",
         "b":"Are you more comfortable in making: Value judgments"},
    20: {"a":"Do you want things: Settled and decided",
         "b":"Do you want things: Unsettled and undecided"},
    21: {"a":"Would you say you are more: Serious and determined",
         "b":"Would you say you are more: Easy-going"},
    22: {"a":"In phoning do you: Rarely question that it will all be said",
         "b":"In phoning do you: Rehearse what you'll say"},
    23: {"a":"Facts: 'Speak for themselves'",
         "b":"Facts: Illustrate principles"},
    24: {"a":"Are visionaries: somewhat annoying",
         "b":"Are visionaries: rather fascinating"},
    25: {"a":"Are you more often: a cool-headed person",
         "b":"Are you more often: a warm-hearted person"},
    26: {"a":"Is it worse to be: unjust",
         "b":"Is it worse to be: merciless"},
    27: {"a":"Should one usually let events occur: by careful selection and choice",
         "b":"Should one usually let events occur: randomly and by chance"},
    28: {"a":"Do you feel better about: having purchased",
         "b":"Do you feel better about: having the option to buy"},
    29: {"a":"In company do you: initiate conversation",
         "b":"In company do you: wait to be approached"},
    30: {"a":"Common sense is: rarely questionable",
         "b":"Common sense is: frequently questionable"},
    31: {"a":"Children often do not: make themselves useful enough",
         "b":"Children often do not: exercise their fantasy enough"},
    32: {"a":"In making decisions do you feel more comfortable with: standards",
         "b":"In making decisions do you feel more comfortable with: feelings"},
    33: {"a":"Are you more: firm than gentle",
         "b":"Are you more: gentle than firm"},
    34: {"a":"Which is more admirable: the ability to organize and be methodical",
         "b":"Which is more admirable: the ability to adapt and make do"},
    35: {"a":"Do you put more value on: infinite",
         "b":"Do you put more value on: open-minded"},
    36: {"a":"Does new and non-routine interaction with others: stimulate and energize you",
         "b":"Does new and non-routine interaction with others: tax your reserves"},
    37: {"a":"Are you more frequently: a practical sort of person",
         "b":"Are you more frequently: a fanciful sort of person"},
    38: {"a":"Are you more likely to: see how others are useful",
         "b":"Are you more likely to: see how others see"},
    39: {"a":"Which is more satisfying: to discuss an issue thoroughly",
         "b":"Which is more satisfying: to arrive at agreement on an issue"},
    40: {"a":"Which rules you more: your head",
         "b":"Which rules you more: your heart"},
    41: {"a":"Are you more comfortable with work that is: contracted",
         "b":"Are you more comfortable with work that is: done on a casual basis"},
    42: {"a":"Do you tend to look for: the orderly",
         "b":"Do you tend to look for: whatever turns up"},
    43: {"a":"Do you prefer: many friends with brief contact",
         "b":"Do you prefer: a few friends with more lengthy contact"},
    44: {"a":"Do you go more by: facts",
         "b":"Do you go more by: principles"},
    45: {"a":"Are you more interested in: production and distribution",
         "b":"Are you more interested in: design and research"},
    46: {"a":"Which is more of a compliment: 'There is a very logical person.'",
         "b":"Which is more of a compliment: 'There is a very sentimental person.'"},
    47: {"a":"Do you value in yourself more that you are: unwavering",
         "b":"Do you value in yourself more that you are: devoted"},
    48: {"a":"Do you more often prefer the: final and unalterable statement",
         "b":"Do you more often prefer the: tentative and preliminary statement"},
    49: {"a":"Are you more comfortable: after a decision",
         "b":"Are you more comfortable: before a decision"},
    50: {"a":"Do you: speak easily and at length with strangers",
         "b":"Do you: find little to say to strangers"},
    51: {"a":"Are you more likely to trust your: experience",
         "b":"Are you more likely to trust your: hunch"},
    52: {"a":"Do you feel: more practical than ingenious",
         "b":"Do you feel: more ingenious than practical"},
    53: {"a":"Which person is more to be complimented—one of: clear reason",
         "b":"Which person is more to be complimented—one of: strong feeling"},
    54: {"a":"Are you inclined more to be: fair-minded",
         "b":"Are you inclined more to be: sympathetic"},
    55: {"a":"Is it preferable mostly to: make sure things are arranged",
         "b":"Is it preferable mostly to: just let things happen"},
    56: {"a":"In relationships should most things be: re-negotiable",
         "b":"In relationships should most things be: random and circumstantial"},
    57: {"a":"When the phone rings do you: hasten to get to it first",
         "b":"When the phone rings do you: hope someone else will answer"},
    58: {"a":"Do you prize more in yourself: a strong sense of reality",
         "b":"Do you prize more in yourself: a vivid imagination"},
    59: {"a":"Are you drawn more to: fundamentals",
         "b":"Are you drawn more to: overtones"},
    60: {"a":"Which seems the greater error: to be too passionate",
         "b":"Which seems the greater error: to be too objective"},
    61: {"a":"Do you see yourself as basically: hard-headed",
         "b":"Do you see yourself as basically: soft-hearted"},
    62: {"a":"Which situation appeals to you more: the structured and scheduled",
         "b":"Which situation appeals to you more: the unstructured and unscheduled"},
    63: {"a":"Are you a person that is more: routinized than whimsical",
         "b":"Are you a person that is more: whimsical than routinized"},
    64: {"a":"Are you more inclined to be: easy to approach",
         "b":"Are you more inclined to be: somewhat reserved"},
    65: {"a":"In writings do you prefer: the more literal",
         "b":"In writings do you prefer: the more figurative"},
    66: {"a":"Is it harder for you to: identify with others",
         "b":"Is it harder for you to: utilize others"},
    67: {"a":"Which do you wish more for yourself: clarity of reason",
         "b":"Which do you wish more for yourself: strength of compassion"},
    68: {"a":"Which is the greater fault: being indiscriminate",
         "b":"Which is the greater fault: being critical"},
    69: {"a":"Do you prefer the: planned event",
         "b":"Do you prefer the: unplanned event"},
    70: {"a":"Do you tend to be more: deliberate than spontaneous",
         "b":"Do you tend to be more: spontaneous than deliberate"},
}

class MBTI70Answer(BaseModel):
    item: conint(ge=1, le=70)
    choice: str  # "A"|"B"

@app.get("/mbti70/questions")
def mbti70_questions():
    # Nếu bạn chưa điền đủ 70, frontend vẫn render theo số mục có trong dict.
    return [{"item":i,"a":MBTI70_ITEMS[i]["a"],"b":MBTI70_ITEMS[i]["b"]} for i in sorted(MBTI70_ITEMS.keys())]

@app.post("/mbti70/score")
def mbti70_score(answers: List[MBTI70Answer]):
    if len(answers)!=70: raise HTTPException(400,"Require 70 answers")
    cols={c:{"A":0,"B":0} for c in range(1,8)}
    seen=set()
    for a in answers:
        if a.item in seen: raise HTTPException(400,f"Duplicate item {a.item}")
        seen.add(a.item)
        ch=a.choice.upper()
        if ch not in("A","B"): raise HTTPException(400,f"Item {a.item}: choice must be 'A' or 'B'")
        c=((a.item-1)%7)+1
        cols[c][ch]+=1
    raw={"E":0,"I":0,"S":0,"N":0,"T":0,"F":0,"J":0,"P":0}
    for col,(L,R) in COLUMN_TO_DIM.items():
        raw[L]+=cols[col]["A"]; raw[R]+=cols[col]["B"]
    letters=("I" if raw["I"]>=raw["E"] else "E")+("N" if raw["N"]>=raw["S"] else "S")+("T" if raw["T"]>=raw["F"] else "F")+("P" if raw["P"]>=raw["J"] else "J")
    return {"letters":letters,"raw":raw,"columns":cols}

# ================= UI =================
@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html><meta charset="utf-8"><title>Personality Tests</title>
<style>
body{font-family:system-ui;margin:24px}
.card{border:1px solid #ccc;border-radius:12px;padding:16px;max-width:960px}
.btn{display:inline-block;padding:10px 16px;border:1px solid #111;border-radius:8px;text-decoration:none;color:#111;margin-right:12px}
</style>
<div class="card">
  <h1>Chọn bộ trắc nghiệm</h1>
  <p>
    <a class="btn" href="/ui/psi">PSI-32</a>
    <a class="btn" href="/ui/mbti70">MBTI-70</a>
    <a class="btn" href="/ui/docs">Swagger</a>
  </p>
</div>
"""

@app.get("/ui/docs", response_class=HTMLResponse)
def ui_docs():
    return """
<!doctype html><meta charset="utf-8"><title>Docs</title>
<style>.btn{display:inline-block;padding:8px 12px;border:1px solid #111;border-radius:8px;text-decoration:none;color:#111;margin:16px} iframe{width:100%;height:85vh;border:0}</style>
<a class="btn" href="/">⟵ Back</a>
<iframe src="/docs"></iframe>
"""

@app.get("/ui/psi", response_class=HTMLResponse)
def ui_psi():
    return """
<!doctype html><meta charset="utf-8"><title>PSI-32</title>
<style>
:root{
  --bd:#cccccc; --tx:#111111; --mut:#666666; --warn:#cc0000;
  --slider-bg:#b3d9ff;      /* màu nhạt */
  --slider-fill:#007bff;    /* màu đậm  */
  --thumb:#111111;          /* màu nút  */
  --track-h:12px;           /* chiều cao track */
  --thumb-sz:20px;          /* kích thước thumb */
}
body{font-family:system-ui;margin:0}
.wrap{max-width:960px;margin:24px auto;padding:0 16px}
.top a{display:inline-block;padding:8px 12px;border:1px solid var(--tx);border-radius:10px;text-decoration:none;color:var(--tx)}
.q{margin:16px 0;padding:14px;border:1px dashed var(--bd);border-radius:12px}
.q.miss{border-color:var(--warn)}
.qhead{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:8px}
.qhead .tag{font-weight:700;margin-right:6px}
.row{display:flex;gap:12px;align-items:center}
.leftlab,.rightlab{width:18px;text-align:center}
.rangewrap{flex:1}
.ticks{display:flex;justify-content:space-between;font-size:.85em;color:var(--mut);margin-top:6px}

/* Track & thumb — WebKit */
.range{width:100%;appearance:none;height:var(--track-h);border-radius:6px;
  background:linear-gradient(to right,var(--slider-fill) 0%,var(--slider-fill) 0%,var(--slider-bg) 0%,var(--slider-bg) 100%);
  outline:none;cursor:pointer}
.range::-webkit-slider-runnable-track{height:var(--track-h);border-radius:6px;background:transparent}
.range::-webkit-slider-thumb{
  appearance:none;width:var(--thumb-sz);height:var(--thumb-sz);border-radius:50%;
  background:var(--thumb);border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.08);
  margin-top:calc((var(--track-h) - var(--thumb-sz)) / 2) +5px; /* căn giữa tuyệt đối */
}
/* Firefox */
.range::-moz-range-track{height:var(--track-h);border-radius:6px;background:var(--slider-bg)}
.range::-moz-range-progress{height:var(--track-h);border-radius:6px;background:var(--slider-fill)}
.range::-moz-range-thumb{width:var(--thumb-sz);height:var(--thumb-sz);border-radius:50%;background:var(--thumb);border:2px solid #fff}

.placeholder{opacity:.55}
.small{opacity:.7;font-size:.9em;margin-left:8px}
.warn{color:var(--warn);display:none;margin-top:6px}
</style>

<div class="wrap">
  <div class="top"><a href="/">⟵ Back</a></div>
  <h2>PSI-32</h2>
  <p class="small">Slider 0–5. Trái ưu tiên A, phải ưu tiên B. Không chọn mặc định; phải kéo tất cả. Gửi: a=5−v, b=v.</p>
  <div id="form"></div>
  <p><button onclick="submit()">Submit</button></p>
  <pre id="out"></pre>
</div>

<script>
let questions=[];
function ticksRow(){return `<div class="ticks"><span>0</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span></div>`;}
function dl(){return `
<datalist id="t5">
  <option value="0"></option><option value="1"></option><option value="2"></option>
  <option value="3"></option><option value="4"></option><option value="5"></option>
</datalist>`;}
function setFill(el,v){
  const pct=(v/5)*100;
  el.style.background = `linear-gradient(to right, var(--slider-fill) 0%, var(--slider-fill) ${pct}%, var(--slider-bg) ${pct}%, var(--slider-bg) 100%)`;
}

async function load(){
  const res=await fetch('/psi/questions'); questions=await res.json();
  const root=document.getElementById('form'); root.insertAdjacentHTML("beforeend", dl());
  questions.forEach(q=>{
    const el=document.createElement('div'); el.className='q'; el.id='qbox'+q.item;
    el.innerHTML = `
      <div class="qhead">
        <div><span class="tag">1) A:</span> ${q.a}</div>
        <div><span class="tag">B:</span> ${q.b}</div>
      </div>
      <div class="row">
        <div class="leftlab">A</div>
        <div class="rangewrap">
          <input type="range" class="range placeholder" min="0" max="5" step="1" list="t5"
                 id="s${q.item}" value="0" data-selected="0">
          ${ticksRow()}
        </div>
        <div class="rightlab">B</div>
        <span id="sv${q.item}" class="small">(chưa chọn)</span>
      </div>
      <div id="warn${q.item}" class="warn">Vui lòng kéo để chọn giá trị 0–5.</div>
    `.replace("1)", q.item + ")");
    root.appendChild(el);

    const r=document.getElementById('s'+q.item), lab=document.getElementById('sv'+q.item);
    setFill(r,0);
    r.addEventListener('input', ()=>{
      const v=parseInt(r.value);
      r.dataset.selected="1"; r.classList.remove('placeholder');
      document.getElementById('warn'+q.item).style.display='none';
      document.getElementById('qbox'+q.item).classList.remove('miss');
      lab.textContent=`(v=${v} ⇒ a=${5-v}, b=${v})`;
      setFill(r,v);
    });
  });
}

async function submit(){
  const payload=[]; let firstMiss=null;
  for(let i=1;i<=32;i++){
    const r=document.getElementById('s'+i);
    if(r.dataset.selected!=="1"){
      if(firstMiss===null) firstMiss=i;
      document.getElementById('warn'+i).style.display='block';
      document.getElementById('qbox'+i).classList.add('miss');
    }else{
      const v=parseInt(r.value);
      payload.push({item:i, a:5-v, b:v});
    }
  }
  if(firstMiss!==null){
    document.getElementById('out').textContent="Thiếu giá trị tại câu "+firstMiss+".";
    document.getElementById('qbox'+firstMiss).scrollIntoView({behavior:'smooth', block:'center'});
    return;
  }
  const res=await fetch('/psi/score',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  document.getElementById('out').textContent=JSON.stringify(await res.json(),null,2);
}
load();
</script>
"""


@app.get("/ui/mbti70", response_class=HTMLResponse)
def ui_mbti70():
    return """
<!doctype html><meta charset="utf-8"><title>MBTI-70</title>
<style>
:root { --bd:#ddd; --tx:#111; --mut:#666; --warn:#c00; }
body{font-family:system-ui;margin:24px}
.top a{display:inline-block;padding:8px 12px;border:1px solid var(--tx);border-radius:10px;text-decoration:none;color:var(--tx)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.item{border:1px solid var(--bd);border-radius:14px;padding:14px}
.item.miss{border-color:var(--warn)}
.qno{font-weight:700;margin-bottom:6px}
.opt{display:block;margin:6px 0}
small{color:var(--mut)}
button{padding:10px 16px;border:1px solid var(--tx);border-radius:10px;background:#fff;cursor:pointer}
</style>
<div class="top"><a href="/">⟵ Back</a></div>
<h2>MBTI-70</h2>
<p>Chọn A/B cho 70 câu. Không có chọn mặc định.</p>
<div id="form" class="grid"></div>
<p><button onclick="submit()">Submit</button></p>
<pre id="out"></pre>

<script>
function splitStem(a,b){
  let i=0,m=Math.min(a.length,b.length);
  while(i<m && a[i]===b[i]) i++;
  let stem=a.slice(0,i);
  let cut=Math.max(stem.lastIndexOf(':'), stem.lastIndexOf('?'), stem.lastIndexOf('—'), stem.lastIndexOf('-'));
  if(cut>=0) stem=stem.slice(0,cut+1);
  const clean=s=>s.slice(stem.length).trim().replace(/^[:\\-–]\\s*/,'');
  let q=stem.replace(/[:\\s]+$/,'').trim();
  if(!q) q="Choose the option that fits you best";
  return {question:q, A:clean(a), B:clean(b)};
}

let QS=[];
async function load(){
  const res=await fetch('/mbti70/questions'); QS=await res.json();
  const root=document.getElementById('form');
  QS.forEach(q=>{
    const {question,A,B}=splitStem(q.a,q.b);
    const el=document.createElement('div'); el.className='item'; el.id='qbox'+q.item;
    el.innerHTML = `
      <div class="qno">${q.item}. <span>${question}</span></div>
      <label class="opt"><input type="radio" name="q${q.item}" value="A"> A: ${A}</label>
      <label class="opt"><input type="radio" name="q${q.item}" value="B"> B: ${B}</label>
      <small id="warn${q.item}" style="display:none;color:var(--warn)">Vui lòng chọn A hoặc B.</small>
    `;
    root.appendChild(el);
    // clear warning on change
    el.querySelectorAll('input[type=radio]').forEach(r=>{
      r.addEventListener('change',()=>{
        document.getElementById('warn'+q.item).style.display='none';
        document.getElementById('qbox'+q.item).classList.remove('miss');
      });
    });
  });
}
async function submit(){
  const payload=[]; let firstMiss=null;
  for(let i=1;i<=70;i++){
    const sel=document.querySelector('input[name="q'+i+'"]:checked');
    if(!sel){
      if(firstMiss===null) firstMiss=i;
      document.getElementById('warn'+i).style.display='inline';
      document.getElementById('qbox'+i).classList.add('miss');
    }else{
      payload.push({item:i, choice: sel.value});
    }
  }
  if(firstMiss!==null){
    document.getElementById('out').textContent="Thiếu lựa chọn tại câu "+firstMiss+".";
    document.getElementById('qbox'+firstMiss).scrollIntoView({behavior:'smooth', block:'center'});
    return;
  }
  const res=await fetch('/mbti70/score',{
    method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  document.getElementById('out').textContent=JSON.stringify(await res.json(),null,2);
}
load();
</script>
"""

@app.get("/health")
def health(): return {"ok": True}
