import {el, credits, table, day} from './common.js'

const colors = ['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#56B4E9']
const patterns = ['none','8 4','2 3','10 3 2 3','5 5','12 4']

export function ticks(low,high) {
  const span = high-low || Math.abs(low)*.2 || 1
  const center = low+(high-low)/2
  const min = center-span*.55
  const max = center+span*.55
  const order = 10**Math.floor(Math.log10(span/4))
  for (const factor of [1,1.5,2,2.5,3,4,5,6,8,10,15]) {
    const step = order*factor
    const start = Math.floor(min/step)
    const count = Math.ceil(max/step)-start+1
    if (count>=4 && count<=6)
      return Array.from({length:count},(_,i)=>Number(((start+i)*step).toPrecision(12)))
  }
  return Array.from({length:5},(_,i)=>min+i*(max-min)/4)
}

export function splitGaps(points) {
  const groups = []
  let previous
  for (const p of points) {
    if (p.v == null) {
      previous = null
      continue
    }
    if (!previous || Date.parse(p.d)-Date.parse(previous.d)>14*day) groups.push([])
    groups.at(-1).push(p)
    previous = p
  }
  return groups
}

function svg(tag, attrs, label='') {
  const node = document.createElementNS('http://www.w3.org/2000/svg',tag)
  for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value)
  node.textContent = label
  return node
}

export function lineChart(element,{series,yLabel,dates}) {
  const plot = el('div')
  element.replaceChildren(plot,credits())
  const values = series.flatMap(s=>s.points.map(p=>p.v)).filter(Number.isFinite)
  if (!values.length) {
    plot.append('No data yet.')
    return
  }
  const low = values.reduce((a,b)=>Math.min(a,b))
  const high = values.reduce((a,b)=>Math.max(a,b))
  const axis = ticks(low,high)
  const width = Math.max(310,element.clientWidth)
  const canvas = svg('svg',{viewBox:'0 0 '+width+' 260','aria-label':yLabel})
  const left = 72
  const right = width-16
  const first = Date.parse(dates[0])
  const span = Date.parse(dates.at(-1))-first
  const x = d => left+(right-left)*(span ? (Date.parse(d)-first)/span : .5)
  const y = v => 224-206*(v-axis[0])/(axis.at(-1)-axis[0])
  for (const tick of axis) {
    canvas.append(svg('line',{x1:left,x2:right,y1:y(tick),y2:y(tick),stroke:'currentColor',opacity:.18}),
      svg('text',{x:left-6,y:y(tick)+4,'text-anchor':'end'},tick))
  }
  canvas.append(svg('text',{x:left,y:249},dates[0]))
  if (span) canvas.append(svg('text',{x:right,y:249,'text-anchor':'end'},dates.at(-1)))
  const legend = el('div')
  const maps = series.map(s=>new Map(s.points.map(p=>[p.d,p.v])))
  series.forEach((s,i)=>{
    const style = {stroke:colors[i%6],'stroke-width':s.width ?? 2.5,'stroke-dasharray':patterns[i%6]}
    const sample = svg('svg',{viewBox:'0 0 40 12',style:'display:inline;width:40px'})
    sample.append(svg('line',{x1:0,x2:40,y1:6,y2:6,...style}))
    legend.append(sample,' '+s.name+'  ')
    const points = dates.map(d=>({d,v:maps[i].get(d)}))
    for (const group of splitGaps(points)) {
      if (group.length===1) {
        const p = group[0]
        canvas.append(svg('circle',{cx:x(p.d),cy:y(p.v),r:4,fill:style.stroke}))
      } else canvas.append(svg('polyline',{points:group.map(p=>x(p.d)+','+y(p.v)).join(' '),fill:'none',...style}))
    }
  })
  const readout = el('output')
  const rows = dates.map(d=>[d,...maps.map(m=>m.get(d) ?? '—')])
  const cursor = svg('line',{y1:10,y2:225,stroke:'currentColor'})
  canvas.append(cursor)
  dates.forEach((d,i)=>{
    const a = i ? (x(dates[i-1])+x(d))/2 : left-5
    const b = i+1<dates.length ? (x(dates[i+1])+x(d))/2 : right+5
    const zone = svg('rect',{x:a,y:0,width:b-a,height:230,fill:'transparent',tabindex:0,'aria-label':rows[i].join(' ')})
    const show = () => {
      cursor.setAttribute('x1',x(d))
      cursor.setAttribute('x2',x(d))
      readout.textContent = d+' · '+series.map((s,k)=>s.name+' '+rows[i][k+1]).join(' · ')
    }
    zone.onfocus = zone.onmouseenter = show
    canvas.append(zone)
    if (i===dates.length-1) show()
  })
  const toggle = el('button','Show as table')
  const grid = table(['Date',...series.map(s=>s.name)],rows)
  grid.hidden = true
  toggle.onclick = () => {
    grid.hidden = !grid.hidden
    canvas.style.display = grid.hidden ? 'block' : 'none'
    toggle.textContent = grid.hidden ? 'Show as table' : 'Show chart'
  }
  plot.append(yLabel,axis[0]!==0 ? ' · axis does not start at zero' : '',canvas,legend,readout,toggle,grid)
  if (values.length===1) plot.append(el('p',values[0]+' · One observation so far; a line appears after the next collection.'))
}
