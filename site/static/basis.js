import {el,load,failure,table,timestamp,outsideCollection,day} from './common.js'
import {alignSeries,twiceWeeklyDates} from './align.js'
import {lineChart} from './chart.js'
import {parseOwnCosts,costFromCells,costFromLevels,pair,changes,monthlyPairs,monthlyChanges,statistics} from './basis-math.js'

const usd = 'usd_per_gpu_hour'
const periods = {half_week:104,week:52,month:12}
const labels = {half_week:'Twice weekly',week:'Weekly',month:'Monthly'}
const number = v=>Number(v.toFixed(6)).toString()
const percent = v=>Number((100*v).toFixed(2))+'%'
const byId = id=>document.getElementById(id)

export function publicFragment(source,legs,proxy,sampling) {
  const params = new URLSearchParams()
  if (source==='list') {
    params.set('source','list')
    for (const {gpu,type,region,term,share} of legs)
      params.append('line',[gpu,type,region,term,share].join(','))
  } else if (source==='proxy') {
    params.set('source','proxy')
    params.set('index',proxy)
  } else return ''
  params.set('sampling',sampling)
  return '#'+params.toString()
}

export function evaluate(input,index,mode) {
  const monthly = mode==='month' || input.monthly || input.frequency==='monthly' || index.frequency==='monthly'
  const sampling = monthly ? 'month' : index.frequency==='weekly' ? 'week' : 'half_week'
  const limit = sampling==='week' ? 10 : 5
  let cost = input.points
  // Observation date of each sampled cost, where it differs from the grid date.
  const observed = new Map()
  const resample = (from,to,age)=>{
    const dates = twiceWeeklyDates(from,to)
    const aligned = alignSeries(dates,cost,age)
    return dates.map((d,i)=>{
      if (aligned[i]) observed.set(d,aligned[i].asOf)
      return {d,v:aligned[i]?.v ?? null}
    })
  }
  // Own costs seen more than twice a week would otherwise be annualised as twice weekly.
  const dense = cost.some((p,i)=>i && Date.parse(p.d)-Date.parse(cost[i-1].d)<3*day)
  if (input.type==='own' && sampling==='half_week' && dense)
    cost = resample(cost[0].d,cost.at(-1).d,2)
  if (input.type==='proxy' && !monthly && cost.length && index.points.length) {
    const first = [cost[0].d,index.points[0].d].sort()[1]
    const last = [cost.at(-1).d,index.points.at(-1).d].sort()[0]
    cost = resample(first,last,input.max_age_days)
  }
  if (input.type!=='list') cost = costFromLevels(cost,limit)
  const pairs = monthly ? monthlyPairs(cost,index.points,{
    frequency:index.frequency,costFrequency:input.type==='list'?'daily':input.frequency
  }) : pair(cost,index.points,index.max_age_days)
  const deltas = monthly ? monthlyChanges(cost,index.points,{
    frequency:index.frequency,costType:input.type,costFrequency:input.frequency
  }) : changes(cost,pairs,sampling)
  const independent = input.type!=='proxy' || input.id!==index.id
  const usable = independent ? deltas.filter(delta=>[input,index].every(series=>{
    const monthlyKey = d=>monthly ? d.slice(0,7) : d
    const start = pairs.find(p=>monthlyKey(p.d)===delta.from)
    const end = pairs.find(p=>monthlyKey(p.d)===delta.to)
    if (!start || !end) return false
    const from = series===index ? start.asOf : observed.get(delta.from) ?? delta.from
    const to = series===index ? end.asOf : observed.get(delta.to) ?? delta.to
    const interval = series.points.filter(p=>monthlyKey(p.d)>=from && monthlyKey(p.d)<=to)
    return !interval.some(p=>p.quality==='indicative') &&
      new Set(interval.map(p=>p.basket)).size<=1
  })) : []
  const stats = statistics(pairs,usable,periods[sampling])
  const comparable = index.unit===usd && (input.unit ?? usd)===usd
  const mismatch = index.gpu_family && input.families.some(family=>
    family!==index.gpu_family && !family.startsWith(index.gpu_family+'-'))
  const note = index.gpu_family==='token' ? 'Not a GPU rental index: it tracks AI token prices.' :
    index.gpu_family && input.families.includes('token') ?
      'The series you are comparing is an AI token index, not a GPU rental price.' :
      mismatch ? 'Different GPU model: the basis includes the price difference between models.' : ''
  const dates = monthly && deltas.length ? deltas.map(p=>p.to) : pairs.map(p=>p.d)
  const start = monthly && deltas.length ? deltas[0].from : dates[0]
  const coverage = !start ? '—' : start===dates.at(-1) ? start : start+' to '+dates.at(-1)
  return {index,sampling,pairs,deltas:usable,stats,comparable,mismatch,note,coverage}
}

export function display(row,key,format=number) {
  const {value,status,have,need} = row.stats[key]
  if (status==='ok') return format(value)
  if (status==='too_few') {
    const count = Math.ceil((need-have)/(row.sampling==='half_week'?2:1))
    const unit = row.sampling==='month' ? 'month' : 'week'
    return 'Needs '+need+', have '+have+'; about '+count+' more '+unit+(count===1?'':'s')
  }
  if (status==='too_little_movement') return 'Prices moved too rarely to measure this.'
  if (row.stats.costVolatility.value===0 && ['he1','heStar','correlation','range'].includes(key))
    return row.deltas.some(p=>p.dC!==0)
      ? 'Cost changes were constant. Effectiveness is undefined because changes have zero variance.'
      : 'The measured cost changes were all zero. There was no price risk to hedge in them; a futures position would have added risk.'
  return 'Undefined'
}

function explain(row) {
  const {stats,coverage,comparable,note} = row
  let sentence
  if (!comparable) sentence = 'The units differ. Only the ratio and effectiveness in hindsight are comparable.'
  else if (stats.he1.status!=='ok') sentence = display(row,'he1')
  else {
    const v = stats.he1.value
    sentence = 'Over '+coverage+', buying one index unit per unit of cost would have '+
      (v<0 ? 'increased the variance of this cost by '+percent(-v)+'.' :
        'removed '+percent(v)+' of the variance of this cost ('+percent(1-Math.sqrt(1-v))+' of its standard deviation).')
  }
  byId('interpretation').textContent = sentence+(note ? ' '+note : '')
  const rows = [['Best hedge ratio in hindsight',display(row,'hStar')]]
  if (comparable) {
    rows.push(['Basis standard deviation',display(row,'spread')],['Minimum basis',display(row,'min')],
      ['Maximum basis',display(row,'max')],['Correlation of changes',display(row,'correlation')])
    for (const key of ['basis','cost','index'])
      rows.push([key+' volatility per period',display(row,key+'Volatility')],[key+' volatility per year',display(row,key+'Annual')])
  }
  byId('metrics').replaceChildren(table(['Measure',row.index.name],rows))
}

function render(rows,chosen) {
  const focus = byId('focus')
  const previous = focus.value
  focus.replaceChildren(...rows.map(r=>new Option(r.index.name,r.index.id)))
  focus.value = rows.find(r=>r.index.id===previous)?.index.id ?? rows[0]?.index.id ?? ''
  focus.onchange = ()=>{
    const row = rows.find(r=>r.index.id===focus.value)
    if (row?.index.points.length) explain(row)
    else {
      byId('interpretation').textContent = 'No data yet.'
      byId('metrics').replaceChildren()
    }
  }
  focus.onchange()
  function draw() {
    const series = rows.filter(r=>chosen.has(r.index.id) && r.comparable).map(r=>({
      name:r.index.name,points:r.pairs.map(p=>({d:p.d,v:Number((p.c-p.i).toFixed(6))}))
    }))
    const dates = [...new Set(series.flatMap(s=>s.points.map(p=>p.d)))].sort()
    lineChart(byId('graph'),{series,dates,yLabel:'Basis · USD per GPU-hour'})
  }
  const body = rows.map(row=>{
    const {index,pairs,deltas,sampling,comparable,coverage} = row
    const name = el('div',index.name,el('small',labels[sampling]))
    if (!index.points.length) return [name,'no data yet','—','—','—','—',0,0,'—']
    if (!pairs.length && !deltas.length) {
      name.append(el('small','Latest index date · '+index.points.at(-1).d))
      return [name,'No pairs yet','—','—','—','—',0,0,'—']
    }
    if (comparable) {
      const check = el('input')
      check.type = 'checkbox'
      check.checked = chosen.has(index.id)
      check.onchange = ()=>{
        if (check.checked) {
          chosen.add(index.id)
          focus.value = index.id
          focus.onchange()
        }
        else chosen.delete(index.id)
        draw()
      }
      name.prepend(el('label',check,'Plot'))
    }
    if (row.note) name.append(el('small',row.note))
    const level = key=>{
      if (!comparable) return 'Different units'
      const amount = display(row,key+'Basis')
      return row.stats[key+'Basis'].status==='ok' ? amount+' ('+display(row,key+'Percent',percent)+')' : amount
    }
    const best = display(row,'heStar',percent)
    const range = row.stats.range.value
    return [name,comparable ? el('strong',display(row,'he1',percent)) : 'Different units',
      level('current'),level('average'),comparable ? display(row,'basisAnnual') : '—',
      range ? best+' ('+range.map(percent).join(' to ')+')' : best,
      pairs.length,deltas.length,coverage]
  })
  byId('results').replaceChildren(table(['Index','One-for-one (HE1)','Current basis','Average basis',
    'Annual basis volatility','HE* in hindsight (90% range)','Pairs','Changes','Dates covered'],body))
  draw()
}

function select(label,items,value) {
  const field = el('select')
  field.replaceChildren(...items.map(([key,text])=>new Option(text,key)))
  if (items.some(([key])=>key===value)) field.value = value
  return el('label',label,field)
}

function basket(files,initial,update) {
  const legs = byId('legs')
  const add = byId('add')
  const fields = ['type','region','term']
  const lines = []
  function append(saved=[]) {
    const row = el('div')
    row.className = 'controls'
    const gpu = select('GPU model or family',files.map(f=>[f.gpu,f.name]),saved[0])
    const filters = fields.map((field,i)=>select(['Provider type','Region','Term'][i],[]))
    const share = el('input')
    share.type = 'number'
    share.step = 'any'
    share.min = '0'
    share.value = saved[4] ?? '1'
    const providers = el('output')
    const remove = el('button','Remove')
    const line = {row,share}
    lines.push(line)
    function refresh(start) {
      const file = files.find(f=>f.gpu===gpu.lastChild.value)
      let cells = file.cells
      for (const [i,label] of filters.entries()) {
        const field = label.lastChild
        const key = fields[i]
        if (i>=start) {
          const options = [...new Set(cells.map(c=>c[key]))].sort()
          field.replaceChildren(...options.map(v=>new Option(v.replaceAll('_',' '),v)))
          if (options.includes(saved[i+1])) field.value = saved[i+1]
        }
        cells = cells.filter(c=>c[key]===field.value)
      }
      const cell = cells[0]
      line.cell = {...cell,gpu:file.gpu}
      const n = cell.points.at(-1)?.n ?? cell.providers.length
      providers.textContent = n===1 ? 'one provider only' : n+' providers'
      saved = []
    }
    gpu.lastChild.onchange = ()=>refresh(0)
    filters.forEach((label,i)=>label.lastChild.onchange = ()=>refresh(i+1))
    remove.onclick = ()=>{
      lines.splice(lines.indexOf(line),1)
      row.remove()
      buttons()
      update()
    }
    row.append(gpu,...filters,el('label','Share',share),providers,remove)
    legs.append(row)
    refresh(0)
    buttons()
  }
  function buttons() {
    add.disabled = !files.length || lines.length>=8
    for (const line of lines) line.row.lastChild.disabled = lines.length===1
  }
  add.onclick = ()=>{
    append()
    update()
  }
  if (!files.length) legs.append('No data yet. Paste costs or choose another index.')
  else for (const saved of initial.length ? initial.slice(0,8) : [[]]) append(saved)
  buttons()
  return ()=>lines.map(line=>({...line.cell,share:line.share.valueAsNumber}))
}

function pasted(id) {
  const section = byId(id)
  const parsed = parseOwnCosts(section.querySelector('textarea').value)
  section.querySelector('[role=status]').textContent = parsed.errors.map(e=>'Line '+e.line+' · '+e.reason).join(' ')
  if (parsed.errors.length) parsed.points = []
  return parsed
}

async function calculator() {
  const [{indices},{series},{files},meta] = await Promise.all(['indices','index_series','prices/index','meta'].map(load))
  const prices = await Promise.all(files.map(async f=>({...f,...await load('prices/'+encodeURIComponent(f.gpu))})))
  const active = indices.filter(i=>i.collected).map(i=>({...i,points:series[i.id] ?? []}))
    .sort((a,b)=>b.points.length-a.points.length)
  const source = byId('source'), proxy = byId('proxy').querySelector('select')
  const sampling = byId('sampling'), custom = byId('custom')
  const params = new URLSearchParams(location.hash.slice(1))
  const proxies = active.filter(i=>i.points.length)
  proxy.replaceChildren(...proxies.map(i=>new Option(i.name,i.id)))
  if (proxies.some(i=>i.id===params.get('index'))) proxy.value = params.get('index')
  source.value = params.get('source')==='proxy' || !prices.length ? 'proxy' : 'list'
  if (!prices.length) source.querySelector('[value=list]').disabled = true
  if (!proxies.length) source.querySelector('[value=proxy]').disabled = true
  if (!prices.length && !proxies.length) source.value = 'own'
  if (params.get('sampling')==='month') sampling.value = 'month'
  byId('outside').append(outsideCollection(indices))
  byId('start').textContent = meta.first_run_at ? 'List-price history begins on '+timestamp(meta.first_run_at)+'.' : 'List-price collection has no runs yet.'
  const readLegs = basket(prices,params.getAll('line').map(s=>s.split(',')),update)
  const chosen = new Set()
  let previousSource
  function update() {
    const type = source.value
    for (const id of ['own','list','proxy']) byId(id).hidden = id!==type
    const legs = readLegs()
    // Only public controls can contribute to a shared link.
    const hash = publicFragment(type,legs,proxy.value,sampling.value)
    if (hash!==location.hash) history.replaceState(null,'',location.pathname+location.search+hash)
    const input = {type,families:[],points:[]}
    if (type==='list') {
      input.points = costFromCells(legs)
      input.families = legs.map(l=>l.gpu)
    } else if (type==='own') Object.assign(input,pasted('own'))
    else {
      const index = proxies.find(i=>i.id===proxy.value)
      if (index) Object.assign(input,index,{families:index.gpu_family ? [index.gpu_family] : []})
    }
    const forced = input.monthly || input.frequency==='monthly'
    sampling.disabled = Boolean(forced)
    sampling.options[0].textContent = forced ? 'Monthly averages required' : 'By index frequency'
    byId('cadence').textContent = forced || sampling.value==='month'
      ? 'Only adjacent completed months count. Daily indices and list prices need six observations per month, weekly indices three and monthly indices or your costs one. A missing matched change breaks the list-price chain.'
      : 'Indicative fixings are excluded from risk changes. Unknown quality is included. Your costs observed more often than twice a week are sampled on Monday and Thursday, using the latest cost at most two days old. Daily indices use consecutive pairs up to five days apart. Weekly indices use the last pair each week, up to ten days apart. Monthly indices use monthly means. Repeated index dates are excluded from short-term changes.'
    const comparisons = active.filter(i=>i.id!==input.id)
    const supplied = pasted('custom')
    if (supplied.points.length) {
      const frequency = supplied.monthly ? 'monthly' : custom.querySelector('select').value
      comparisons.unshift({id:'custom',name:(custom.querySelector('input').value.trim() || 'Index')+' · supplied by you, not checked',
        frequency,max_age_days:{daily:3,weekly:10,monthly:35}[frequency],unit:usd,points:supplied.points})
    }
    const rows = comparisons.map(i=>evaluate(input,i,sampling.value))
    const preferred = rows.find(r=>r.comparable && r.pairs.length && r.index.id!==input.id && !r.mismatch) ??
      rows.find(r=>r.comparable && r.pairs.length && r.index.id!==input.id) ??
      rows.find(r=>r.comparable && r.pairs.length) ?? rows.find(r=>r.pairs.length) ?? rows[0]
    const changed = previousSource!==(input.id ?? type)
    previousSource = input.id ?? type
    if (changed || !rows.some(r=>chosen.has(r.index.id) && r.comparable && r.pairs.length)) {
      chosen.clear()
      if (preferred?.comparable) chosen.add(preferred.index.id)
    }
    if (preferred && (changed || !rows.some(r=>r.index.id===byId('focus').value && r.pairs.length)))
      byId('focus').replaceChildren(new Option(preferred.index.name,preferred.index.id))
    const bestPairCount = Math.max(0,...rows.filter(r=>r.comparable).map(r=>r.pairs.length))
    byId('message').textContent = !input.points.length ?
      (type==='own' ? 'Enter valid costs to compare.' : type==='list' && legs.length ? 'Check positive shares and overlapping run dates.' : 'No data yet.') :
      !rows.some(r=>r.pairs.length) ? 'No overlapping dates within the allowed index ages.' :
      !bestPairCount ? 'No overlapping USD per GPU-hour values yet.' :
      bestPairCount===1 ? 'One matching date so far. You can read the current basis. Measuring risk requires changes over time.' : ''
    render(rows,chosen)
  }
  document.querySelector('main').onchange = event=>{
    if (event.target.closest('section')?.contains(source) || event.target===sampling) update()
  }
  byId('own').querySelector('textarea').oninput = update
  custom.oninput = update
  update()
}
if (typeof document!=='undefined') calculator().catch(failure)
