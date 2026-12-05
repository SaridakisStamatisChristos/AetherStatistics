import {draw} from './charts.js';
const $=id=>document.getElementById(id);
const state={token:'',methods:[],project:null,table:null,result:null,resultId:null,plot:null,job:null,timer:null,selected:[],draft:{},dirty:false};
const pretty=v=>JSON.stringify(v,null,2);
function showError(e){$('error').hidden=false;$('error').textContent=e.message||String(e);$('run-state').textContent='Check input';}
function clearError(){$('error').hidden=true;}
async function api(path,options={}){
 const headers={'X-Aether-Token':state.token,...options.headers};
 if(options.body&&!(options.body instanceof FormData))headers['Content-Type']='application/json';
 const response=await fetch('/api/v1'+path,{...options,headers});
 if(!response.ok){let b;try{b=await response.json();}catch{b={};}throw new Error(`${b.error?.code||response.status}: ${b.error?.message||'Local operation failed'}${b.error?.field?' · '+b.error.field:''}`);}
 return response.json();
}
const post=(path,data)=>api(path,{method:'POST',body:JSON.stringify(data)});
function bind(id,event,fn){$(id).addEventListener(event,async e=>{try{clearError();await fn(e);}catch(err){showError(err);}});}
function option(value,text){const n=document.createElement('option');n.value=value;n.textContent=text;return n;}
function text(tag,value,cls){const n=document.createElement(tag);n.textContent=value;if(cls)n.className=cls;return n;}
function markDirty(){state.dirty=true;$('freshness').textContent=state.result?'Prior result · specification edited':'Specification edited';saveDraft();}
function currentMethod(){return state.methods.find(m=>m.id===$('method').value);}
function syncControls(){
 const loading=!!state.configurationLoads,busy=!!(state.job||state.submitting);
 for(const id of ['run','export-animation','project','new-project','open-bundle','bundle','import','transform','apply-spec','method','table','prepare-animation','create-project'])$(id).disabled=loading||busy;
 document.querySelector('.configuration').inert=loading;$('gallery').inert=loading||busy;
 $('cancel').disabled=!state.job||!!state.completing;
}
async function loadingConfiguration(action){
 if(state.job||state.submitting||state.configurationLoads)throw new Error('Another operation is active.');
 state.configurationLoads=1;syncControls();$('run-state').textContent='Loading experiment…';
 try{return await action();}finally{state.configurationLoads=0;syncControls();$('run-state').textContent='Ready';}
}
async function startJob(action){
 if(state.job||state.submitting||state.configurationLoads)throw new Error('Another operation is active.');
 state.submitting=true;syncControls();
 try{const job=await action();state.job=job.id;}finally{state.submitting=false;syncControls();}
 if(state.job)await poll();
}
function saveDraft(){try{const spec=readSpec();$('spec-json').value=pretty(spec);localStorage.setItem('aether-draft-'+state.project?.id,pretty(spec));}catch{/* Incomplete edits remain in their controls. */}}
function readSpec(){
 const p={};for(const input of $('parameters').querySelectorAll('[data-parameter]')){
  if(input.type==='checkbox')p[input.dataset.parameter]=input.checked;
  else if(input.value!=='')p[input.dataset.parameter]=input.dataset.json==='true'?JSON.parse(input.value):input.type==='number'?Number(input.value):input.value;
 }
 const roles={};for(const control of $('roles').querySelectorAll('[data-role]')){
  if(control.multiple)roles[control.dataset.role]=[...control.selectedOptions].map(x=>x.value);
  else if(control.value)roles[control.dataset.role]=control.value;
 }
 const spec={method:$('method').value,parameters:p,roles,seed:Number($('seed').value),observation_unit:$('unit').value,missing_policy:$('missing').value,table_id:$('table').value||null};
 if(state.selected.length)spec.row_ids=[...state.selected];return spec;
}
function renderParameters(values={}){
 $('parameters').replaceChildren();const method=currentMethod();if(!method)return;
 for(const[name,prop]of Object.entries(method.parameters.properties||{})){
  const label=text('label',name.replaceAll('_',' '));let input;const value=values[name]??prop.default;
  if(prop.enum){input=document.createElement('select');for(const v of prop.enum)input.append(option(v,v));if(value!==undefined)input.value=value;}
  else if(prop.type==='boolean'){input=document.createElement('input');input.type='checkbox';input.checked=!!value;label.className='check';}
  else if(['number','integer'].includes(prop.type)){input=document.createElement('input');input.type='number';input.step=prop.type==='integer'?'1':'any';if(prop.minimum!==undefined)input.min=prop.minimum;if(prop.maximum!==undefined)input.max=prop.maximum;input.value=value??'';}
  else if(prop.type==='string'){input=document.createElement('input');input.value=value??'';}
  else{input=document.createElement('textarea');input.rows=2;input.spellcheck=false;input.dataset.json='true';input.value=value===undefined?'':JSON.stringify(value);}
  input.dataset.parameter=name;input.setAttribute('aria-label',name.replaceAll('_',' '));input.addEventListener('change',markDirty);label.append(input);$('parameters').append(label);
 }
 $('assumptions').replaceChildren(...method.assumptions.map(a=>text('li',a)));
}
function renderRoles(values={}){
 $('roles').replaceChildren();const method=currentMethod();if(!method)return;
 const roles=[...method.roles];if(method.id==='resampling.bootstrap')roles.push('y','key');
 for(const role of roles){const label=text('label',role.replaceAll('_',' '));const select=document.createElement('select');select.dataset.role=role;select.setAttribute('aria-label',`Input role ${role}`);if(['predictors','columns'].includes(role)){select.multiple=true;select.size=3;}else select.append(option('','Select column'));
  for(const col of state.table?.columns||[]){const o=option(col.id,`${col.label} · ${col.type}${col.unit?' · '+col.unit:''}`);if(Array.isArray(values[role])?values[role].includes(col.id):values[role]===col.id)o.selected=true;select.append(o);}select.addEventListener('change',markDirty);label.append(select);$('roles').append(label);
 }
}
async function refreshProjects(selected){
 const list=await api('/projects');$('project').replaceChildren(...list.map(p=>option(p.id,p.title)));if(selected&&list.some(p=>p.id===selected))$('project').value=selected;
 if($('project').value)await loadProject($('project').value);
}
async function loadProject(id){
 if(state.project&&state.project.id!==id){state.table=null;state.selected=[];state.result=null;state.resultId=null;state.plot=null;state.animationJob=null;state.animationDownload=null;state.evidenceDownload=null;$('table').value='';$('data-table').replaceChildren();$('profile').textContent='';for(const name of ['cards','chart','figure-chart','timeline-chart','diagnostics'])$(name).replaceChildren();$('result-json').textContent='';$('freshness').textContent='No result yet';$('export').disabled=true;$('evidence-download').hidden=true;$('download-animation').hidden=true;renderRoles();}
 state.project=await api('/projects/'+id);localStorage.setItem('aether-current-project',id);$('revision').textContent='Saved revision '+state.project.revision;$('status').textContent=`Project ${state.project.title} · ${id.slice(0,8)} · local CPU`;
 const old=$('table').value;$('table').replaceChildren(option('','Declarative model (no table)'),...state.project.tables.map(t=>option(t,t.slice(0,16)+'…')));if(state.project.tables.includes(old))$('table').value=old;
 $('history').replaceChildren(option('','Choose a saved result'),...state.project.results.slice().reverse().map((r,i)=>option(r,`Result revision ${state.project.results.length-i} · ${r.slice(0,12)}…`)));
}
async function loadTable(tid){
 state.table=tid?await api(`/tables/${tid}?project_id=${state.project.id}`):null;
 if(state.table){const t=document.createElement('table'),head=document.createElement('thead'),row=document.createElement('tr');row.append(text('th','Stable row ID'),...state.table.columns.map(c=>text('th',c.label)));head.append(row);t.append(head);const body=document.createElement('tbody');state.table.rows.forEach((r,i)=>{const tr=document.createElement('tr');tr.append(text('td',state.table.row_ids[i]),...r.map(v=>text('td',v===null?'[missing]':String(v))));body.append(tr);});t.append(body);$('data-table').replaceChildren(t);$('profile').textContent=pretty(await api(`/tables/${tid}/profile?project_id=${state.project.id}`));}
 renderRoles();
}
async function applySpec(spec){
 $('method').value=spec.method;renderParameters(spec.parameters||{});$('missing').value=spec.missing_policy||'error';$('seed').value=spec.seed??2026;$('unit').value=spec.observation_unit||'independent observation';state.selected=spec.row_ids||[];
 await loadProject(state.project.id);$('table').value=spec.table_id||'';await loadTable(spec.table_id);renderRoles(spec.roles||{});$('spec-json').value=pretty(spec);saveDraft();
}
function tab(name){for(const b of document.querySelectorAll('[data-tab]'))b.setAttribute('aria-pressed',b.dataset.tab===name?'true':'false');for(const n of ['analysis','data','experiment','figure'])$(n+'-panel').hidden=n!==name;}
function display(value){if(value===null)return'Unavailable';if(typeof value==='object')return value?.state||JSON.stringify(value);return typeof value==='number'?value.toPrecision(6):String(value);}
async function showResult(rid){
 state.animationJob=null;state.resultId=rid;state.result=await api(`/results/${rid}?project_id=${state.project.id}`);state.dirty=false;$('freshness').textContent='Saved result · '+state.result.status;$('export').disabled=false;$('result-json').textContent=pretty(state.result);$('cards').replaceChildren();
 for(const key of ['estimate','posterior_mean','mean','statistic','df','p','mcse','eta_squared','sse'])if(key in state.result.values){const card=text('div','', 'card');card.append(text('small',key.replaceAll('_',' ')),text('strong',display(state.result.values[key])));$('cards').append(card);}
 const ci=state.result.values.interval;if(ci){const c=text('div','','card');c.append(text('small',`${ci.level*100}% ${ci.kind} interval`),text('strong',ci.bounds.map(display).join(' → ')));$('cards').append(c);}
 $('diagnostics').replaceChildren(...state.result.diagnostics.map(d=>text('div',`${d.code}: ${d.message}`,'diagnostic')));$('diagnostics').append(text('p',`Included ${state.result.counts.included}; excluded ${state.result.counts.excluded}. Input ${state.result.input_hashes.map(x=>x.slice(0,12)).join(', ')||'declarative model'}.`,'muted'));
 const method=state.result.method,v=state.result.values;let views=['default'];if(method.startsWith('distribution.'))views.push(...(method==='distribution.fit'?['ecdf','qq']:['cdf']),...(v.samples?.length?['sample']:[]));else if(method==='regression.ols')views.push('qq','coefficients','leverage',...(v.fit_grid?['fit']:[]));else if(method.startsWith('bayes.'))views.push('predictive');else if(method==='descriptive.summary')views.push('ecdf','box','points',...(v.violin?['violin']:[]));else if(method==='descriptive.covariance')views.push('spearman');for(const o of $('plot-kind').options){o.hidden=!views.includes(o.value);o.disabled=o.hidden;}if(!views.includes($('plot-kind').value))$('plot-kind').value='default';
 await refreshPlot();$('seek').value=100;renderTimeline();
 try{const current=await post('/analyses/validate',readSpec());state.dirty=current.spec_hash!==state.result.spec_hash;}catch{state.dirty=true;}$('freshness').textContent=state.dirty?'Prior result · specification edited':'Saved result · '+state.result.status;
}
function plotSettings(){
 const s={width:Number($('plot-width').value),height:Number($('plot-height').value),palette:$('palette').value,
 font_size:Number($('plot-font').value),show_legend:$('plot-legend').checked,x_scale:$('plot-x-scale').value,y_scale:$('plot-y-scale').value};
 for(const [id,key] of [['plot-title','title'],['plot-x-label','x_label'],['plot-y-label','y_label'],['plot-note','user_annotation']])if($(id).value)s[key]=$(id).value;
 for(const axis of ['x','y']){const lo=$('plot-'+axis+'-min').value,hi=$('plot-'+axis+'-max').value;if(lo!==''||hi!==''){if(lo===''||hi==='')throw new Error('Provide both axis bounds or neither.');s[axis+'_limits']=[Number(lo),Number(hi)];}}
 return s;
}
async function refreshPlot(){if(!state.resultId)return;state.plot=await post('/plots',{project_id:state.project.id,result_id:state.resultId,kind:$('plot-kind').value,settings:plotSettings()});const selected=rid=>{state.selected=state.selected.includes(rid)?state.selected.filter(x=>x!==rid):[...state.selected,rid];$('status').textContent=`Selected ${state.selected.length} row IDs for the next explicit analysis run.`;markDirty();};draw($('chart'),state.plot,selected);draw($('figure-chart'),state.plot,selected);$('chart-notes').textContent=state.plot.annotations.join(' ');$('figure-hash').textContent=`Exact source result ${state.plot.result_id}. Settings are recorded with every static export.`;}
async function poll(){
 const id=state.job;if(!id)return;let job;
 try{job=await api('/jobs/'+id);}catch(err){if(state.job===id){showError(err);setTimeout(()=>poll().catch(showError),1000);}return;}
 if(state.job!==id)return;
 $('run-state').textContent=`${job.state} · ${job.completed}/${job.planned}`;
 if(['succeeded','failed','cancelled','interrupted'].includes(job.state)){
  state.completing=true;syncControls();
  try{if(job.state==='succeeded'){if(job.operation==='animation'){state.animationJob=job.id;state.animationFrames=job.planned;state.animationDownload=job.download;$('download-animation').hidden=false;$('seek').value=0;await renderTimeline();}else{await loadProject(job.project_id);await showResult(job.result_id);}}else if(job.error)throw new Error(job.error.code+': '+job.error.message);}
  finally{state.job=null;state.completing=false;syncControls();}
  return;
 }
 setTimeout(()=>poll().catch(showError),250);
}
async function download(path){const r=await fetch(path,{headers:{'X-Aether-Token':state.token}});if(!r.ok)throw new Error('Download failed');const url=URL.createObjectURL(await r.blob()),a=document.createElement('a');a.href=url;a.download='aetherstats-export.'+path.split('.').pop();a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);}
async function renderTimeline(){const fraction=Number($('seek').value)/100;if(state.animationJob){const index=Math.min(state.animationFrames-1,Math.floor(fraction*state.animationFrames));const plot=await api(`/jobs/${state.animationJob}/frames/${index}`);draw($('timeline-chart'),plot);$('frame-label').textContent=`Stored scheduled frame ${index+1}/${state.animationFrames}`;return;}if(!state.result||!state.plot)return;const plot=structuredClone(state.plot);let count=0;if(state.result.values.checkpoints){count=Math.max(1,Math.ceil(fraction*state.result.values.checkpoints.length));for(const s of plot.series){if(s.label==='Analytic target')continue;s.x=s.x.slice(0,count);s.y=s.y.slice(0,count);if(s.upper)s.upper=s.upper.slice(0,count);}$('frame-label').textContent=`Stored checkpoint ${count}/${state.result.values.checkpoints.length}`;}else{$('frame-label').textContent='No running checkpoints in this result';}draw($('timeline-chart'),plot);}
bind('new-project','click',()=>{$('new-dialog').showModal();});
bind('create-project','click',async e=>{e.preventDefault();const p=await post('/projects',{title:$('project-title').value});$('new-dialog').close();await refreshProjects(p.id);});
bind('project','change',async()=>loadingConfiguration(async()=>{await loadProject($('project').value);const draft=localStorage.getItem('aether-draft-'+state.project.id);if(draft)await applySpec(JSON.parse(draft));else{state.result=null;state.resultId=null;$('cards').replaceChildren(text('p','Choose an analysis to begin.'));}}));
bind('method','change',()=>{renderParameters();renderRoles();markDirty();});bind('table','change',async()=>loadingConfiguration(async()=>{await loadTable($('table').value);state.selected=[];markDirty();}));
for(const id of ['missing','seed','unit'])bind(id,'change',markDirty);
for(const b of document.querySelectorAll('[data-tab]'))b.addEventListener('click',()=>tab(b.dataset.tab));
bind('preview','click',async()=>{const f=$('csv').files[0];if(!f)throw new Error('Select a local CSV first.');const data=new FormData();data.append('file',f);data.append('delimiter',$('delimiter').value);const p=await api('/tables/preview',{method:'POST',body:data});$('schema').value=pretty(p.proposed_schema);$('preview-notice').textContent=p.notice;$('accept-schema').checked=false;});
bind('import','click',async()=>{if(!$('accept-schema').checked)throw new Error('Review the schema, then check explicit acceptance.');const f=$('csv').files[0];if(!f)throw new Error('Select a CSV first.');const data=new FormData();for(const[k,v]of Object.entries({project_id:state.project.id,schema:$('schema').value,delimiter:$('delimiter').value,decimal:$('decimal').value,missing_tokens:$('missing-tokens').value}))data.append(k,v);data.append('file',f);const r=await api('/tables/import',{method:'POST',body:data});await loadProject(state.project.id);$('table').value=r.table_id;await loadTable(r.table_id);markDirty();});
bind('transform','click',async()=>{if(!$('table').value)throw new Error('Choose a snapshot first.');const r=await post('/tables/'+$('table').value+'/transform',{project_id:state.project.id,operation:JSON.parse($('transform-spec').value)});await loadProject(state.project.id);$('table').value=r.table_id;await loadTable(r.table_id);state.selected=[];markDirty();});
for(const [id,safe]of [['raw-table-export',false],['safe-table-export',true]])bind(id,'click',async()=>{if(!$('table').value)throw new Error('Choose a snapshot first.');const r=await post('/tables/'+$('table').value+'/export',{project_id:state.project.id,spreadsheet_safe:safe});await download(r.download);});
bind('run','click',async()=>startJob(async()=>{const spec=readSpec(),project_id=state.project.id;await post('/analyses/validate',spec);const job=await post('/analyses/run',{project_id,spec});saveDraft();return job;}));
bind('cancel','click',async()=>{if(state.job)await post('/jobs/'+state.job+'/cancel',{});});
bind('apply-spec','click',async()=>loadingConfiguration(async()=>{const s=JSON.parse($('spec-json').value);await post('/analyses/validate',s);await applySpec(s);markDirty();}));
bind('history','change',async()=>{if($('history').value){await showResult($('history').value);$('freshness').textContent='Prior saved revision · inspect its specification';}});
bind('export','click',async()=>{const r=await post('/exports',{project_id:state.project.id,result_id:state.resultId,format:$('export-format').value,kind:$('plot-kind').value,settings:plotSettings()});await download(r.download);state.evidenceDownload=r.evidence_bundles?.[0];$('evidence-download').hidden=!state.evidenceDownload;});
bind('evidence-download','click',async()=>{if(state.evidenceDownload)await download(state.evidenceDownload);});
bind('pack','click',async()=>{const r=await post('/exports',{project_id:state.project.id,format:'zip'});await download(r.download);});
bind('open-bundle','click',()=>{$('bundle').click();});
bind('bundle','change',async()=>{const f=$('bundle').files[0];if(!f)return;$('bundle').value='';await loadingConfiguration(async()=>{const data=new FormData();data.append('file',f);const p=await api('/projects/unpack',{method:'POST',body:data});await refreshProjects(p.id);});});
bind('theme','click',()=>{document.body.classList.toggle('dark');localStorage.setItem('aether-theme',document.body.classList.contains('dark')?'dark':'light');});
bind('prepare-animation','click',async()=>{if($('animation-source').value==='stored'){state.animationJob=null;$('animation-specs').value='';return;}const r=await post('/animation-plans/'+$('animation-source').value+'/prepare',{project_id:state.project.id,duration:Number($('duration').value),fps:Number($('fps').value)});$('animation-specs').value=pretty(r.specs);$('animation-format').value='png';});
bind('export-animation','click',async()=>startJob(async()=>{const settings={format:$('animation-format').value,duration:Number($('duration').value),fps:Number($('fps').value),width:Number($('plot-width').value),height:Number($('plot-height').value)};if($('animation-source').value==='stored')settings.result_id=state.resultId;else settings.specs=JSON.parse($('animation-specs').value);return post('/animations/run',{project_id:state.project.id,settings});}));
bind('download-animation','click',async()=>{if(state.animationDownload)await download(state.animationDownload);});
bind('update-figure','click',refreshPlot);bind('seek','input',renderTimeline);bind('play','click',()=>{if(state.timer){clearInterval(state.timer);state.timer=null;return;}if(Number($('seek').value)>=100)$('seek').value=0;state.timer=setInterval(()=>{$('seek').value=Math.min(100,Number($('seek').value)+2);renderTimeline();if(Number($('seek').value)>=100){clearInterval(state.timer);state.timer=null;}},150);});
async function init(){
 state.token=(await api('/session')).token;state.methods=await api('/methods');$('method').replaceChildren(...state.methods.map(m=>option(m.id,m.title)));renderParameters();renderRoles();
 const gallery=await api('/gallery');for(const e of gallery){const b=document.createElement('button');b.append(text('span',e.id),document.createTextNode(e.title));b.addEventListener('click',async()=>{try{clearError();await loadingConfiguration(async()=>{const spec=await post(`/gallery/${e.id}/prepare`,{project_id:state.project.id});await applySpec(spec);$('work-title').textContent=e.title;tab('analysis');markDirty();});}catch(err){showError(err);}});$('gallery').append(b);}
 await refreshProjects(localStorage.getItem('aether-current-project'));if(!state.project){const p=await post('/projects',{title:'My first local project'});await refreshProjects(p.id);}const draft=localStorage.getItem('aether-draft-'+state.project.id);if(draft)await applySpec(JSON.parse(draft));if(state.project.results.length)await showResult(state.project.results[state.project.results.length-1]);
 if(localStorage.getItem('aether-theme')==='dark')document.body.classList.add('dark');
}
init().catch(showError);
