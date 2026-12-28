import {day} from './common.js'

export function alignSeries(dates, points, maxAgeDays) {
  return dates.map(date => {
    let left = 0
    let right = points.length
    while (left < right) {
      const middle = Math.floor((left+right)/2)
      if (points[middle].d <= date) left = middle+1
      else right = middle
    }
    const point = points[left-1]
    return point && Date.parse(date)-Date.parse(point.d) <= maxAgeDays*day
      ? {asOf:point.d, v:point.v} : null
  })
}

export function twiceWeeklyDates(from,to) {
  const dates = []
  for (let t=Date.parse(from); t<=Date.parse(to); t+=day) {
    const date = new Date(t)
    if ([1,4].includes(date.getUTCDay())) dates.push(date.toISOString().slice(0,10))
  }
  return dates
}

// Change over about 30 days, or null without a reference close to 30 days back or when the
// publisher's basket changed in between.
export function change30(points, latest, maxAgeDays) {
  const target = new Date(Date.parse(latest.as_of)-30*day).toISOString().slice(0,10)
  const [before] = alignSeries([target],points,Math.min(4,maxAgeDays))
  if (!before) return null
  const baskets = points.filter(p=>p.d>=before.asOf && p.d<=latest.as_of).map(p=>p.basket)
  return new Set(baskets).size>1 ? null : {since:before.asOf, v:Number((latest.value-before.v).toFixed(6))}
}
