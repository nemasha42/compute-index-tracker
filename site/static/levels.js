import {el,load,outsideCollection,timestamp,link,table,failure,day} from './common.js'
import {alignSeries,change30} from './align.js'
import {lineChart} from './chart.js'

async function levels() {
  const [{indices},{series},{files}] = await Promise.all(['indices','index_series','prices/index'].map(load))
  const main = document.querySelector('main')
  const points = i => series[i.id] ?? []
  const active = indices.filter(i=>i.collected).sort((a,b)=>points(b).length-points(a).length)
  const unit = i => i.unit.replaceAll('_',' ')
  function panel(title) {
    const controls = el('div')
    controls.className = 'controls'
    const graph = el('div')
    main.append(el('section',el('h2',title),controls,graph))
    return {controls,graph}
  }
  function select(panel,label,options) {
    const input = el('select')
    for (const name of options) input.add(new Option(name))
    panel.controls.append(el('label',label,input))
    return input
  }
  const rows = active.map(i=>{
    const v = i.latest
    const status = !v ? 'no data yet' :
      i.stale_since ? 'stale since '+timestamp(i.stale_since) :
      i.publisher_stale ? 'publisher has not updated since '+v.as_of : 'current'
    const change = v ? change30(points(i),v,i.max_age_days) : null
    const name = el('a',i.name)
    name.href = 'methodology.html#'+encodeURIComponent(i.id)
    return [name,i.gpu_family,v ? link(v.source_url,v.value_text+(v.provisional?' (provisional)':'')+
      (i.source_id==='spheron-sgpi'?' · '+(v.quality ?? 'quality unknown')+' · providers: '+(v.provider_count ?? 'unknown') : '')) : '—',v?.as_of ?? '—',
      change ? change.v+' (since '+change.since+')' : '—',status]
  })
  main.append(table(['Index','GPU','Latest','As of','30-day change','Status'],rows),outsideCollection(indices))
  const history = panel('Levels over time')
  const list = select(history,'Choose up to six indices',active.map(i=>i.name))
  list.multiple = true
  if (list.options.length) list.options[0].selected = true
  const range = select(history,'Range',['3 months','1 year','All'])
  function draw(graph,lines,label,days=Infinity) {
    const all = [...new Set(lines.flatMap(s=>s.points.map(p=>p.d)))].sort()
    const dates = all.filter(d=>Date.parse(all.at(-1))-Date.parse(d)<=days*day)
    const visible = lines.map(s=>({...s,points:s.points.filter(p=>p.d>=dates[0])}))
    lineChart(graph,{series:visible,yLabel:label,dates})
  }
  history.controls.onchange = () => {
    const chosen = [...list.selectedOptions].map(o=>active[o.index])
    if (chosen.length>6) {
      history.graph.textContent = 'Choose at most six indices.'
      return
    }
    draw(history.graph,chosen.map(i=>({name:i.name,points:points(i)})),
      [...new Set(chosen.map(unit))].join(' / '),[92,365,Infinity][range.selectedIndex])
  }
  history.controls.onchange()
  const spread = panel('Index spread')
  const usd = 'usd_per_gpu_hour'
  const ordered = [...active].sort((a,b)=>Number(b.unit===usd)-Number(a.unit===usd))
  const [first,second] = ['First','Subtract'].map(label=>select(spread,label,ordered.map(i=>i.name)))
  second.selectedIndex = Math.min(1,ordered.length-1)
  spread.controls.onchange = () => {
    const a = ordered[first.selectedIndex], b = ordered[second.selectedIndex]
    if (a && b && a.unit!==b.unit) {
      spread.graph.textContent = 'These indices have different units. Choose two USD per GPU-hour indices.'
      return
    }
    if (!a || !b || a.unit!==usd || b.unit!==usd) {
      spread.graph.textContent = 'Both indices must be quoted in USD per GPU-hour to calculate a spread.'
      return
    }
    const dates = [...new Set([...points(a),...points(b)].map(p=>p.d))].sort()
    const left = alignSeries(dates,points(a),a.max_age_days)
    const right = alignSeries(dates,points(b),b.max_age_days)
    const paired = dates.flatMap((d,i)=>left[i] && right[i] ? [{d,v:Number((left[i].v-right[i].v).toFixed(6))}] : [])
    draw(spread.graph,[{name:a.name+' − '+b.name,points:paired}],'USD per GPU-hour')
    if (a.gpu_family!==b.gpu_family || a.summary!==b.summary) spread.graph.prepend(el('p','GPU coverage may differ. '+a.summary+' / '+b.summary))
  }
  spread.controls.onchange()
  const compare = panel('Provider prices')
  const choices = ordered.filter(i=>i.unit===usd).sort((a,b)=>Number(files.some(f=>f.gpu===b.gpu_family))-Number(files.some(f=>f.gpu===a.gpu_family)))
  const pick = select(compare,'Index',choices.map(i=>i.name))
  const region = select(compare,'Region',[])
  const term = select(compare,'Term',[])
  let data
  function comparePrices() {
    const index = choices[pick.selectedIndex]
    const matches = p=>p.region===region.value && p.term===term.value
    const cell = data?.cells.find(c=>c.type==='any' && matches(c))
    const lines = cell ? [{name:index.name,points:points(index),width:3},
      {name:'Provider median',points:cell.points,width:5},
      ...data.providers.filter(matches).map(p=>({name:p.name,points:p.points,width:1}))] : []
    const runs = new Set(data?.run_dates)
    for (const line of lines.slice(1)) {
      const observed = new Set(line.points.map(p=>p.d))
      line.points = [...line.points,...[...runs].filter(d=>!observed.has(d)).map(d=>({d,v:null}))]
    }
    draw(compare.graph,lines,'USD per GPU-hour')
    if (cell) {
      const changes = cell.points.map(p=>[p.d,p.n,p.chg ?? '—'])
      const detail = el('details',el('summary','Provider counts and matched changes'),
        table(['Date','Providers','Matched change'],changes))
      compare.graph.append(detail)
    }
  }
  function terms() {
    term.replaceChildren(...[...new Set(data?.cells.filter(c=>c.region===region.value).map(c=>c.term))].sort().map(t=>new Option(t)))
    comparePrices()
  }
  async function update() {
    const i = choices[pick.selectedIndex]
    const file = files.find(f=>f.gpu===i?.gpu_family)
    const result = file ? await load('prices/'+encodeURIComponent(file.gpu)) : null
    if (i!==choices[pick.selectedIndex]) return
    data = result
    region.replaceChildren(...[...new Set(data?.cells.map(c=>c.region))].sort().map(r=>new Option(r)))
    terms()
  }
  pick.onchange = ()=>update().catch(failure)
  region.onchange = terms
  term.onchange = comparePrices
  await update()
}
levels().catch(failure)
