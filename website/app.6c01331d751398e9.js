'use strict';
const $=s=>document.querySelector(s);
let study,digest,law,settings,streamRecord,prefixDisplay,streamValid=false;
const rational=s=>{const [a,b]=s.split('/').map(Number);return a/(b||1);};
const pct=s=>(100*rational(s)).toFixed(2)+'%';
function view(name,hash=true){
  if(!['compare','sequence','methods'].includes(name))name='compare';
  document.querySelectorAll('main>section').forEach(s=>s.hidden=!study||s.id!==name);
  $('#shared-filters').hidden=!study||name==='methods';
  document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===name)));
  if(hash)history.replaceState(null,'',name==='compare'?location.pathname+location.search:'#'+name);
}
function compare(){
  if(!study)return;
  law=study.laws.find(l=>l.p===$('#frequency').value&&l.true_confidence===$('#true-confidence').value&&l.wrong_confidence===$('#wrong-confidence').value);
  settings=law.settings.filter(s=>s.gamma===$('#gamma').value);
  for(const [id,value]of [['gap',law.delta],['drift',law.mu]]){$('#'+id).textContent=(value>0?'+':'')+value.toFixed(4);$('#'+id).className=value>0?'positive':value<0?'negative':'';}
  $('#diagnostic').textContent=law.delta_sign>0&&law.mu_sign<0?'The conditional gap is positive, but weighted drift points toward the wrong answer. Higher confidence on true responses does not compensate for their frequency in this law.':law.mu_sign>0?'Weighted drift favors the true answer in the fixed-support model. That asymptotic direction does not guarantee a correct finite-budget stopping decision.':'Weighted drift favors the wrong answer in this law. The conditional score gap alone does not establish the theorem’s positive-drift condition.';
  $('#risk-bars').replaceChildren();$('#expectations').replaceChildren();
  const rows=[['Stop from call 1',settings[0].wrong_probability,settings[0],''],['Stop from call 3',settings[1].wrong_probability,settings[1],'delayed'],['Fixed confidence',law.fixed_wrong_probability,null,'fixed'],['Majority vote',law.majority_wrong_probability,null,'majority']];
  rows.forEach(([name,risk,setting,style])=>{
    const row=document.createElement('div');row.className='bar-row '+style;
    const label=document.createElement('label');label.textContent=name;
    const track=document.createElement('div');track.className='track';track.setAttribute('aria-hidden','true');const fill=document.createElement('div');fill.className='fill';fill.style.width=100*rational(risk)+'%';track.append(fill);
    const number=document.createElement('b');number.textContent=pct(risk);row.append(label,track,number);$('#risk-bars').append(row);
    const tr=document.createElement('tr');[name,setting?rational(setting.expected_calls).toFixed(3):'8.000',setting?pct(setting.threshold_probability):'Not adaptive'].forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.append(td);});$('#expectations').append(tr);
  });
  const change=rational(settings[1].wrong_probability)-rational(settings[0].wrong_probability);
  $('#delay-result').textContent='Requiring three samples '+(change===0?'ties the one-sample rule’s wrong-answer probability here.':(change<0?'reduces':'increases')+' wrong-answer probability by '+Math.abs(change*100).toFixed(3)+' percentage points here.');
  sequence();
}
function sequence(){
  if(!study)return;
  const s=$('#stream').value.trim().toUpperCase();streamValid=/^[TW]{8}$/.test(s);
  $('#stream-error').textContent=streamValid?'':'Enter exactly eight T/W labels. The previous sequence remains visible; export is disabled.';
  $('#export-stream').disabled=!streamValid;
  if(!streamValid)return;
  streamRecord=law.streams.find(x=>x.sequence===s);
  const offset=law.settings.findIndex(x=>x.gamma===$('#gamma').value&&x.minimum_calls===1);
  const d1=streamRecord.decisions[offset],d3=streamRecord.decisions[offset+1];
  $('#tokens').replaceChildren();
  [...s].forEach((a,i)=>{const el=document.createElement('span');el.className='token '+(a==='T'?'positive':'negative')+(i+1===d1[0]?' stopped':'');el.textContent=a;el.setAttribute('role','img');el.setAttribute('aria-label','Call '+(i+1)+': '+(a==='T'?'true':'wrong')+(i+1===d1[0]?', one-sample rule stops':''));$('#tokens').append(el);});
  $('#stream-outcome').textContent='Saved stream probability '+streamRecord.probability+'. From-call-1 rule returns '+d1[1]+' after '+d1[0]+' calls ('+(d1[2]?'threshold reached':'below-threshold budget exhaustion')+'); from-call-3 rule returns '+d3[1]+' after '+d3[0]+' calls ('+(d3[2]?'threshold reached':'below-threshold budget exhaustion')+'). Yellow marks the first rule’s stopping call.';
  prefixDisplay=[];$('#prefixes').replaceChildren();
  for(let n=1;n<=8;n++){
    const prefix=s.slice(0,n),nt=[...prefix].filter(x=>x==='T').length,nw=n-nt,k=Number(nt>0)+Number(nw>0),ct=rational(law.true_confidence),cw=rational(law.wrong_confidence);
    const t=nt?Math.pow(k*ct/(1-ct),nt):0,w=nw?Math.pow(k*cw/(1-cw),nw):0,z=1+t+w;
    const scores={T:nt?t/z:null,W:nw?w/z:null,OTHER:1/z};prefixDisplay.push({call:n,response:s[n-1],approximate_scores:scores});
    const row=document.createElement('tr');[n,s[n-1],scores.T===null?'Not observed':(scores.T*100).toFixed(2)+'%',scores.W===null?'Not observed':(scores.W*100).toFixed(2)+'%',(scores.OTHER*100).toFixed(2)+'%'].forEach(v=>{const td=document.createElement('td');td.textContent=v;row.append(td);});$('#prefixes').append(row);
  }
}
function envelope(payload){return{scope:study.scope,study_file_sha256:digest,input_sha256:study.input_sha256,paper:'https://arxiv.org/abs/2511.02603v2',law:{id:law.id,p:law.p,true_confidence:law.true_confidence,wrong_confidence:law.wrong_confidence,delta:law.delta,mu:law.mu,delta_sign:law.delta_sign,mu_sign:law.mu_sign,exact_drift_ratio:law.exact_drift_ratio},...payload};}
function download(name,payload){const u=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);}
async function load(){
  study=undefined;view('compare',false);$('#retry').hidden=true;$('#status').textContent='Loading exact saved evidence…';
  try{
    const r=await fetch('study.json',{cache:'no-cache'});if(!r.ok)throw Error('HTTP '+r.status);
    const bytes=await r.arrayBuffer(),data=JSON.parse(new TextDecoder().decode(bytes));
    if(data.schema!==1||data.laws?.length!==27||data.summary?.stream_settings!==41472)throw Error('Saved evidence schema is invalid');
    data.laws.forEach((l,i)=>{if(l.id!==i+1||l.streams.length!==256||l.settings.length!==6)throw Error('Saved cohort is incomplete');});
    digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');study=data;
    $('#digest').textContent=digest;$('#status').textContent='27 exact response laws loaded · all 6,912 weighted streams retained.';compare();view(location.hash.slice(1),false);
  }catch(e){$('#status').textContent='Saved evidence could not be loaded: '+e.message+'. Retry to recover.';$('#retry').hidden=false;}
}
['frequency','true-confidence','wrong-confidence','gamma'].forEach(id=>$('#'+id).onchange=compare);
$('#stream').oninput=sequence;
[['wrong-first','WWWTWTTT'],['true-first','TTTWTWWW'],['alternating','TWTWTWTW']].forEach(([id,s])=>$('#'+id).onclick=()=>{$('#stream').value=s;sequence();});
$('#export-law').onclick=()=>{if(study)download('drift-law-'+law.id+'.json',envelope({settings,fixed_wrong_probability:law.fixed_wrong_probability,majority_wrong_probability:law.majority_wrong_probability}));};
$('#export-stream').onclick=()=>{if(study&&streamValid)download('drift-law-'+law.id+'-'+streamRecord.sequence+'.json',envelope({selected_gamma:$('#gamma').value,stream:streamRecord,setting_order:law.settings.map(s=>({gamma:s.gamma,minimum_calls:s.minimum_calls})),browser_calculation:{scope:'Approximate prefix display only; saved exact decisions are authoritative',prefixes:prefixDisplay}}));};
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>view(b.dataset.view));window.addEventListener('hashchange',()=>view(location.hash.slice(1),false));$('#retry').onclick=load;load();
