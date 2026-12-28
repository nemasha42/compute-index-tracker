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

if (typeof document !== 'undefined') {
  const page = location.pathname.split('/').pop() || 'index.html'
  document.querySelector('nav a[href="'+CSS.escape(page)+'"]')?.setAttribute('aria-current','page')
  load('meta').then(meta => {
    document.querySelector('#last').textContent = 'Last collection · '+(meta.last_run_at ?? 'No data yet.')
    if (overdue(meta)) document.querySelector('[role=alert]').textContent =
      'Collection has not run since '+meta.last_run_at.slice(0,10)+'. Everything below may be out of date.'
  }).catch(failure)
}
