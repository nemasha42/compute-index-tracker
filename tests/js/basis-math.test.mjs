import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {costFromCells,costFromLevels,parseOwnCosts,pair,changes,monthlyChanges,statistics,hedgeRange} from '../../site/static/basis-math.js'
import {evaluate,publicFragment} from '../../site/static/basis.js'

const vectors = JSON.parse(readFileSync(new URL('../vectors/basis.json',import.meta.url)))
const {A,F,G,H,I,J,K} = vectors
const points = (values,dates=A.dates)=>values.map((v,i)=>({d:dates[i],v}))
const close = (actual,expected)=>assert.ok(Number.isFinite(actual) && Math.abs(actual-expected)<=1e-6,actual+' vs '+expected)

function run({cost,index=A.index,dates=A.dates},defaults=false) {
  const levels = costFromLevels(points(cost,dates).filter(p=>p.v!=null),5)
  const prices = points(index,dates)
  const pairs = pair(levels,prices,3)
  const month = dates===J.dates
  const deltas = month ? monthlyChanges(levels,prices,{frequency:'monthly',currentMonth:'2025-04'}) :
    changes(levels,pairs,'half_week')
  return statistics(pairs,deltas,month?12:104,defaults?undefined:0)
}

for (const key of ['A','B','C','D','E','J']) test('Worked case '+key,()=>{
  const results = run(vectors[key])
  for (const [name,value] of Object.entries(vectors[key].expected)) {
    if (value===null) assert.equal(results[name].status,'undefined')
    else close(results[name].value,value)
  }
  if (key==='E') assert.equal(results.he1.have,2)
  if (key==='B') assert.deepEqual(results.range.value,[1,1])
  if (key==='C') assert.equal(results.range.value,null)
})

test('F · fixed shares and missing prices',()=>{
  const legs = F.map(({share,v,chg})=>({share,points:[{d:A.dates[0],v,chg}]}))
  const [p] = costFromCells(legs)
  close(p.v,2.8)
  close(p.chg,.025)
  legs[1].points[0].chg = null
  assert.equal(costFromCells(legs)[0].chg,null)
  legs[1].points = []
  assert.deepEqual(costFromCells(legs),[])
})

test('G and H · matched move and repeated date',()=>{
  const levels = costFromCells([{share:1,points:G}])
  assert.equal(changes(levels,pair(levels,points(A.index),3),'half_week')[0].dC,.05)
  const pairs = pair(levels,H,3)
  assert.equal(pairs.length,2)
  assert.deepEqual(changes(levels,pairs,'half_week'),[])
})

test('I · Fisher range includes zero when signs differ',()=>{
  for (const [r,m,lo,hi] of I) {
    const result = hedgeRange(r,m)
    close(result[0],lo)
    close(result[1],hi)
    assert.deepEqual(hedgeRange(-r,m),result)
  }
})

test('K · default thresholds',()=>{
  const stats = run(A,true)
  assert.equal(stats.currentBasis.value,.5)
  for (const [key,[have,need]] of Object.entries(K))
    assert.deepEqual(stats[key],{status:'too_few',value:null,have,need})
})

test('strict dates, duplicate rows, negative numbers and mixed precision',()=>{
  for (const field of ['cost','value']) {
    const parsed = parseOwnCosts('date,'+field+'\n2024-02-29,0\n2025-02-29,2\n2024-02-29,3\n2024-04-01,-1\n2024-05,2\n01/02/2024,3')
    assert.deepEqual(parsed.errors.map(e=>e.line),[3,4,5,6,7])
    assert.deepEqual(parsed.points,[{d:'2024-02-29',v:0}])
  }
  assert.deepEqual(parseOwnCosts('2024-04,1').points,[{d:'2024-04-01',v:1}])
})

test('monthly matched chain, breaks and unfinished month',()=>{
  const costs = ['01','02','03'].flatMap(month=>Array.from({length:6},(_,i)=>({
    d:'2025-'+month+'-0'+(i+1),v:4,chg:.25
  })))
  const monthly = currentMonth=>monthlyChanges(costs,costs,{currentMonth,costType:'list'})
  assert.deepEqual(monthly('2025-03'),[{from:'2025-01',to:'2025-02',dC:1.5,dI:0}])
  costs[9].chg = null
  assert.deepEqual(monthly('2025-04'),[])
  costs[9].chg = .25
  costs[6].chg = null
  assert.equal(monthly('2025-04').length,1)
})

test('last ISO week pair and intervening changes',()=>{
  const levels = costFromLevels(points([1,2,4,8],['2020-12-31','2021-01-03','2021-01-04','2021-01-07']),5)
  const pairs = pair(levels,levels,0)
  assert.deepEqual(changes(levels,pairs,'week'),[{from:'2021-01-03',to:'2021-01-07',dC:6,dI:6}])
  levels[2].chg = null
  assert.deepEqual(changes(levels,pairs,'week'),[])
})

test('flat cost takes priority over movement, sparse moves and monthly thresholds',()=>{
  const deltas = Array.from({length:30},(_,i)=>({dC:0,dI:i%2}))
  assert.equal(statistics([],deltas,104).he1.status,'undefined')
  deltas[0].dC = 1
  assert.equal(statistics([],deltas,104).he1.status,'too_little_movement')
  deltas[2].dC = deltas[4].dC = 1
  assert.equal(statistics([],deltas.slice(0,12),12).he1.status,'ok')
})

test('same parsing and evaluation for supplied and published histories',()=>{
  const raw = Array.from({length:50},(_,i)=>new Date(Date.UTC(2025,0,i+1)).toISOString().slice(0,10))
  const index = {unit:'usd_per_gpu_hour',frequency:'daily',max_age_days:3,points:points(raw.map((_,i)=>2+i%7),raw)}
  const pasted = parseOwnCosts('date,value\n'+index.points.map(p=>p.d+','+p.v).join('\n'))
  assert.deepEqual(pasted.points,index.points)
  const input = {type:'own',families:[],points:points(raw.map((_,i)=>3+i%5),raw)}
  const collected = evaluate(input,index,'auto')
  assert.equal(collected.stats.he1.status,'too_few')
  assert.equal(collected.deltas.length,13)
  assert.deepEqual(evaluate(input,{...index,id:'custom',points:pasted.points},'auto').stats,collected.stats)
})

test('private rows and names never enter shared state or persistence APIs',()=>{
  const privateInput = {name:'hidden index',points:points(A.cost)}
  assert.equal(publicFragment('own',[privateInput],'','month'),'')
  for (const mode of ['list','proxy']) {
    const hash = publicFragment(mode,[{...privateInput,gpu:'a100',share:1}],'published','month')
    assert.doesNotMatch(hash,/hidden|2027|2\.5/)
  }
  const script = readFileSync(new URL('../../site/static/basis.js',import.meta.url),'utf8')
  assert.doesNotMatch(script,/localStorage|sessionStorage|indexedDB|document\.cookie|location\.\w+\s*=[^=]|sendBeacon|fetch\(/)
})

test('index proxy is sampled on the shared Monday and Thursday grid',()=>{
  const index = {id:'published',points:points(A.index),frequency:'daily',max_age_days:3,unit:'usd_per_gpu_hour'}
  const source = {...index,id:'cost',type:'proxy',families:[],points:points(A.cost)}
  const result = evaluate(source,index,'auto')
  assert.equal(result.pairs.length,5)
  assert.equal(result.deltas.length,4)
  assert.equal(result.stats.currentBasis.value,.5)
  assert.equal(result.stats.he1.value,null)
  assert.equal(evaluate(source,{...index,unit:'index_points'},'auto').comparable,false)
})

test('empty and single-date results keep missing observations separate from zero',()=>{
  const index = {points:H,frequency:'daily',unit:'usd_per_gpu_hour',max_age_days:3}
  const cost = {type:'own',families:[],points:[]}
  assert.equal(evaluate(cost,index,'auto').stats.currentBasis.status,'too_few')
  const result = evaluate({...cost,points:H},index,'auto')
  assert.equal(result.stats.currentBasis.value,0)
  assert.equal(result.stats.currentPercent.value,0)
  assert.equal(result.stats.he1.have,0)
  assert.equal(result.stats.he1.value,null)
})

test('token indices are not described as a different GPU model',()=>{
  const points = [{d:'2026-03-02',v:1},{d:'2026-03-05',v:2}]
  const input = families=>({type:'list',families,points,monthly:false})
  const index = family=>({id:'x',name:'X',frequency:'daily',max_age_days:3,unit:'usd_per_gpu_hour',gpu_family:family,points})
  assert.match(evaluate(input(['h100']),index('token'),'auto').note,/^Not a GPU rental index/)
  assert.match(evaluate(input([]),index('token'),'auto').note,/^Not a GPU rental index/)
  assert.match(evaluate(input(['token']),index('h100'),'auto').note,/AI token index/)
  assert.match(evaluate(input(['h100']),index('a100'),'auto').note,/^Different GPU model/)
  assert.equal(evaluate(input(['h100-sxm']),index('h100'),'auto').note,'')
})
