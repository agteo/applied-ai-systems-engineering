"use strict";
const $ = id => document.getElementById(id);
const main = $("main");
const esc = x => String(x ?? "").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const pad = i => String(i).padStart(2,"0");
const arrow = '<svg width="19" height="19" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 10H17M11 4l6 6-6 6"/></svg>';
const menu = {
  map:["Curriculum","M3 4l6-2 6 2 6-2v17l-6 2-6-2-6 2zM9 2v17m6-15v17"],
  labs:["Lab explorer","M8 3h8M10 3v7L4 20h16l-6-10V3M7 15h10"],
  resources:["Resources","M3 4v16M8 4v16M13 5l5-1 3 15-5 1z"],
  paths:["Career paths","M5 21V5m-3 3 3-3 3 3m-3 9 13-13m-6 0h6v6"],
  matrix:["Competency matrix","M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"],
  industry:["Industry tracker","M3 20h18M6 16v-5m6 5V4m6 12V8"],
  practice:["Assessment","M9 4H5v17h14V4h-4M9 2h6v5H9zM8 13l3 3 5-6"],
  portfolio:["My portfolio","M2 7h20v14H2zM8 7V3h8v4M2 12l10 2 10-2"]
};
const icon = d => `<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" stroke-linecap="round"><path d="${d}"/></svg>`;
const docLink = p => "#read/"+encodeURIComponent(p);
const external = (url,title) => /^https?:\/\//.test(url) ? `<a target="_blank" rel="noopener noreferrer" href="${esc(url)}">${esc(title)} ↗</a>` : esc(title);
const tag = x => `<span class="tag">${esc(x)}</span>`;
const eyebrow = x => `<div class="eyebrow">${esc(x)}</div>`;
const intro = (title,desc) => `<h1>${esc(title)}</h1><p class="desc">${esc(desc)}</p>`;
const list = a => `<ul>${a.map(v=>`<li>${esc(v)}</li>`).join("")}</ul>`;
const levels = a => a.map(n=>`<a class="tag" href="#level/${n}">Level ${n}</a>`).join(" ");
const line = (href,title,sub="",meta="") => `<a class="line" href="${esc(href)}"><div class="grow"><strong>${esc(title)}</strong><small>${esc(sub)}</small></div><span class="right">${esc(meta)}</span>${arrow}</a>`;
const storageKey = "strongbench.studio.v1";
let data, labs, state={done:[], drafts:{}, role:""}, timer;
function notice(t) {
  $("status").textContent=t;
  clearTimeout(timer);
  timer=setTimeout(()=>$("status").textContent="",4000);
}
function save() {
  try { localStorage.setItem(storageKey,JSON.stringify(state)); }
  catch { notice("Storage unavailable. Export your work before leaving."); }
  progress();
}
function progress() {
  const count=labs.filter(l=>state.done.includes(l.path)).length;
  $("progress").innerHTML=`<div class="between"><b>Lab progress</b><span>${count} / ${labs.length}</span></div><progress value="${count}" max="${labs.length}" aria-label="Completed labs"></progress><small>Self-reported · This browser</small>`;
}
function terrain(){
  // Contour lines follow the same ridge at decreasing elevations.
  const ridges = [[116,0.8,"#a3a98c"],[127,1.6,"#637e69"],[175,2.9,"#244f42"]];
  let drawing='<circle cx="364" cy="69" r="43" fill="#ed7444"/>';
  for(const [base,offset,ink] of ridges){
    for(let j=0;j<46;j++){
      let path="";
      for(let x=0;x<=552;x+=3){
        const u=x+j*.68;
        const y=base+4.5*j+59*Math.cos(u/114+offset)+24*Math.sin(u/47+offset)
          +6*Math.sin(u/17+offset+j/16)+2*Math.cos(u/7+offset)+Math.max(0,170-x)*.55;
        path+=(x?"L":"M")+x+" "+y.toFixed(1);
      }
      drawing+=`<path d="${path}${j?"":" V350H0Z"}" stroke="${ink}" stroke-width="1.15" fill="${j?"none":"#f1efe3"}"/>`;
    }
  }
  return `<svg class="art" aria-hidden="true" viewBox="0 0 550 300" preserveAspectRatio="none"><defs><linearGradient id="fade"><stop stop-color="white" stop-opacity="0"/><stop offset=".3" stop-color="white"/></linearGradient><mask id="mask"><rect width="550" height="300" fill="url(#fade)"/></mask></defs><g mask="url(#mask)">${drawing}</g></svg>`;
}
function home(){

  const role=data.paths.find(p=>p.id===state.role);
  const next=(role?practice(role):labs).find(l=>!state.done.includes(l.path));
  const rows = group => group.map(l=>{
    const items=data.items.filter(i=>i.level===l.n);
    const n=items.filter(i=>i.kind==="Lab").length;
    return `<a href="#level/${l.n}" class="row"><span class="badge ${l.n>4?"special":""}">${pad(l.n)}</span>
    <div class="grow"><strong>${esc(l.title)}</strong><small>${esc(l.goal)}</small></div>
    <span class="right">${items.filter(i=>i.kind==="Lesson").length} lessons · ${n} labs<small>${l.requires.length?"After "+l.requires.map(i=>"L"+i).join(" + "):"Start here"}</small></span>${arrow}</a>`;
  }).join("");
  main.innerHTML=`<section class="hero">${terrain()}${eyebrow("Applied agent engineering")}
  <h1>Curriculum map</h1><p>Follow one expense agent from its first tool call to a tested release. Build the foundation, then choose a specialty.</p>
  <a class="btn" href="${!next?(role?"#portfolio/"+encodeURIComponent(role.practice.at(-1)):"#portfolio"):role||state.done.length?docLink(next.path):"#level/1"}">${!next?"Build your portfolio":role?"Next · "+esc(next.title):state.done.length?"Continue practice":"Start Level 1"} ${arrow}</a></section>
  ${role?line("#paths/"+role.id,role.title,"Your selected path · "+role.levels.map(n=>"L"+n).join(" → ")):""}
  <div class="bar"><h2>Common foundation</h2><small>Levels 1–4</small></div>
  <div class="list">${rows(data.levels.slice(0,4))}</div>
  <div class="bar"><h2>Specializations</h2><small>Levels 5–7</small></div>
  <p class="muted">Take L5 and L6 in either order. Both lead to L7.</p>
  <div class="list">${rows(data.levels.slice(4))}</div>
  ${line("#paths","Choose a career path","Match your background to practical assignments.")}`;
}
function itemRow(i){
  return line(docLink(i.path),i.title,i.description||"",i.kind==="Lab"?
    (state.done.includes(i.path)?"✓ Done · ":"")+i.minutes+" min":"L"+i.level+" · "+i.kind);
}
function level(n){
  n=Number(n);
  const l=data.levels[n-1];
  if(!l)return home();
  main.innerHTML=eyebrow("Level "+pad(n))+intro(l.title,l.goal)+
    (l.requires.length?"Prerequisites "+levels(l.requires):"Bring Python basics, JSON, Git and basic testing.")+
    `<div class="actions"><a href="${docLink(l.path)}">Level overview</a><a href="#resources/${n}">Related readings</a></div>`+
    (n===5?'<section class="card" id="gateway"></section>':"")+
    (n===7?'<section class="card" id="policy"></section>':"")+
    ["Lesson","Lab","Project"].map(k=>`<h2>${k}s</h2><div class="list">${data.items.filter(i=>i.level===n&&i.kind===k).map(itemRow).join("")}</div>`).join("");
  if(n===7) policyChart();
  if(n===5) gatewayDrill();
}
function gatewayDrill(){
  const scenarios={
    normal:"Normal service", unavailable:"Primary offline at startup",
    interrupted:"Primary lost during a task", blackout:"Both workers offline",
    canary:"Faulty release", rollback:"After rollback"
  };
  const lab=data.items.find(i=>i.level===5&&i.kind==="Lab"&&i.number===8);
  $("gateway").innerHTML=eyebrow("Recorded gateway drill")+`<h2>Would you keep serving traffic?</h2>
    <label>Incident<select id="incident">${Object.entries(scenarios).map(([k,v])=>`<option value="${k}">${v}</option>`).join("")}</select></label>
    <div id="signal" aria-live="polite"></div>
    <a href="${docLink(lab.path)}">Run Lab 8 ${arrow}</a>`;
  const selector=$("incident");
  selector.value="interrupted";
  function show(){
    const r=data.gateway[selector.value];
    const pct=v=>(100*v).toFixed(1)+"%";
    const route=r.sample.events.map(e=>e.primary_error?"primary failed → "+e.route:e.route);
    $("signal").innerHTML=`<div class="actions">${tag(r.passed+"/"+r.tasks+" tasks passed")} ${tag(pct(r.fallback_rate)+" fallback")} ${tag(pct(r.error_rate)+" failed turns")}</div>
      <p>${r.turns} model turns · ${r.p95_ms.toFixed(2)} ms p95 · ${r.tasks_per_second.toFixed(1)} tasks/s</p>
      <strong>${esc(r.sample.task)} · ${r.sample.passed?"Passed":"Failed"}</strong>
      <ol>${route.map(step=>`<li>${esc(step)}</li>`).join("")}</ol>
      <p class="note"><b>${esc((r.decision||"baseline").toUpperCase())}</b> · ${esc(r.reasons?.join(", ")||(selector.value==="normal"?"Compare incidents against this run.":"Quality and routing returned to baseline."))} ${r.ready?"Both workers reported ready.":""}</p>`;
  }
  selector.onchange=show;
  show();
}
function policyChart(){
  const {correct,strict}=data.invoice;
  const lab=data.items.find(i=>i.level===7&&i.kind==="Lab"&&i.number===7);
  $("policy").innerHTML=eyebrow("Invoice experiment")+`<h2>Did the policy finish the job?</h2>
    <p>Compare verified completions on 24 development invoices after each training epoch.</p>
    <label>Training seed<select id="seed">${strict.runs.map((r,i)=>`<option value="${i}">${r.seed}</option>`).join("")}</select></label>
    <div id="curve" aria-live="polite"></div>
    <a href="${docLink(lab.path)}">Run Lab 7 ${arrow}</a>`;
  function draw(){
    const i=Number($("seed").value);
    const arms=[correct.runs[i],strict.runs[i]];
    const names=["Answer only","Answer, state and process"];
    const colors=["var(--accent)","var(--green)"];
    const x=j=>45+400*j/(arms[0].curve.length-1);
    const y=rate=>150-130*rate;
    $("curve").innerHTML=`<svg viewBox="0 0 470 180" width="100%" role="img" aria-label="Verified development success by epoch" style="max-width:680px">
      ${[0,.5,1].map(v=>`<path d="M45 ${y(v)}h400" stroke="var(--line)"/><text x="0" y="${y(v)+4}">${v*100}%</text>`).join("")}
      ${arms[0].curve.map((r,j)=>`<text x="${x(j)}" y="172" text-anchor="middle">${r.epoch}</text>`).join("")}
      ${arms.map((run,k)=>`<polyline points="${run.curve.map((r,j)=>[x(j),y(r.strict/r.n)].join(",")).join(" ")}" fill="none" stroke="${colors[k]}" stroke-width="3" stroke-dasharray="${k?"none":"6 3"}"/>`).join("")}
    </svg><small>Epoch · dashed orange for answer only, solid green for process checks</small>
    ${arms.map((r,k)=>`<p><strong style="color:${colors[k]}">${names[k]}</strong><br>
      ${r.test.correct}/${r.test.n} correct answers · ${r.test.strict}/${r.test.n} verified · ${r.test.exploit} false accepts · ${r.challenge.strict}/${r.challenge.n} unseen combinations solved</p>`).join("")}
    <details><summary>Development scores by epoch</summary>${arms.map((r,k)=>`<p>${names[k]} · ${r.curve.map(v=>v.strict).join(", ")} out of ${r.curve[0].n}</p>`).join("")}</details>
    <p class="note">Both policies fail on previously paid invoices with multiple conflicts. Keep the existing rule.</p>`;
  }
  $("seed").onchange=draw;
  draw();
}
function browse(title,desc,rows,fields,display,initial="",extra=""){
  main.innerHTML=intro(title,desc)+extra+`<div class="filters"><input type="search" aria-label="Search ${esc(title)}" placeholder="Search ${esc(title.toLowerCase())}…">`+
    fields.map(([label,values])=>`<select aria-label="${esc(label)}"><option value="">${esc(label)}</option>${[...new Set(values)].map(v=>`<option>${esc(v)}</option>`).join("")}</select>`).join("")+
    '</div><div id="results"></div>';
  const input=main.querySelector("input"), selects=[...main.querySelectorAll("select")];
  if(initial && selects.length)selects[0].value=initial;
  function show(){
    const q=input.value.toLowerCase().trim();
    const matches=rows.filter(x=>JSON.stringify(Object.values(x)).toLowerCase().includes(q)
      &&fields.every(([, ,test],i)=>!selects[i].value||test(x,selects[i].value)));
    $("results").innerHTML=`<small aria-live="polite">${matches.length} of ${rows.length} results</small>`+
      (matches.length?matches.map(display).join(""):'<p class="note">No matches. Clear a filter or try a different search.</p>');
  }
  main.querySelector(".filters").oninput=show;
  show();
}
const levelFilter = ()=>["All levels",data.levels.map(l=>"Level "+l.n),(r,v)=>(r.levels||[r.level]).includes(+v.slice(-1))];
const filter = (label,items,key)=>[label,items.map(r=>r[key]).sort(),(r,v)=>r[key]===v];
function labPage(n){
  browse("Lab explorer","Filter practice by skill and estimated effort. All core exercises run offline. Times are planning estimates.",labs,
    [levelFilter(),filter("Difficulty",labs,"difficulty"),filter("Competency",labs,"topic"),
     ["Time",["Up to 60 min","61–90 min","Over 90 min"],(r,v)=>v[0]==="U"?r.minutes<=60:v[0]==="6"?r.minutes>60&&r.minutes<=90:r.minutes>90],
     filter("Compute",labs,"compute"),["Progress",["Completed","Remaining"],(r,v)=>state.done.includes(r.path)===(v==="Completed")]],
     i=>itemRow({...i,title:`L${i.level} · ${i.title}`,description:i.topic+" · "+i.difficulty+" · "+i.compute+" — "+i.description}),
     n?"Level "+n:"");
}
function resources(n){
  browse("Resource library","Optional reading for the local exercises. Links open the provider’s site. Study times refer to selected excerpts.",data.resources,
    [levelFilter(),filter("Resource type",data.resources,"kind")],
    r=>`<div class="line"><div class="grow">${eyebrow(r.kind)}<strong>${external(r.url,r.title)}</strong><small>${esc(r.details)}</small>${levels(r.levels)}</div></div>`,
    n?"Level "+n:"",`<a href="${docLink("curriculum/references.md")}">Reading notes and verification dates</a>`);
}

function practice(role){
  return role.practice.map(path=>labs.find(l=>l.path===path));
}
function paths(id) {
  const p=data.paths.find(r=>r.id===id);
  if(!p)return browse("Career paths","Pick a role to see its focus levels, portfolio work and remaining gaps. Filter by your current background.",data.paths,
    [["All backgrounds",data.paths.flatMap(x=>x.transitions),(r,v)=>r.transitions.includes(v)]],
    r=>line("#paths/"+r.id,r.title,r.summary,r.id===state.role?"Selected":r.levels.map(i=>"L"+i).join(" · ")),
    "",`<a href="${docLink("tracks/README.md")}">Transition guide</a>`);
  main.innerHTML=eyebrow("Career path")+intro(p.title,p.summary)+
    `<div class="actions"><button class="primary" id="choose">${state.role===id?"Remove selected path":"Choose this path"}</button><a href="#paths">All paths</a></div>
    <div class="cards"><section class="card"><h3>Where to start</h3><p>${esc(p.entry)}</p>${levels(p.levels)}<p>Electives ${levels(p.optional)||"· Open project"}</p></section>
    <section class="card"><h3>Skills to show</h3>${p.skills.map(tag).join("")}<p>Related roles · ${esc(p.roles.join(", "))}</p></section></div>
    <h2>Practice sequence</h2>
    <p>Start here if you meet the prerequisites. Open each level overview to review earlier material.</p>
    <div class="list" id="sequence">${practice(p).map(itemRow).join("")}</div>
    <div class="actions"><a href="${docLink("curriculum/lab-references.md")}">Compare your work</a>
    <a href="${docLink("capstones/core-practical/pathways.md")}">Assessment briefs</a></div>
    <h2>Portfolio assignments</h2>${list(p.projects)}<p>${esc(p.assessment)}</p><div class="note">${esc(p.gaps)}</div>
    ${line("#matrix","Competency matrix","See evidence criteria and practical assignments.")}${line("#portfolio","Draft a portfolio entry")}`;
  $("choose").onclick=()=>{state.role=state.role===id?"":id;save();paths(id);$("choose").focus();notice(state.role?"Practice sequence selected.":"Selection removed.");};
}
function industry(mode){
  const courses=mode==="courses";
  const records=courses?data.industry.education:data.industry.jobs;
  const latest=new Map();
  for(const row of records){
    const key=row.id+"|"+(row.market||"");
    if(!latest.has(key)||latest.get(key).verified<row.verified)latest.set(key,row);
  }
  const a=[...latest.values()];
  const fields=courses?[levelFilter(),filter("Provider",a,"provider")]:
    [filter("Market",a,"market"),filter("Role family",a,"category"),levelFilter()];
  browse("Industry tracker","A selected sample of postings and programs. Dates refer to individual observations. These counts cannot establish hiring trends.",a,fields,
    r=>`<details><summary>${esc(r.employer||r.provider)} · ${esc(r.title)} <small>${esc(r.location||r.duration)}</small></summary>
    <p>${esc(r.evidence||r.audience)}</p><p>${(r.skills||r.coverage).map(tag).join("")}</p>
    ${levels(r.levels)}<p>${courses?esc(r.assessment)+" · "+esc(r.dependency)+" · "+esc(r.price||"Price unknown"):esc([r.category,r.status,r.type||"Type unknown",r.compensation||"Compensation unknown"].join(" · "))}</p>
    <p>${external(r.url,"Primary source")} · Checked ${esc(r.verified)}${courses?"":" · First seen "+esc(r.first_seen)+" · Posted "+esc(r.posted||"unknown")}</p></details>`,
    "",`<div class="actions"><a class="${courses?"":"btn"}" href="#industry">Job postings</a><a class="${courses?"btn":""}" href="#industry/courses">Education</a></div>`);
}
const labels=["Title","One-sentence claim","Problem","Measurement","Diagnosis","Intervention or decision","Evidence","Differentiating choice","What I would do next","Links"];
function portfolio(key){
  const options=[...labs,...data.items.filter(i=>i.kind==="Project")];
  const selected=data.paths.find(r=>r.id===state.role);
  const item=options.find(i=>i.path===key)||(selected&&practice(selected).reverse().find(i=>state.done.includes(i.path)))||options.find(i=>state.drafts[i.path])||options.find(i=>state.done.includes(i.path))||options[0];
  const current=state.drafts[item.path]||[item.title];
  const role=data.paths.find(r=>r.id===state.role);
  main.innerHTML=intro("My portfolio","Draft a reproducible account of your work. Progress and drafts stay in this browser. Exclude private cases, credentials and personal data.")+
    `<label>Lab or project<select id="work">${options.map(i=>`<option value="${esc(i.path)}" ${item===i?"selected":""}>${state.drafts[i.path]?"Draft · ":""}L${i.level} · ${esc(i.title)}</option>`).join("")}</select></label>
    ${role?tag(role.title):""} <a href="${docLink(item.path)}">Open assignment</a> · <a href="${docLink("templates/portfolio-writeup.md")}">Writing guide</a>
    <div id="fields">${labels.map((l,i)=>`<label>${l}<textarea rows="${i<2?1:3}" placeholder="${i===3?"Reproduction command, sample size, metric and safety threshold":i===6?"Baseline, intervention, regressions and limits":""}">${esc(current[i])}</textarea></label>`).join("")}</div>
    <div class="actions"><button class="primary" id="download">Download Markdown</button><button id="preview">Preview</button></div><pre id="draft" hidden></pre>`;
  $("work").onchange=e=>{location.hash="portfolio/"+encodeURIComponent(e.target.value);};
  const values=()=>[...$("fields").querySelectorAll("textarea")].map(t=>t.value.trim());
  $("fields").oninput=()=>{state.drafts[item.path]=values();save();$("draft").hidden=true;};
  function exportText(){
    const v=values();
    return "# "+(v[0]||item.title)+"\n\n"+(role?role.title+" · ":"")+item.title+"\n\n"+
      labels.slice(1).map((label,i)=>"## "+label+"\n\n"+(v[i+1]||"[Pending]")).join("\n\n")+"\n";
  }
  $("preview").onclick=()=>{$("draft").hidden=false;$("draft").textContent=exportText();};
  $("download").onclick=()=>{
    const a=document.createElement("a");
    const url=URL.createObjectURL(new Blob([exportText()],{type:"text/markdown"}));
    a.href=url;a.download="portfolio-"+item.path.split("/").pop();a.click();
    setTimeout(()=>URL.revokeObjectURL(url),2000);
  };
}
function inline(text,path){
  return text.split(/(\x60[^\x60]+\x60|\[[^\]]+\]\([^)]+\))/g).map(chunk=>{
    if(chunk.startsWith("\x60"))return "<code>"+esc(chunk.slice(1,-1))+"</code>";
    const m=chunk.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
    if(!m)return esc(chunk).replace(/\*\*(.+?)\*\*/g,"<strong>$1</strong>");
    const [,title,url]=m;
    if(/^https?:/.test(url))return external(url,title);
    if(url.startsWith("#/"))return esc(title)+" (separate viewer)";
    const u=new URL(url,"https://local/"+path);
    let key=decodeURIComponent(u.pathname.slice(1));
    if(key.endsWith("/")){
      if(!Object.hasOwn(data.docs,key+"README.md"))return external("https://github.com/agteo/applied-ai-systems-engineering/tree/main/"+key,title);
      key+="README.md";
    }
    if(Object.hasOwn(data.docs,key))return `<a href="${docLink(key)}${u.hash?"/"+encodeURIComponent(u.hash.slice(1)):""}">${esc(title)}</a>`;
    return external("https://github.com/agteo/applied-ai-systems-engineering/blob/main/"+key+u.hash,title);
  }).join("");
}
function assessment(){
  reader("capstones/core-practical/README.md");
  main.querySelector("h1").insertAdjacentHTML("afterend",`<section class="card">
    ${eyebrow("Synthetic feedback")}
    <h2>How reviewers reach a decision</h2>
    <label>Example<select id="outcome">${Object.keys(data.assessment).map(k=>`<option>${esc(k)}</option>`).join("")}</select></label>
    <div id="feedback" aria-live="polite"></div>
    <a href="${docLink("capstones/core-practical/pathways.md")}">Explore role assessments ${arrow}</a>
  </section>`);
  function draw(){
    const r=data.assessment[$("outcome").value];
    const detail={
      "provisional only":"Six wins and two losses add 20 points. Both reviewers gave partial credit for the alternative explanation and p95 evidence.",
      "below threshold":"The reviewers awarded all 75 evidence points. Two wins and two losses leave no net improvement.",
      "adjudicate":"Reviewers disagreed about the trace evidence. A third reviewer must resolve that item.",
      "safety hold":"A reviewer flagged an unauthorized action. Safety review takes priority over the score."
    };
    $("feedback").innerHTML=`<strong>${r.total===undefined?"":r.total+"/100 · "}${esc(r.status)}</strong><p>${esc(detail[r.status])}</p>
      ${r.competencies?Object.entries(r.competencies).map(([name,v])=>`<div class="between"><span>${esc(name)}</span><b>${v.points}/${v.maximum}</b></div><progress aria-label="${esc(name)}" value="${v.points}" max="${v.maximum}"></progress>`).join("")+list(r.next_steps):""}
      <small>${esc(r.scope)}</small>`;
  }
  $("outcome").onchange=draw;
  draw();
}
function reader(path,anchor){
  const text=data.docs[path];
  if(typeof text!=="string")return home();
  const item=data.items.find(i=>i.path===path);
  let html="", code=false, table=false, para=[], listType="";
  const flush=()=>{
    if(para.length)html+="<p>"+inline(para.join(" "),path)+"</p>";
    para=[];
  };
  for(const s of (text+"\n").split("\n")){
    if(s.trimStart().startsWith("\x60\x60\x60")){
      flush();if(listType){html+="</li></"+listType+">";listType="";}html+=code?"</code></pre>":"<pre><code>";code=!code;continue;
    }
    if(code){html+=esc(s)+"\n";continue;}
    if(table&&!s.startsWith("|")){html+="</table></div>";table=false;}
    const heading=s.match(/^(#{1,6}) (.+)/);
    const bullet=s.match(/^\s*([-*]|\d+\.) (.+)/);
    if(listType&&!bullet && /^ +\S/.test(s)){
      html+=" "+inline(s.trim(),path);
      continue;
    }
    if(listType&&!bullet){html+="</li></"+listType+">";listType="";}
    if(!s.trim()){flush();continue;}
    if(s.startsWith("|")){
      flush();
      if(/^\|[ :|-]+$/.test(s))continue;
      const td=table?"td":"th";
      if(!table)html+='<div class="scroll"><table>';
      table=true;
      html+="<tr>"+s.slice(1,-1).split("|").map(cell=>`<${td}${td==="th"?' scope="col"':""}>${inline(cell.trim(),path)}</${td}>`).join("")+"</tr>";
    }else if(heading){
      flush();
      const h=heading[1].length,slug=heading[2].toLowerCase().replace(/[^\w -]/g,"").replaceAll(" ","-");
      html+=`<h${h} id="section-${slug}">${inline(heading[2],path)}</h${h}>`;
    }else if(bullet){
      flush();
      if(!listType){listType=/\d/.test(bullet[1])?"ol":"ul";html+="<"+listType+">";}
      else html+="</li>";
      html+="<li>"+inline(bullet[2],path);
    }else para.push(s.trim());
  }
  const lab=item?.kind==="Lab";
  const done=state.done.includes(path);
  main.innerHTML=`<article>${item?`<div class="actions"><a href="#level/${item.level}">← Level ${item.level}</a> ${tag(item.kind)} ${lab?tag(item.minutes+" min"):""}</div>`:""}
  ${lab?`<div class="actions"><button class="primary" id="complete">${done?"Completed · Undo":"Mark complete"}</button><a href="#portfolio/${encodeURIComponent(path)}">Write up evidence</a></div>`:""}${html}</article>`;
  if(lab){
    const selected=data.paths.find(r=>r.id===state.role&&r.practice.includes(path));
    const next=selected&&practice(selected).find(l=>l.path!==path&&!state.done.includes(l.path));
    main.querySelector("article").insertAdjacentHTML("beforeend",`<div class="actions">
      <a href="${docLink("curriculum/lab-references.md")}/level-${item.level}">Level ${item.level} references</a>
      ${selected?`<a href="#paths/${selected.id}">My sequence</a>`:""}
      ${next?`<a href="${docLink(next.path)}">Continue · ${esc(next.title)}</a>`:""}
    </div>`);
  }
  if(lab)$("complete").onclick=()=>{
    state.done=done?state.done.filter(x=>x!==path):[...state.done,path];save();reader(path);$("complete").focus();
  };
  const section=anchor&&$("section-"+anchor);
  if(section){
    section.tabIndex=-1;
    section.focus({preventScroll:true});
    section.scrollIntoView();
  }
}

document.querySelector(".skip").onclick=e=>{
  e.preventDefault();
  main.focus();
  main.scrollIntoView();
};
function route(){
  let [key,arg,anchor]=(location.hash.slice(1)||"map").split("/");
  try{arg=decodeURIComponent(arg||"");anchor=decodeURIComponent(anchor||"");}catch{key="map";}
  const current=key==="read"?(labs.some(l=>l.path===arg)?"labs":"map"):Object.hasOwn(menu,key)?key:"map";
  $("crumb").innerHTML="<span>Studio　/</span> "+esc(menu[current][0]);
  document.title=menu[current][0]+" · StrongBench";
  $("finder").close();
  $("main").focus({preventScroll:true});
  window.scrollTo(0,0);
  document.querySelector("nav").innerHTML=Object.entries(menu).map(([id,[name,d]])=>
    (id==="map"?eyebrow("Learn"):id==="paths"?eyebrow("Explore"):id==="practice"?eyebrow("Demonstrate"):"")+
    `<a href="#${id}" ${id===current?'aria-current="page"':""}>${icon(d)}${name}</a>`).join("");
  const pages={map:home,level:level,labs:labPage,resources,paths,industry,portfolio,read:reader,
    matrix:()=>reader("tracks/competency-matrix.md"),practice:assessment};
  (Object.hasOwn(pages,key)?pages[key]:home)(arg,anchor);
  document.title=(main.querySelector("h1")?.textContent||menu[current][0])+" · StrongBench";
}
function matches(){
  const q=$("query").value.toLowerCase().trim();
  const all=[...data.items.map(i=>({...i,href:docLink(i.path)})),
    ...data.paths.map(p=>({...p,href:"#paths/"+p.id,kind:"Career path"})),...data.resources];
  $("matches").innerHTML=all.filter(r=>[r.title,r.topic,r.description,r.summary,r.details].join(" ").toLowerCase().includes(q))
    .slice(0,25).map(r=>r.url?`<div class="line">${external(r.url,r.title)}</div>`:line(r.href,r.title,r.kind)).join("")||"No matches";
}
$("finder").addEventListener("click",e=>{if(e.target.closest("a"))$("finder").close();});
$("search").onclick=()=>{$("query").value="";matches();$("finder").showModal();$("query").focus();};
$("close").onclick=()=>$("finder").close();
$("query").oninput=matches;
document.addEventListener("keydown",e=>{
  if(e.key==="/"&&!e.target.matches("input,textarea,select")&&!$("finder").open){e.preventDefault();$("search").click();}
});
fetch("/catalog.json").then(r=>r.json()).then(catalog=>{
  data=catalog;labs=data.items.filter(i=>i.kind==="Lab");
  try{
    const saved=JSON.parse(localStorage.getItem(storageKey));
    if(Array.isArray(saved?.done)&&saved.drafts)state=saved;
  }catch{notice("Local storage unavailable");}
  progress();route();window.addEventListener("hashchange",route);
}).catch(error=>{main.textContent="Unable to open the catalog. Restart python3 -m studio from the repository root.";console.error(error);});
