const NS='http://www.w3.org/2000/svg';
const colors=['#17858a','#b05020','#8264b5','#40965a','#b2577e'];
function node(tag,attrs={},text){const n=document.createElementNS(NS,tag);for(const[k,v]of Object.entries(attrs))n.setAttribute(k,v);if(text!==undefined)n.textContent=text;return n;}
export function draw(container,plot,onSelect){
 container.replaceChildren();if(!plot?.series?.length){container.textContent='No estimable chart for this result.';return;}
 const w=760,h=410,m={l:70,r:24,t:38,b:65},flat=plot.series;
 const xs=flat.flatMap(s=>s.x).filter(Number.isFinite),ys=flat.flatMap(s=>[...s.y,...(s.upper||[])]).filter(Number.isFinite);
 if(!xs.length||!ys.length){container.textContent='All plotted values are undefined.';return;}
 function bounds(v,provided,zero,log){let a=provided?.[0]??Infinity,b=provided?.[1]??-Infinity;if(!provided)for(const value of v){a=Math.min(a,value);b=Math.max(b,value);}if(!provided){if(log){const factor=a===b?1.1:Math.pow(b/a,.06);a/=factor;b*=factor;}else{if(zero)a=Math.min(0,a);if(a===b){a-=Math.max(1,Math.abs(a)*.1);b+=Math.max(1,Math.abs(b)*.1);}else{let p=(b-a)*.06;a-=p;b+=p;}}}return[a,b];}
 const xb=bounds(xs,plot.x_limits,false,plot.x_scale==='log'),yb=bounds(ys,plot.y_limits,flat.some(s=>['sticks','bars'].includes(s.kind)),plot.y_scale==='log');
 const scale=(v,b,start,end,log)=>start+(end-start)*((log?Math.log(v):v)-(log?Math.log(b[0]):b[0]))/((log?Math.log(b[1]):b[1])-(log?Math.log(b[0]):b[0]));
 const X=v=>scale(v,xb,m.l,w-m.r,plot.x_scale==='log'),Y=v=>scale(v,yb,h-m.b,m.t,plot.y_scale==='log');
 const svg=node('svg',{viewBox:`0 0 ${w} ${h}`,role:'img','aria-label':plot.title,'font-size':plot.font_size||11});svg.append(node('title',{},plot.title));
 for(let i=0;i<5;i++){const x=plot.x_scale==='log'?xb[0]*Math.pow(xb[1]/xb[0],i/4):xb[0]+(xb[1]-xb[0])*i/4,y=plot.y_scale==='log'?yb[0]*Math.pow(yb[1]/yb[0],i/4):yb[0]+(yb[1]-yb[0])*i/4;svg.append(node('line',{x1:m.l,x2:w-m.r,y1:Y(y),y2:Y(y),class:'grid'}),node('text',{x:m.l-9,y:Y(y)+4,'text-anchor':'end'},y.toPrecision(3)),node('text',{x:X(x),y:h-m.b+22,'text-anchor':'middle'},x.toPrecision(3)));}
 flat.forEach((s,i)=>{const color=plot.palette==='grayscale'?`hsl(0 0% ${20+i*10}%)`:colors[i%colors.length];let path='',previous=null;
  if(s.kind==='heatmap'){s.x.forEach((x,j)=>{const v=s.color_values[j],fill=v===null?'#eeeeee':`hsl(${v>=0?5:210} ${plot.palette==='grayscale'?0:55}% ${96-Math.abs(v)*20}%)`;const rect=node('rect',{x:X(x-.5),y:Y(s.y[j]+.5),width:Math.abs(X(x+.5)-X(x-.5)),height:Math.abs(Y(s.y[j]-.5)-Y(s.y[j]+.5)),fill,stroke:'#888'});rect.append(node('title',{},v===null?'Undefined correlation':String(v)));svg.append(rect,node('text',{x:X(x),y:Y(s.y[j])+4,'text-anchor':'middle',class:'cell-label'},v===null?'///':v.toFixed(2)));});return;}
  s.x.forEach((x,j)=>{const y=s.y[j];if(!Number.isFinite(x)||!Number.isFinite(y)){previous=null;return;}const px=X(x),py=Y(y);if(s.kind==='points'){const n=node('circle',{cx:px,cy:py,r:4,fill:color,tabindex:s.row_ids?'0':'-1'});n.append(node('title',{},`${s.label}: (${x}, ${y})${s.row_ids?' · '+s.row_ids[j]:''}`));if(s.row_ids){n.addEventListener('click',()=>onSelect?.(s.row_ids[j]));n.addEventListener('keydown',e=>{if(e.key==='Enter')onSelect?.(s.row_ids[j]);});}svg.append(n);}else if(['sticks','bars'].includes(s.kind)){svg.append(node('line',{x1:px,x2:px,y1:Y(0),y2:py,stroke:color,'stroke-width':s.kind==='bars'?(s.widths?Math.abs(X(x+s.widths[j]/2)-X(x-s.widths[j]/2)):Math.max(2,(w-m.l-m.r)/s.x.length*.8)):2}));}else{path+=previous===null?`M${px},${py}`:s.kind==='step'?`H${px}V${py}`:`L${px},${py}`;previous=j;}});
  if(s.kind==='band'&&s.upper){const good=s.x.map((x,j)=>[x,s.y[j],s.upper[j]]).filter(r=>r.every(Number.isFinite));if(good.length){const top=[...good].reverse().map(r=>`L${X(r[0])},${Y(r[2])}`).join('');svg.append(node('path',{d:good.map((r,j)=>`${j?'L':'M'}${X(r[0])},${Y(r[1])}`).join('')+top+'Z',fill:color,opacity:.18}));}}
  else if(path)svg.append(node('path',{d:path,fill:'none',stroke:color,'stroke-width':2,'stroke-dasharray':i%2?'6 3':''}));
  if(plot.show_legend!==false)svg.append(node('text',{x:m.l+(i%3)*210,y:16+Math.floor(i/3)*16,fill:color},s.label));
 });
 svg.append(node('text',{x:w/2,y:h-10,'text-anchor':'middle'},plot.x_label),node('text',{transform:`translate(16 ${h/2}) rotate(-90)`,'text-anchor':'middle'},plot.y_label));container.append(svg);
}
