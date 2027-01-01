const main = document.querySelector('main')
const pages = ['Overview','Sales','Customers','Delivery','Sellers','Insights']
const titles = ['Marketplace overview','Sales analytics','Customer insights','Delivery analytics','Seller performance','Business insights']
const colors = ['#315ff4','#14b79b','#9764ed','#ffa43e']
const paths = [
 'M3 6h18v12H3z M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0',
 'M4 7h16l1 14H3z M9 10V6a3 3 0 0 1 6 0v4',
 'M5 21V3l3 2 4-2 4 2 3-2v18l-3-2-4 2-4-2z M9 10h6m-6 4h4',
 'M3 21v-2a6 5 0 0 1 12 0v2 M5 7a4 4 0 1 0 8 0a4 4 0 1 0-8 0 M16 4q6 3 0 7m1 3q5 1 4 7',
 'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
 'M3 5h18v16H3zM7 3v4m10-4v4M3 10h18'
]
const icon = i => `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${paths[i]}"/></svg>`
const num = n => Number(n).toLocaleString('en-US',{maximumFractionDigits:2})
const money = n => 'R$ '+num(n)
const month = s => new Date(s+'T00:00:00').toLocaleDateString('en-US',{month:'short',year:'numeric'})
const label = s => s.replaceAll('_',' ').replace(/^./,c=>c.toUpperCase())
const panel = (title,body,extra='') => `<section><div class="row"><h2>${title}</h2>${extra}</div>${body}</section>`
let data, months, page, orders=false, first=0, last, rows, selected=new Set()

function spark(values){
 const min=Math.min(...values), range=Math.max(...values)-min || 1
 const points=values.map((v,i)=>[i*98/(values.length-1),33-30*(v-min)/range]).join(' ')
 return `<svg class="spark" viewBox="-2 0 102 40" aria-hidden="true"><polygon points="0,40 ${points} 98,40" fill="currentColor" opacity=".09"/><polyline points="${points}" stroke="currentColor" stroke-width="2" fill="none" stroke-linejoin="round"/></svg>`
}
function cards(items){
 return '<div class="cards">'+items.map(([name,value,series],i)=>`
 <section style="--color:${colors[i]}"><div class="metric"><b>${icon(i)}</b>${name}</div>
 <div class="row"><strong>${value}</strong>${series?spark(series):''}</div></section>`).join('')+'</div>'
}
function table(list,heads){
 return '<div class="scroll"><table><thead><tr>'+heads.map(h=>'<th>'+h+'</th>').join('')+
 '</tr></thead><tbody>'+list.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
}
function trend(){
 const series=months.slice(first,last+1)
 const values=series.map(m=>Number(orders?m.orders:m.revenue_brl))
 const max=Math.max(...values), peak=values.indexOf(max)
 const fmt=orders?num:money
 const step=Math.ceil(max/4/(orders?100:50000))*(orders?100:50000)
 const x=i=>values.length===1?50:i*100/(values.length-1)
 const y=v=>100-25*v/step
 const points=values.map((v,i)=>[x(i),y(v)]).join(' ')
 const ticks=[0,1,2,3,4].map(i=>`<div class="grid" style="bottom:${25*i}%"><span>${orders?num(step*i):'R$ '+Intl.NumberFormat('en',{notation:'compact',maximumFractionDigits:2}).format(step*i)}</span></div>`).join('')
 const options=months.map((m,i)=>`<option value="${i}">${month(m.purchase_month)}</option>`).join('')
 return panel('Monthly performance',`
 <p>Peak · ${month(series[peak].purchase_month)} &nbsp; <b>${fmt(max)}</b></p>
 ${page===1?`<p>Trend from <select id="start" aria-label="Start month">${options}</select> to <select id="end" aria-label="End month">${options}</select></p>`:''}
 <div class="plot">${ticks}
 <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
 <defs><linearGradient id="fade" x2="0" y2="1"><stop stop-color="#366aff" stop-opacity=".28"/><stop offset="1" stop-color="#366aff" stop-opacity=".01"/></linearGradient></defs>
 <polygon points="0,100 ${points} 100,100" fill="url(#fade)"/>
 <polyline points="${points}" stroke="#315ff4" stroke-width="3" vector-effect="non-scaling-stroke" stroke-linejoin="round" fill="none"/></svg>
 ${values.map((v,i)=>{
 const date=month(series[i].purchase_month)
 const show=i===values.length-1 || (i%Math.ceil(values.length/5)===0 && x(i)<85)
 return `<button class="dot" style="left:${x(i)}%;top:${y(v)}%" aria-label="${date} ${fmt(v)}"><span style="left:${x(i)>75?'-85px':'-32px'}">${date}<br>${fmt(v)}</span></button>${show?`<small style="left:${x(i)}%">${date.replace(' 20'," ’")}</small>`:''}`
 }).join('')}</div>`,`<div class="switch">${['Revenue','Orders'].map((s,i)=>`<button data-series="${i}" aria-pressed="${+orders===i}">${s}</button>`).join('')}</div>`)
}
function payments(){
 let total=0
 const stops=data.payments.map((p,i)=>colors[i]+' '+total+'% '+(total+=+p.value_share_pct)+'%')
 return panel('Payment methods',`<p>Share of payment value</p>
 <div class="ring" style="background:conic-gradient(${stops})"><div><strong>${data.payments[0].value_share_pct}%</strong>Credit card</div></div>
 ${data.payments.map((p,i)=>`<div class="legend"><i style="background:${colors[i]}"></i>${label(p.payment_type)}<b>${p.value_share_pct}%</b></div>`).join('')}`)
}
function sales(){
 const k=data.kpis[0]
 const metrics=cards([
 ['Total revenue','R$ '+(k.revenue_brl/1e6).toFixed(2)+'M',months.map(m=>+m.revenue_brl)],
 ['Delivered orders',num(k.orders),months.map(m=>+m.orders)],
 ['Average order value',money(k.avg_order_value_brl),months.map(m=>m.revenue_brl/m.orders)],
 ['Customers',num(k.customers),months.map(m=>+m.customers)]])
 const categories=panel('Top categories',table(data.categories.slice(0,page?15:5).map(c=>[
 label(c.category),num(c.orders),money(c.revenue_brl),money(c.avg_item_price_brl),
 `<meter min="0" max="10" value="${c.revenue_share_pct}"></meter> ${c.revenue_share_pct}%`
 ]),['Category','Orders','Item revenue','Avg. item price','Revenue share']),page?'':'<a href="#sales">View all →</a>')
 return (page?'':metrics)+'<div class="split">'+trend()+payments()+'</div>'+categories+
 (page?panel('Payment details',table(data.payments.map(p=>[label(p.payment_type),num(p.orders),p.value_share_pct+'%',money(p.avg_payment_brl),p.avg_installments]),['Method','Orders','Value share','Avg. payment','Avg. installments']))+
 panel('Credit card installments',table(data.installments.map(p=>[p.installments,num(p.orders),p.share_pct+'%',money(p.median_order_value_brl)]),['Installments','Orders','Order share','Median order'])):'')
}

function customers(){
 const r=data.repeat_customers[0]
 const offsets=[...new Set(rows.map(r=>+r.months_later))].sort((a,b)=>a-b)
 return cards([['Customers',num(r.customers)],['Repeat buyers',num(r.repeat_customers)],['Repeat rate',r.repeat_pct+'%'],['Repeat revenue share',r.repeat_revenue_pct+'%']])+
 panel('Return rate by first purchase month','<p>Percentage of new buyers who returned in each later month. Blank cells fall outside the study period.</p>'+
 table(months.slice(0,-1).map((m,i)=>[month(m.purchase_month),...offsets.map(n=>{
 if(i+n>=months.length)return ''
 const v=rows.find(r=>r.cohort===m.purchase_month && +r.months_later===n)?.retention_pct || 0
 return `<span class="heat" style="background:rgba(49,95,244,${Math.min(.45,v*.45)})">${v}%</span>`
 })]),['Cohort',...offsets.map(n=>'Month '+n)]))
}
function regional(){
 const seller=page===4, k=data.kpis[0], s=data.seller_spread[0]
 const key=seller?'seller_state':'customer_state'
 const states=[...new Set(rows.map(r=>r[key]))].sort()
 rows=rows.filter(r=>!selected.size||selected.has(r[key]))
 const filter='<div class="states">State '+states.map(v=>`<button data-state="${v}" aria-pressed="${selected.has(v)}">${v}</button>`).join('')+'<button data-state="">Clear</button></div>'
 if(!seller)return cards([['Late orders',k.late_pct+'%'],['Average review',k.avg_review+' / 5'],['On time',(100-k.late_pct).toFixed(1)+'%']])+
 panel('One- and two-star reviews by delivery timing',table(data.late_vs_reviews.map(r=>[label(r.delivery.slice(3)),num(r.orders),r.avg_review,`<meter max="100" value="${r.bad_review_pct}"></meter> ${r.bad_review_pct}%`]),['Delivery','Orders','Avg. stars','Low ratings']))+
 panel('Delivery by customer state',filter+table(rows.map(r=>[r.customer_state,num(r.orders),r.median_delivery_days,r.late_pct+'%',r.freight_pct_of_price+'%']),['State','Orders','Median days','Late share','Freight / price']))
 return cards([['Sellers',num(s.sellers)],['Late orders from top 5% by late count',s.top5pct_sellers_share_of_late_orders+'%']])+
 panel('20 lowest-rated sellers','<p>At least 50 delivered orders per seller. Larger circles indicate more orders.</p>'+filter+
 '<div class="plot scatter">'+[0,1,2,3,4,5].map(n=>`<div class="axis"><span style="bottom:${20*n}%">${n} ★</span><small style="left:${20*n}%">${20*n}%</small></div>`).join('')+
 rows.map(r=>`<button class="dot" style="left:${r.late_pct}%;top:${100-r.avg_review*20}%;width:${10+Math.sqrt(r.orders)}px" aria-label="${r.seller_id}"><span>${r.seller_state} · ${r.orders} orders<br>${r.late_pct}% late · ${r.avg_review} ★</span></button>`).join('')+
 '</div><p>Late delivery rate (%)</p>'+table(rows.map(r=>[r.seller_id,r.seller_state,num(r.orders),r.late_pct+'%',r.avg_review,r.review_decile]),['Seller','State','Orders','Late share','Avg. stars','Review decile']))
}
function insights(){
 const r=data.repeat_customers[0], reviews=data.late_vs_reviews
 return [
 ['Delivery reliability',`Low ratings rise from ${reviews[0].bad_review_pct}% for on-time orders to ${reviews.at(-1).bad_review_pct}% for orders over a week late.`,'Test earlier delivery warnings and track low ratings for delayed orders.','delivery'],
 ['Seller support',`The 5% of sellers with the most late deliveries account for ${data.seller_spread[0].top5pct_sellers_share_of_late_orders}% of late orders.`,'Compare dispatch times at similar order volumes.','sellers'],
 ['Repeat purchases',`Repeat buyers represent ${r.repeat_pct}% of customers and generate ${r.repeat_revenue_pct}% of revenue.`,'Test a follow-up offer and compare second purchases within 60 days against a control group.','customers']
 ].map(([title,text,action,id])=>panel(title,`<p>${text}</p>${action}`,`<a href="#${id}">Explore →</a>`)).join('')
}
function render(){
 const key=['monthly_trend','monthly_trend','cohort_retention','delivery_by_state','sellers'][page]
 rows=data[key]
 if(page===2)rows=rows.filter(r=>months.findIndex(m=>m.purchase_month===r.cohort)+Number(r.months_later)<months.length)
 if(page<2)rows=months.slice(first,last+1)
 const report=['monthly','monthly','cohort','state','seller'][page]
 main.innerHTML=`<div class="heading row"><h1>${titles[page]}</h1><div class="tools"><span>${icon(5)} Jan 2017 – Aug 2018</span>
 ${key?`<button id="export">${icon(4)} Export ${report} CSV</button>`:''}</div></div>`+
 [sales,sales,customers,regional,regional,insights][page]()
 if(page===1){
 for(const id of ['start','end']){
 const el=document.getElementById(id)
 el.value=id==='start'?first:last
 el.onchange=()=>{
 if(id==='start'){first=+el.value;last=Math.max(first,last)}
 else{last=+el.value;first=Math.min(first,last)}
 render()
 }
 }
 }
}
function navigate(){
 page=Math.max(0,pages.findIndex(p=>p.toLowerCase()===location.hash.slice(1)))
 document.title=titles[page]+' | Olist'
 selected.clear()
 first=0
 last=months.length-1
 document.querySelector('nav').innerHTML=pages.map((p,i)=>`<a href="#${p.toLowerCase()}" ${page===i?'aria-current="page"':''}>${p}</a>`).join('')
 render()
 window.scrollTo(0,0)
}
main.onclick=e=>{
 const button=e.target.closest('button')
 if(!button)return
 const {series,state}=button.dataset
 if(series!==undefined){orders=Boolean(+series);render()}
 if(state!==undefined){
 if(!state)selected.clear()
 else if(selected.has(state))selected.delete(state)
 else selected.add(state)
 render()
 }
 if(button.id==='export'){
 const csv=[Object.keys(rows[0]),...rows.map(Object.values)].map(row=>row.map(v=>'"'+v.replaceAll('"','""')+'"').join(',')).join('\r\n')
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}))
 a.download='olist-'+pages[page]+'.csv'
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),1000)
 }
}
fetch('/data.json').then(r=>r.json()).then(result=>{
 data=result
 months=data.monthly_trend
 window.onhashchange=navigate
 navigate()
}).catch(error=>{
 console.error(error)
 main.textContent='Unable to load the dashboard. Check the results folder and restart python app.py.'
})


