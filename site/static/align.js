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
