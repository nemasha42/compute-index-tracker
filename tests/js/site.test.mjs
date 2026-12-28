import {test} from 'node:test'
import assert from 'node:assert/strict'
import {alignSeries,twiceWeeklyDates} from '../../site/static/align.js'
import {ticks,splitGaps} from '../../site/static/chart.js'
import {allowed,overdue,day} from '../../site/static/common.js'

test('UTC dates and age limits',()=>{
  const dates = ['2027-01-04','2027-01-07','2027-01-11','2027-01-02']
  const points = [{d:'2027-01-03',v:2},{d:'2027-01-06',v:2.1}]
  assert.deepEqual(alignSeries(dates,points,3),[{asOf:points[0].d,v:2},{asOf:points[1].d,v:2.1},null,null])
  assert.deepEqual(twiceWeeklyDates('2027-01-03','2027-01-11'),dates.slice(0,3))
})
test('tick bounds and missing observations',()=>{
  for (const [lo,hi] of [[0,0],[1,5],[-.04,.02],[2,2.00001]]) {
    const axis = ticks(lo,hi)
    assert.ok(axis.length>=4 && axis.length<=6)
    assert.ok(axis[0]<lo && axis.at(-1)>hi)
  }
  const points = [1,15,30].map(n=>({d:'2027-01-'+String(n).padStart(2,'0'),v:n}))
  assert.deepEqual(splitGaps(points),[points.slice(0,2),points.slice(2)])
  points[1].v = null
  assert.equal(splitGaps(points).length,2)
})
test('collection delay',()=>{
  const meta = {last_run_at:'2027-01-01T00:00:00Z',max_expected_gap_days:5}
  for (const n of [4,5,6]) assert.equal(overdue(meta,Date.parse(meta.last_run_at)+n*day),n>5)
})
test('publisher restrictions apply after hostname parsing',()=>{
  for (const url of ['https://silicondata.com','http://WWW.SiliconData.com./x','https://a.test@silicondata.com','javascript:alert(1)','//gpu.test'])
    assert.equal(allowed(url),false)
  assert.ok(allowed('https://gpu.test'))
})
