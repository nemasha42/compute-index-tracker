export const day = 86400000
export function overdue(meta, now = Date.now()) {
  return Boolean(meta.last_run_at && now - Date.parse(meta.last_run_at) > meta.max_expected_gap_days * day)
}

export function allowed(url) {
  if (typeof url !== "string" || !/^https?:\/\//i.test(url)) return false
  try {
    const host = new URL(url).hostname.replace(/\.+$/, '')
    return !/(^|\.)silicondata\.com$/i.test(host)
  } catch (error) {
    if (error instanceof TypeError) return false
    throw error
  }
}

export function el(tag, ...children) {
  const node = document.createElement(tag)
  node.append(...children.map(value => value ?? 'not published'))
  return node
}

export function link(url, label = url) {
  if (!allowed(url)) return el('span', label)
  const anchor = el('a', label)
  anchor.href = url
  return anchor
}

export function table(headers, rows) {
  const grid = el('table', el('thead', el('tr', ...headers.map(h => el('th', h)))))
  const body = el('tbody')
  for (const row of rows) body.append(el('tr', ...row.map(value => el('td', value))))
  grid.append(body)
  const frame = el('div', grid)
  frame.className = 'scroll'
  return frame
}

export function credits() {
  const note = el('small', 'Sources · ')
  for (const [name,url,licence] of [
    ['GPURentalPrices','https://gpurentalprices.com/gpu-price-index','CC BY 4.0'],
    ['Spheron','https://www.spheron.network/gpu-price-index/','CC BY 4.0'],
    ['Babbage','https://www.babbageindex.com/','CC BY 4.0 through 2026-12-31'],
    ['BenchLM.ai','https://benchlm.ai/token-price-index','CC BY-NC 4.0, non-commercial'],
    ['MPW','https://modelpricewatch.com/price-index/',''],
  ]) note.append(link(url,name), ' '+licence+' · ')
  return note
}

export async function load(name) {
  const response = await fetch('data/'+name+'.json')
  if (!response.ok) throw Error(name+' unavailable')
  return response.json()
}

export function failure(error) {
  document.querySelector('[role=alert]').textContent = error.message
}

export function timestamp(value) {
  if (!value?.includes('T')) return value
  return new Date(value).toLocaleString('en-GB',{
    day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'UTC'
  }).replace(' at ', ', ')+' UTC'
}

export function outsideCollection(indices) {
  function reason(index) {
    const note = index.not_collected_reason ?? ''
    if (note.startsWith('No copying')) return 'The publisher requires written permission to store and share the data.'
    if (note.startsWith('Section 3')) return 'The publisher prohibits systematic collection and publication of historical values.'
    if (note.startsWith('Compute Desk')) return 'The licence limits use to individuals and prohibits copying.'
    if (note.startsWith('Subscription')) return 'Values are available only by subscription.'
    if (note.startsWith('No scraping clause')) return 'We could not find a published index value.'
    if (note.startsWith('No scraping or reuse')) return 'The publisher withholds the values.'
    if (note.startsWith('Not read')) return 'The site timed out before we could check the terms.'
    if (note.startsWith('MIT')) return 'The index is inactive.'
    if (note.startsWith('Personal')) return 'The publisher allows personal use only.'
    if (note.startsWith('No index page')) return 'We could not find the index page or its terms.'
    if (note.startsWith('No licence')) return 'We could not find a licence covering republication.'
    if (note.startsWith('No scraping or systematic')) return 'The publisher requires written permission for systematic collection.'
    if (note.startsWith('CC BY')) return 'The chart licence does not cover the table values.'
    if (note.startsWith('Terms ban')) return 'The publisher prohibits automated collection.'
    return 'We could not confirm permission to collect and publish the values.'
  }
  const rows = indices.filter(i=>!i.collected).map(i=>[i.name,reason(i)])
  return el('details',el('summary','Indices outside collection ('+rows.length+')'),table(['Index','Why not collected'],rows))
}

if (typeof document !== 'undefined') {
  const page = location.pathname.split('/').pop() || 'index.html'
  document.querySelector('nav a[href="'+CSS.escape(page)+'"]')?.setAttribute('aria-current','page')
  load('meta').then(meta => {
    document.querySelector('#last').textContent = 'Last collection · '+(timestamp(meta.last_run_at) ?? 'No data yet.')
    if (overdue(meta)) document.querySelector('[role=alert]').textContent =
      'Collection has not run since '+timestamp(meta.last_run_at)+'. Everything below may be out of date.'
  }).catch(failure)
}
