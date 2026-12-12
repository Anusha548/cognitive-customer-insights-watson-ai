'use strict';
const fieldsCSV=['customer_id',...keys,'feedback'], tones=['Positive','Neutral','Negative','No feedback'], segs=rank.map(group),colors=['#08867a','#7b90ab','#c55344','#c4cedb'],bins=['<5k','5–10k','10–20k','20–40k','40k+']
let all=[], filtered=[],page=0,origin='Synthetic demo',generation=0
function parseCustomers(raw){
 const fail=message=>{throw new Error(message)}
 const parsed=Papa.parse(raw.replace(/^\uFEFF/,''),{delimiter:',',skipEmptyLines:'greedy'})
 if(parsed.errors.length)fail('CSV formatting error. Check quoted comments and commas.')
 const head=(parsed.data.shift()||[]).map(k=>k.trim().toLowerCase())
 if(new Set(head).size!==head.length||head.some(k=>!fieldsCSV.includes(k))||fieldsCSV.slice(0,-1).some(k=>!head.includes(k)))fail('Check the headers against Sample CSV. Only feedback may be omitted.')
 if(!parsed.data.length||parsed.data.length>5000)fail('Choose a file with 1 to 5,000 customer rows.')
 const seen=new Set()
 return parsed.data.map((a,i)=>{
  const err=s=>fail('Data row '+(i+1)+' · '+s)
  if(a.length!==head.length)err('Column count differs from the header.')
  const get=k=>(a[head.indexOf(k)]||'').trim(),id=get('customer_id'),feedback=get('feedback')
  if(!/^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/.test(id))err('Use a valid anonymized customer ID.')
  if(seen.has(id.toLowerCase()))err('Duplicate customer ID.')
  seen.add(id.toLowerCase())
  if(feedback.length>500||feedback.includes('\ufffd'))err('Use UTF-8 feedback up to 500 characters.')
  const x=keys.map((k,j)=>{
   let s=get(k),v=Number(s)
   if(!/^\d+(?:\.\d+)?$/.test(s)||v<(j===0?18:0)||v>[100,1e9,100,1e6,1e6,1e9][j]||([0,3,4].includes(j)&&!Number.isInteger(v)))err('Invalid '+k+'. See CSV format.')
   return v
  })
  const r=infer(x),s=feedback?window.vader.polarity_scores(feedback):null
  const tone=!s?tones[3]:s.compound>=.05?tones[0]:s.compound<=-.05?tones[2]:tones[1]
  let action=s?.pos&&s.neg?'Clarify what worked and what needs attention.':tone==='Negative'?'Acknowledge the complaint and check resolution.':tone==='Positive'?'Thank the customer and ask what worked well.':'Ask about the most recent experience.'
  if(x[4]>M.groups[r.segment].support_tickets)action+=' Review recurring support issues.'
  else if(x[3]<M.groups[r.segment].website_visits)action+=' Ask about barriers to using the site.'
  return {...r,x,id,tone,feedback,action,segmentName:group(r.segment)}
 })
}
function summary(rows){
 const n=rows.length,counts=(values,key)=>values.map(v=>rows.filter(r=>r[key]===v).length)
 const hist=bins.map(()=>0)
 rows.forEach(r=>hist[[5000,10000,20000,40000,Infinity].findIndex(v=>r.value<v)]++)
 return {n,seg:counts(segs,'segmentName'),tone:counts(tones,'tone'),high:rows.filter(r=>r.priority==='Higher').length,avg:rows.reduce((v,r)=>v+r.value,0)/(n||1),hist}
}
function refresh(){
 const q=$('query').value.trim().toLowerCase()
 filtered=all.filter(r=>r.id.toLowerCase().includes(q)&&[['segment','segmentName'],['priority','priority'],['tone','tone']].every(([id,k])=>!$(id).selectedIndex||$(id).value===r[k]))
 filtered.sort([(a,b)=>b.score-a.score,(a,b)=>b.value-a.value,(a,b)=>b.x[4]-a.x[4],(a,b)=>a.id.localeCompare(b.id)][$('sort').selectedIndex])
 page=0
 const {n,seg,tone,high,avg,hist}=summary(filtered),fraction=v=>n?(100*v/n).toFixed(1)+'%':'—'
 $('source').textContent=origin+' · '+fmt(all.length)+' customers · Local analysis'
 $('kpis').innerHTML=[['Matching customers',fmt(n),'of '+fmt(all.length)+' loaded'],['Higher priority',fmt(high),fraction(high)+' of selection'],['Mean CLTV',n?fmt(Math.round(avg)):'—','Synthetic units'],['Negative feedback',fmt(tone[2]),fraction(tone[2])+' of selection']].map(([a,b,c])=>'<div><small>'+a+'</small><b>'+b+'</b><small>'+c+'</small></div>').join('')
 let acc=0
 const gradient=tone.map((v,i)=>{let start=acc;acc+=100*v/(n||1);return colors[i]+' '+start+'% '+acc+'%'}).join(',')
 $('charts').innerHTML=n?
 card('Spending segments',segs.map((s,i)=>'<button class="segmentRow" data-pick="segment" data-name="'+s+'">'+pair(s,fmt(seg[i]))+bar(seg[i]/n,false,['#90b6cd','#466e9b','#0b8278'][i])+'</button>').join(''))+
 card('Feedback mix','<div class="mix"><div class="donut" style="background:conic-gradient('+gradient+')"><strong>'+fraction(tone[0])+'<small>positive</small></strong></div><div class="legend">'+tones.map((s,i)=>'<button class="pair" data-pick="tone" data-name="'+s+'"><span><i style="color:'+colors[i]+'">●</i> '+s+'</span><b>'+tone[i]+'</b></button>').join('')+'</div></div>')+
 card('Estimated lifetime value','<div class="histogram">'+hist.map((v,i)=>'<div>'+v+'<i style="height:'+v*68/Math.max(...hist)+'%"></i>'+bins[i]+'</div>').join('')+'</div>'):''
 $('summary').disabled=$('csvout').disabled=!n
 drawRows()
}
function drawRows(){
 const start=page*10,total=filtered.length
 $('count').textContent=total?'Showing '+(start+1)+'–'+Math.min(start+10,total)+' of '+fmt(total)+' · Select an ID for details':'No results. Try clearing the filters.'
 $('pages').textContent=total?'Page '+(page+1)+' of '+Math.ceil(total/10):''
 $('prev').disabled=!page;$('next').disabled=start+10>=total
 $('rows').innerHTML=total?'<table><thead><tr><th>Customer ID</th><th>Segment</th><th>CLTV</th><th>Tickets</th><th>Score</th><th>Priority</th><th>Feedback</th></tr></thead><tbody>'+filtered.slice(start,start+10).map((r,i)=>'<tr><td><button data-row="'+(start+i)+'">'+r.id+'</button></td><td>'+r.segmentName+'</td><td>'+amount(r.value)+'</td><td>'+r.x[4]+'</td><td>'+r.score.toFixed(4)+'</td><td><span class="pill '+(r.priority==='Higher'?'hot':'')+'">'+r.priority+'</span></td><td>'+r.tone+'</td></tr>').join('')+'</tbody></table>':''
}
function reset(){for(let k of ['segment','tone','priority','sort'])$(k).selectedIndex=0;$('query').value='';refresh()}
function replaceData(rows,label){all=rows;origin=label;$('notice').textContent='';$('profile').replaceChildren();reset()}
$('restore').onclick=()=>{generation++;$('receipt').replaceChildren();replaceData(parseCustomers(demoCSV),'Synthetic demo')}
$('import').onclick=()=>$('file').click()
// Compare validated values independently of CSV column order and row order.
function sameProfiles(before, after) {
 if (before.length !== after.length) return false
 const records = new Map(before.map(r => [r.id, r]))
 return after.every(r => {
  const prev = records.get(r.id)
  return prev && prev.feedback === r.feedback && prev.x.every((v,i) => v === r.x[i])
 })
}
function showImport(rows, filename) {
 const before = summary(all), after = summary(rows)
 const identical = sameProfiles(all, rows)
 const stamp = new Date().toLocaleString()
 replaceData(rows, 'Imported CSV')
 $('notice').className = identical ? 'same' : 'success'
 $('notice').textContent = identical
  ? 'Import successful. Identical profiles — the full dataset is unchanged. Try the 100-customer sample to see a difference.'
  : 'Import successful. Dashboard updated for ' + fmt(rows.length) + ' customers.'
 const receipt = $('receipt')
 const heading = document.createElement('strong')
 heading.textContent = filename + ' · ' + fmt(rows.length) + ' profiles · Imported ' + stamp + ' (local time)'
 const comparison = document.createElement('small')
 const change = (a,b) => fmt(a) + ' → ' + fmt(b)
 comparison.textContent = 'Previous → current dataset (all profiles)   ·   Customers ' + change(before.n,after.n)
  + '   ·   Higher priority ' + change(before.high,after.high)
  + '   ·   Negative feedback ' + change(before.tone[2],after.tone[2])
  + '   ·   Mean CLTV ' + change(Math.round(before.avg),Math.round(after.avg))
  + ' synthetic units. Filters cleared.'
 receipt.replaceChildren(heading,comparison)
}
$('file').onchange=async e=>{
 const file=e.target.files[0];if(!file)return
 const token=++generation;e.target.value=''
 try{
  if(!file.name.toLowerCase().endsWith('.csv')||file.size>5000000)throw Error('Choose a CSV up to 5 MB.')
  const data=await file.text()
  if(token!==generation)return
  showImport(parseCustomers(data),file.name)
 }catch(err){if(token!==generation)return;$('notice').className='error';$('notice').textContent='Import cancelled. '+err.message+' Previous results retained.'}
}
$('query').oninput=refresh;for(let k of ['segment','tone','priority','sort'])$(k).onchange=refresh
$('clear').onclick=reset
$('prev').onclick=()=>{page--;drawRows()};$('next').onclick=()=>{page++;drawRows()}
$('charts').onclick=e=>{const b=e.target.closest('button');if(!b)return;let f=$(b.dataset.pick);if(f.value===b.dataset.name)f.selectedIndex=0;else f.value=b.dataset.name;refresh()}
$('rows').onclick=e=>{
 const button=e.target.closest('button');if(!button)return
 const r=filtered[button.dataset.row]
 $('profile').innerHTML='<h2 style="overflow-wrap:anywhere">'+r.id+'</h2>'+pair(r.segmentName,r.priority+' priority')+pair('Estimated CLTV',amount(r.value))+pair('Review score',r.score.toFixed(4))+bar(r.score,true)+labels.map((t,i)=>pair(t,fmt(r.x[i]))).join('')+'<h3>'+r.tone+'</h3><p id="quote"></p><h3>Suggested follow-up</h3><p>'+r.action+'</p>'+note('Experimental score · Cutoff '+M.threshold.toFixed(4)+' · No automated outreach')
 $('quote').textContent=r.feedback||'No comment submitted.'
 $('detail').showModal()
}
$('close').onclick=()=>$('detail').close()
function saveCsv(data,name){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type:'text/csv;charset=utf-8'}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
function downloadSubset(size, negativeOnly, name) {
 const rows = parseCustomers(demoCSV).filter(r => !negativeOnly || r.tone === 'Negative').slice(0,size)
 saveCsv(Papa.unparse([fieldsCSV,...rows.map(r => [r.id,...r.x,r.feedback])]),name)
}
$('small').onclick = () => downloadSubset(100,false,'Sample-100.csv')
$('complaints').onclick = () => downloadSubset(25,true,'Negative-25.csv')
$('template').onclick=()=>saveCsv(demoCSV,'Sample-customers.csv')
$('csvout').onclick=()=>saveCsv(Papa.unparse([['customer_id',...keys,'segment','estimated_cltv','review_score','priority','sentiment','suggestion'],...filtered.map(r=>[r.id,...r.x,r.segmentName,r.value.toFixed(2),r.score.toFixed(4),r.priority,r.tone,r.action])],{escapeFormulae:true}),'Customer-review.csv')
$('summary').onclick=()=>{
 const d=new window.jspdf.jsPDF(),{n,seg,tone,high,avg,hist}=summary(filtered)
 d.setFillColor('#102947').rect(0,0,210,41,'F').setTextColor('#ffffff').setFontSize(12).text('COGNITIVE CUSTOMER INSIGHTS   /   '+origin.toUpperCase(),16,15).setFontSize(24).text('Portfolio review',16,31)
 let y=55
 function row(a,b=''){d.setFontSize(11).setTextColor('#173654').text(a,16,y).text(String(b),191,y,{align:'right'});y+=8}
 function title(a){y+=4;d.setTextColor('#08776c').setFontSize(14).text(a,16,y);y+=9}
 row('Selected profiles',fmt(n)+' of '+fmt(all.length));row('Higher review priority',fmt(high));row('Mean CLTV in synthetic units',amount(avg))
 title('Spending segments');segs.forEach((v,i)=>row(v,seg[i]))
 title('Feedback');tones.forEach((v,i)=>row(v,tone[i]))
 title('Estimated lifetime value');bins.forEach((v,i)=>row(v.replace('–','-'),hist[i]))
 title('Suggested review');row('Check negative comments for unresolved issues.',tone[2]);row('Check higher priority profiles manually.',high)
 d.setFontSize(10).text('Synthetic training data. Scores are experimental. Group totals reflect current filters.',16,280)
 d.save('Portfolio-review.pdf')
}
for(const id of ['single','portfolio'])$(id).onclick=()=>{let company=id==='portfolio';$('company').hidden=!company;$('individual').hidden=company;$(id).classList.add('chosen');$(company?'single':'portfolio').classList.remove('chosen')}
$('restore').click()
