const $=id=>document.getElementById(id), labels=['Age','Income','Spending score','Website visits','Support tickets','Total spend'], presets=[[30,50000,50,8,1,12000],[30,50000,20,2,10,12000],[30,50000,95,30,0,12000]], names=['Default','Customer 1','Customer 2'], keys=['age','income','spending_score','website_visits','support_tickets','total_spend']
const fmt=v=>v.toLocaleString('en-US',{maximumFractionDigits:2}),amount=v=>v.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}), pct=v=>(v*100).toFixed(2)+'%', rank=Object.keys(M.groups).sort((a,b)=>M.groups[a].total_spend-M.groups[b].total_spend), group=i=>['Lower spend','Mid spend','Higher spend'][rank.indexOf(String(i))]
let current,tab='insights',measure=5,cmp=6,dataset=0,rule=0
const saved=new Map()
$('fields').innerHTML=labels.map((k,i)=>'<label>'+k+(i===2?'<output id="val"></output>':'')+'<input required id="n'+i+'" type="'+(i===2?'range':'number')+'" min="'+(i===0?18:0)+'" max="'+[100,1e9,100,1e6,1e6,1e9][i]+'" step="'+([1,5].includes(i)?'any':1)+'"></label>').join('')
function dirty(){$('val').value=$('n2').value;$('status').textContent='Showing '+current.name+' · Submit to apply edits'}
function load(){let i=$('sample').selectedIndex;presets[i].forEach((v,k)=>$('n'+k).value=v);$('comment').value=['','Terrible service','Excellent service'][i];$('val').value=$('n2').value;solve()}
function solve(){
 const x=labels.map((_,i)=>Number($('n'+i).value)), t=$('comment').value.trim(), s=t?window.vader.polarity_scores(t):null
 const label=!s?'No feedback':s.compound>=.05?'Positive':s.compound<=-.05?'Negative':'Neutral', name=$('sample').value
 const r=infer(x),g=M.groups[r.segment]
 const action=s?.pos&&s.neg?'Ask what worked well and which part needs attention.':label==='Negative'?'Acknowledge the complaint and check whether the last case was resolved.':label==='Positive'?'Thank the customer and ask what made the experience easy.':'Ask about the latest customer interaction.'
 const follow=x[4]>g.support_tickets?'Look for repeated issues across '+x[4]+' tickets. The segment median is '+g.support_tickets+'.':x[3]<g.website_visits?'Ask about obstacles to using the website. Visits are below the segment median.':'Keep the usual follow-up schedule unless a new issue arises.'
 current={...r,x,name,s,label,action,follow};saved.set(name,current)
 $('status').textContent=name+' · Submitted values'
 $('metrics').innerHTML=[['CLTV · synthetic units',amount(r.value)],['Segment '+r.segment,group(r.segment)],['Review priority',r.priority],['Sentiment',label]].map(([k,v])=>'<div><small>'+k+'</small><b>'+v+'</b></div>').join('')
 render()
}
const card=(title,body)=>'<article><h2>'+title+'</h2>'+body+'</article>',note=t=>'<p class="muted">'+t+'</p>',pair=(k,v)=>'<div class="pair"><span>'+k+'</span><b>'+v+'</b></div>',bar=(n,cut=false,color='#0b8578')=>'<div class="track"><i style="background:'+color+';width:'+100*n+'%"></i>'+(cut?'<em style="left:'+100*M.threshold+'%"></em>':'')+'</div>'
function picker(label,items,index,id){return '<label>'+label+'<select id="'+id+'">'+items.map((s,i)=>'<option '+(index===i?'selected':'')+'>'+s+'</option>').join('')+'</select></label>'}
function chart(rows){let max=Math.max(...rows.map(r=>r[1]))||1;return rows.map(([k,v],i)=>pair(k,v>0&&v<1?v.toFixed(4):fmt(v))+bar(v/max,false,i?'#496da4':'#08776c')).join('')}
function render(){
 document.querySelectorAll('nav button').forEach(b=>{b.classList.toggle('active',b.dataset.tab===tab);b.setAttribute('aria-pressed',String(b.dataset.tab===tab))})
 const {x,s,terms,score,label,action,follow,name}=current
 let html=''
 if(tab==='insights'){
 const sentiment=s?'<b>'+label+'</b> · Compound '+s.compound.toFixed(4)+' · English VADER<div class="track" style="overflow:hidden">'+['pos','neu','neg'].map((k,i)=>'<i style="border-radius:0;width:'+100*s[k]+'%;background:'+['#0c8876','#9caec5','#bf5846'][i]+'"></i>').join('')+'</div>'+pair('Positive '+pct(s.pos)+' · Neutral '+pct(s.neu)+' · Negative '+pct(s.neg),'')+note('Shares describe wording. Sarcasm and mixed languages can be misread.'):note('Add an English comment and generate insights to see the sentiment breakdown.')
 html='<div class="two">'+card('Suggested follow-up','<p class="step"><b>01</b>'+action+'</p><p class="step"><b>02</b>'+follow+'</p>'+note('Rule-based suggestions · No outreach is sent.'))+card('Review score',pair(score.toFixed(4),'Cutoff '+M.threshold.toFixed(4))+bar(score,true)+'<p class="warning">Experimental ranking only. This score is not a churn probability.</p>')+'</div>'+card('Feedback analysis',sentiment)+card('What shaped the review score?',terms.map((v,i)=>pair(labels[[4,3,2][i]]+' · '+x[[4,3,2][i]]+' vs mean '+fmt(M.review.mean[i]),(v>0?'+':'')+v.toFixed(3))).join('')+note('Contributions are in log-odds relative to the training mean. Feedback is excluded.'))+card('Segment comparison',picker('Compare with group medians',labels,measure,'measure')+chart([[name,x[measure]],...rank.map(k=>[group(k),M.groups[k][keys[measure]]])]))
 }else if(tab==='compare'){
 const rows=Array.from(saved.values())
 html=card('Submitted profiles',note('Choose another example to add it. Resubmitting updates that profile until you refresh.')+picker('Choose a measure',[...labels,'Estimated CLTV','Review score'],cmp,'cmp')+chart(rows.map(r=>[r.name,[...r.x,r.value,r.score][cmp]]))+'<div class="scroll"><table><thead><tr><th>Profile</th><th>Segment</th><th>CLTV</th><th>Score</th><th>Priority</th><th>Sentiment</th></tr></thead><tbody>'+rows.map(r=>'<tr>'+[r.name,group(r.segment),amount(r.value),r.score.toFixed(4),r.priority,r.label].map(t=>'<td>'+t+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>')
 }else{
 const m=M.evaluation[['new_simulations','reviewed_split','prior_simulation'][dataset]][['selected','previous','majority'][rule]],[[tn,fp],[fn,tp]]=m.matrix
 html=card('Churn review performance',picker('Evaluation set',['12,000 new simulations','120 previously reviewed profiles','600 earlier simulations'],dataset,'dataset')+picker('Decision rule',['Current priority','Previous candidate','Majority baseline'],rule,'rule')+'<div class="two"><div class="matrix">'+['Correctly skipped','False alarms','Missed churners','Churners flagged'].map((k,i)=>'<div class="'+(i===1||i===2?'miss':'')+'">'+k+'<b>'+fmt([tn,fp,fn,tp][i])+'</b></div>').join('')+'</div><div>'+['Precision','Recall','F1','Average precision'].map((k,i)=>{let v=m[['precision','recall','f1','average_precision'][i]];return pair(k,pct(v))+bar(v)}).join('')+'</div></div>'+note('Flagged '+fmt(tp+fp)+' profiles and identified '+fmt(tp)+' of '+fmt(tp+fn)+' simulated churners. Precision is shown as zero when no profiles are flagged.'))
 }
 $('panel').innerHTML=html
}
$('panel').onchange=e=>{let i=e.target.selectedIndex;switch(e.target.id){case 'measure':measure=i;break;case 'cmp':cmp=i;break;case 'rule':rule=i;break;case 'dataset':dataset=i}render();$(e.target.id).focus({preventScroll:true})}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;render()})
$('form').onsubmit=e=>{e.preventDefault();solve()}
$('form').oninput=dirty;$('sample').onchange=load
$('download').onclick=()=>{
 const d=new window.jspdf.jsPDF(),r=current
 d.setFillColor('#10294a').rect(0,0,210,41,'F');d.setTextColor('#ffffff').setFontSize(12).text('COGNITIVE CUSTOMER INSIGHTS   /   SIMULATION',16,15).setFontSize(22).text(r.name+'   /   Review brief',16,31)
 let y=54
 function line(t,size=12){d.setTextColor(size===12?'#16314c':'#08776c').setFontSize(size);let lines=d.splitTextToSize(t,174);d.text(lines,16,y);y+=lines.length*6+4}
 line(group(r.segment)+'   /   '+r.priority+' review priority',16)
 line('Estimated CLTV: '+amount(r.value)+' synthetic units')
 line('Review score: '+r.score.toFixed(4)+'     Cutoff: '+M.threshold.toFixed(4))
 line('Sentiment: '+r.label+(r.s?'   |   VADER compound: '+r.s.compound.toFixed(4):''))
 if(r.s)line('Positive '+pct(r.s.pos)+'    Neutral '+pct(r.s.neu)+'    Negative '+pct(r.s.neg))
 line('Submitted profile',16)
 labels.forEach((k,i)=>line(k+': '+fmt(r.x[i])))
 line('Suggested follow-up',16);line(r.action);line(r.follow)
 line('Model contributions in log-odds',16)
 line(r.terms.map((v,i)=>labels[[4,3,2][i]]+' '+v.toFixed(3)).join('   |   '))
 line('Synthetic examples only. The score is not a churn probability. Feedback affects suggestions only. No raw feedback is included.')
 d.save('Customer-review.pdf')
}
load()
