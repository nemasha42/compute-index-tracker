import {timestamp,load,el,link,failure} from './common.js'

async function methods() {
  const [{indices},{documents,changes},regression] = await Promise.all(['indices','methodology','regression'].map(load))
  const main = document.querySelector('main')
  main.append(el('p','We compare each index with public rental prices. Fitted weights describe how well those prices track the index. Similar prices can make the split uncertain.'))
  if (regression.status==='unavailable') main.append(el('p','Regression unavailable for this build.'))
  for (const i of [...indices].sort((a,b)=>Number(b.collected)-Number(a.collected) || Number(Boolean(b.latest))-Number(Boolean(a.latest)))) {
    const section = el('section',el('h2',i.name),el('p',i.summary),link(i.homepage_url))
    section.id = i.id
    const docs = documents.filter(d=>d.kind==='methodology' && (d.index_id===i.id || (i.source_id && d.source_id===i.source_id)))
    if (!docs.length) section.append(el('p','Last checked and last changed dates are unavailable.'))
    for (const doc of docs) {
      section.append(el('p',link(doc.url,'Source document'),' · '+doc.status+' · Last checked '+(timestamp(doc.last_checked) ?? 'never')+' · First seen '+(timestamp(doc.first_seen) ?? 'unknown')+' · Last changed '+(timestamp(doc.last_changed) ?? 'unknown')))
      if (doc.archive_url) section.append(link(doc.archive_url,'Archive'))
      if (doc.needs_capture) section.append(el('p','Copies of method pages are kept privately and are not published. The automated job that builds this page cannot see them, so it cannot confirm that the latest wording has been saved.'))
      for (const event of changes.filter(e=>e.doc_id===doc.doc_id))
        section.append(el('p',event.date+' · '+event.summary))
    }
    const fit = regression.indices.find(r=>r.index_id===i.id)
    if (fit) section.append(el('p',fit.sentence.replaceAll("**","")))
    main.append(section)
  }
  const missing = el('section',el('h2','Unverified index series'),
    el('p','The cited contract sources do not establish a specific tracked methodology for these contracts.'))
  missing.id = 'unmapped'
  main.append(missing)
  document.getElementById(location.hash.slice(1))?.scrollIntoView()
}
methods().catch(failure)
