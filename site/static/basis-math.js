import {alignSeries} from './align.js'
import {day} from './common.js'

const elapsed = (a,b) => (Date.parse(b)-Date.parse(a))/day
const mean = values => values.reduce((sum,v)=>sum+v,0)/values.length

export function parseOwnCosts(text) {
  const points = [], errors = []
  const seen = new Set()
  let monthly
  text.split(/\r?\n/).forEach((raw,i)=>{
    const row = raw.trim()
    if (!row || (!points.length && /^date,\s*(cost|value)$/i.test(row))) return
    const error = reason => errors.push({line:i+1,reason})
    const [date,value,...extra] = row.split(',').map(s=>s.trim())
    const short = date.length===7
    const d = short ? date+'-01' : date
    if (!/^\d{4}-\d\d-\d\d$/.test(d) || !Number.isFinite(Date.parse(d)) ||
        new Date(d).toISOString().slice(0,10)!==d) return error('Use a valid YYYY-MM-DD or YYYY-MM date.')
    if (extra.length || !/^(?:\d+\.?\d*|\.\d+)$/.test(value ?? '') || !Number.isFinite(Number(value)))
      return error('Enter a date and a non-negative number separated by one comma.')
    if (monthly != null && monthly!==short) return error('Use the same date precision throughout.')
    if (seen.has(d)) return error('Duplicate date.')
    monthly = short
    seen.add(d)
    points.push({d,v:Number(value)})
  })
  points.sort((a,b)=>a.d.localeCompare(b.d))
  return {points,monthly:monthly ?? false,errors}
}

export function costFromCells(legs) {
  if (!legs.length || legs.some(l=>!Number.isFinite(l.share) || l.share<=0)) return []
  const largest = Math.max(...legs.map(l=>l.share))
  const total = legs.reduce((sum,l)=>sum+l.share/largest,0)
  const maps = legs.map(l=>new Map(l.points.map(p=>[p.d,p])))
  let previous
  return legs[0].points.flatMap(({d})=>{
    const row = maps.map(map=>map.get(d))
    if (row.some(p=>p?.v==null)) return []
    const weighted = key => row.reduce((sum,p,i)=>sum+legs[i].share/largest/total*p[key],0)
    let chg = 0
    for (const [i,leg] of legs.entries()) {
      const end = leg.points.indexOf(row[i])
      const start = previous ? leg.points.indexOf(previous[i])+1 : end
      for (let j=start;j<=end;j++)
        chg += leg.share/largest/total*(leg.points[j].chg ?? NaN)
    }
    previous = row
    return [{d,v:weighted('v'),chg:Number.isFinite(chg) ? chg : null}]
  })
}

export function costFromLevels(points,gapLimitDays) {
  return points.map(({d,v},i)=>{
    const prev = points[i-1]
    const valid = prev?.v!=null && v!=null && elapsed(prev.d,d)<=gapLimitDays
    return {d,v,chg:valid ? v-prev.v : null}
  })
}

export function pair(cost,indexPoints,maxAgeDays) {
  const aligned = alignSeries(cost.map(p=>p.d),indexPoints,maxAgeDays)
  return cost.flatMap(({d,v},k)=>{
    const p = aligned[k]
    return v==null || p?.v==null ? [] : [{d,c:v,i:p.v,asOf:p.asOf}]
  })
}

export function changes(cost,pairs,sampling) {
  const weekly = sampling==='week'
  // Monday starts a new ISO week, including at the year boundary.
  const kept = weekly ? [...new Map(pairs.map(p=>[Math.floor((Date.parse(p.d)/day+3)/7),p])).values()] : pairs
  const result = []
  let cursor = 0
  for (let j=1;j<kept.length;j++) {
    const a = kept[j-1], b = kept[j]
    while (cursor<cost.length && cost[cursor].d<=a.d) cursor++
    let dC = 0
    while (cursor<cost.length && cost[cursor].d<=b.d) {
      const delta = cost[cursor++].chg
      dC += delta ?? NaN
    }
    if (Number.isFinite(dC) && elapsed(a.d,b.d)<=(weekly ? 10 : 5) && a.asOf!==b.asOf)
      result.push({from:a.d,to:b.d,dC,dI:b.i-a.i})
  }
  return result
}

const required = {daily:6,weekly:3,monthly:1}

function months(points,frequency,chain,until) {
  const groups = new Map()
  let level, segment = 0
  for (const {d,v,chg} of points) {
    const key = d.slice(0,7)
    if (key>=until || v==null) continue
    if (!chain || chg==null || level==null) {
      level = v
      segment++
    } else level += chg
    if (!groups.has(key)) groups.set(key,{values:[],start:segment})
    const group = groups.get(key)
    group.end = segment
    group.values.push(level)
  }
  const means = new Map()
  for (const [key,group] of groups) {
    if (group.values.length>=required[frequency] && (!chain || group.start===group.end))
      means.set(key,{v:mean(group.values),segment:group.start})
  }
  return means
}

export function monthlyPairs(cost,indexPoints,options) {
  const until = options.currentMonth ?? new Date().toISOString().slice(0,7)
  const costs = months(cost,options.costFrequency ?? 'monthly',false,until)
  const index = months(indexPoints,options.frequency,false,until)
  return [...costs].flatMap(([d,c])=>index.has(d) ? [{d:d+'-01',c:c.v,i:index.get(d).v,asOf:d}] : [])
}

export function monthlyChanges(cost,indexPoints,{
  frequency='daily', costType='own', costFrequency='monthly',
  currentMonth=new Date().toISOString().slice(0,7)
}={}) {
  const list = costType==='list'
  const costs = months(cost,list?'daily':costFrequency,list,currentMonth)
  const index = months(indexPoints,frequency,false,currentMonth)
  const result = []
  for (const [to,b] of costs) {
    const date = new Date(to+'-01')
    date.setUTCMonth(date.getUTCMonth()-1)
    const from = date.toISOString().slice(0,7)
    const a = costs.get(from)
    if (a && (!list || a.segment===b.segment) && index.has(from) && index.has(to))
      result.push({from,to,dC:b.v-a.v,dI:index.get(to).v-index.get(from).v})
  }
  return result
}

export const DEFAULT_MINIMUMS = {
  current:1, average:8, volatility:20, hedge:30, movement:5,
  month:{volatility:12,hedge:12,movement:3}
}

function covariance(x,y) {
  const a = mean(x), b = mean(y)
  return x.reduce((sum,v,i)=>sum+(v-a)*(y[i]-b),0)/(x.length-1)
}

function variance(values) {
  const v = covariance(values,values)
  return v<1e-12 ? 0 : v
}

export function hedgeRange(r,m) {
  if (m<=3 || r==null) return null
  if (Math.abs(r)>1-1e-12) return [1,1]
  const z = Math.atanh(r), margin = 1.645/Math.sqrt(m-3)
  const lo = Math.tanh(z-margin), hi = Math.tanh(z+margin)
  return [lo*hi<=0 ? 0 : Math.min(lo*lo,hi*hi),Math.max(lo*lo,hi*hi)]
}

export function statistics(pairs,deltas,periodsPerYear,minimums=DEFAULT_MINIMUMS) {
  const limits = minimums===0 ? {current:0,average:0,volatility:0,hedge:0,movement:0}
    : {...minimums,...(periodsPerYear===12 ? minimums.month : {})}
  const n = pairs.length, m = deltas.length
  function metric(value,have,need,reason='ok') {
    const status = have<need ? 'too_few' : reason!=='ok' ? reason :
      (Array.isArray(value) || Number.isFinite(value)) ? 'ok' : 'undefined'
    return {value:status==='ok' ? value : null,status,have,need}
  }
  const basis = pairs.map(p=>p.c-p.i)
  const relative = basis.map((b,k)=>b/pairs[k].i)
  const average = value=>metric(value,n,limits.average)
  const result = {
    currentBasis:metric(basis.at(-1),n,limits.current),
    currentPercent:metric(relative.at(-1),n,limits.current),
    averageBasis:average(mean(basis)),averagePercent:average(mean(relative)),
    spread:average(Math.sqrt(variance(basis))),
    min:average(basis.reduce((a,b)=>Math.min(a,b),Infinity)),
    max:average(basis.reduce((a,b)=>Math.max(a,b),-Infinity))
  }
  const cost = deltas.map(p=>p.dC), index = deltas.map(p=>p.dI)
  const vc = variance(cost), vi = variance(index), vb = variance(deltas.map(p=>p.dC-p.dI))
  for (const [key,v] of Object.entries({basis:vb,cost:vc,index:vi})) {
    result[key+'Volatility'] = metric(Math.sqrt(v),m,limits.volatility)
    result[key+'Annual'] = metric(Math.sqrt(v*periodsPerYear),m,limits.volatility)
  }
  const cov = covariance(cost,index)
  const moves = values=>values.filter(v=>Math.abs(v)>1e-9).length
  const rare = Math.min(moves(cost),moves(index))<limits.movement
  const hedge = (value,invalid)=>metric(value,m,limits.hedge,
    invalid ? 'undefined' : rare ? 'too_little_movement' : 'ok')
  const r = Math.max(-1,Math.min(1,cov/Math.sqrt(vc*vi)))
  result.correlation = hedge(r,!vc || !vi)
  result.he1 = hedge(1-vb/vc,!vc)
  result.hStar = hedge(cov/vi,!vi)
  result.heStar = hedge(r*r,!vc || !vi)
  result.range = hedge(hedgeRange(r,m),!vc || !vi)
  return result
}
