// Regression tests for the browser findings in reviews/phases-3-5.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {costFromCells,monthlyPairs} from '../../site/static/basis-math.js'
import {evaluate,display} from '../../site/static/basis.js'
import {change30} from '../../site/static/align.js'

const usd = 'usd_per_gpu_hour'
const daily = (from,count,value,extra=()=>({}))=>Array.from({length:count},(_,i)=>{
  const d = new Date(Date.parse(from)+i*86400000).toISOString().slice(0,10)
  return {d,v:value(i),...extra(i,d)}
})
const index = (points,more={})=>({id:'x',name:'X',frequency:'daily',max_age_days:3,unit:usd,points,...more})
const own = points=>({type:'own',families:[],points,monthly:false})
const weekday = d=>new Date(d).getUTCDay()

test('2 · daily pasted costs are sampled twice a week',()=>{
  const row = evaluate(own(daily('2026-03-02',31,i=>2+i*.01*(i%3))),
    index(daily('2026-03-02',31,i=>3+i*.02)),'auto')
  assert.equal(row.deltas.length,8)
  assert.ok(row.deltas.every(p=>[1,4].includes(weekday(p.from)) && [1,4].includes(weekday(p.to))))
})

test('3 · monthly costs pair with the same calendar month',()=>{
  const cost = [['2026-01-01',5],['2026-02-01',6],['2026-03-01',7]].map(([d,v])=>({d,v}))
  const levels = [['2026-01-31',4],['2026-02-28',5],['2026-03-31',6]].map(([d,v])=>({d,v}))
  const pairs = monthlyPairs(cost,levels,{frequency:'monthly',costFrequency:'monthly',currentMonth:'2026-04'})
  assert.deepEqual(pairs.map(p=>p.c-p.i),[1,1,1])
  const row = evaluate({...own(cost),monthly:true,frequency:'monthly'},
    index(levels,{frequency:'monthly',max_age_days:35}),'auto')
  assert.equal(row.stats.currentBasis.value,1)
})

test('8 · an index is not evidence about itself',()=>{
  const points = daily('2026-03-02',120,i=>2+(i%5)*.1)
  const self = index(points)
  const row = evaluate({...self,type:'proxy',families:[]},self,'auto')
  assert.deepEqual(row.deltas,[])
  assert.notEqual(row.stats.he1.status,'ok')
  assert.notEqual(row.stats.heStar.status,'ok')
})

for (const [number,field,before,after] of [
  [9,'basket','original','expanded'],[18,'quality','full','indicative']
]) test(number+' · changes across a '+field+' break are excluded from risk',()=>{
  const cost = own(daily('2026-03-02',29,i=>2+(i%4)*.1))
  const mark = i=>({[field]:i<14 ? before : after})
  const plain = evaluate(cost,index(daily('2026-03-02',29,i=>3+(i%3)*.1)),'auto')
  const marked = evaluate(cost,index(daily('2026-03-02',29,i=>3+(i%3)*.1,mark)),'auto')
  assert.equal(marked.pairs.length,plain.pairs.length)
  if (field==='basket') assert.equal(marked.deltas.length,plain.deltas.length-1)
  else assert.ok(marked.deltas.length && marked.deltas.every(p=>p.to<'2026-03-16'))
})

test('10 · a missing basket leg does not erase the other leg\'s move',()=>{
  const point = (d,v,chg)=>({d,v,chg})
  const full = [point('2026-03-02',1,null),point('2026-03-05',3,2),point('2026-03-09',3,0)]
  const gap = [point('2026-03-02',1,null),point('2026-03-09',1,0)]
  const levels = costFromCells([{share:1,points:full},{share:1,points:gap}])
  assert.deepEqual(levels.map(p=>[p.v,p.chg]).at(-1),[2,1])
})

test('11 · the 30-day change needs a reference near 30 days back',()=>{
  const latest = {as_of:'2026-12-28',value:'113'}
  assert.equal(change30([{d:'2026-10-31',v:109.66},{d:'2026-12-28',v:113}],latest,62),null)
  assert.deepEqual(change30([{d:'2026-11-27',v:110},{d:'2026-12-28',v:113}],latest,62),
    {since:'2026-11-27',v:3})
  assert.equal(change30([{d:'2026-11-27',v:110,basket:'original'},
    {d:'2026-12-28',v:113,basket:'expanded'}],latest,62),null)
})

test('19 · constant changes are not called unchanged costs',()=>{
  const row = (dC,variance)=>({sampling:'half_week',deltas:[{dC},{dC}],
    stats:{he1:{status:'undefined'},costVolatility:{value:variance}}})
  assert.match(display(row(1,0),'he1'),/constant/)
  assert.doesNotMatch(display(row(1,0),'he1'),/all zero/)
  assert.match(display(row(0,0),'he1'),/all zero/)
})
