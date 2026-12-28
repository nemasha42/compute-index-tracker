import {load,el,outsideCollection,timestamp,table,credits,failure} from './common.js'

async function data() {
  const [{counts},health,{indices}] = await Promise.all(['downloads/index','health','indices'].map(load))
  const main = document.querySelector('main')
  main.append(credits(),el('p','On Mondays and Thursdays we check permitted public sources and record what they show. We convert USD rentals to hourly prices per GPU, using 730 hours per month. We take the median within each provider, then across providers. A matched change uses only offers and providers seen on both dates.'),
    el('h2','Raw downloads'),el('p',"Each UTF-8 CSV keeps the original rows. The corrected and voided flags show later edits. Text starting with =, +, -, @ (including their full-width forms), a tab, a carriage return or a line feed gets a leading apostrophe (') to prevent spreadsheet formulas. Numeric fields are exempt."))
  const descriptions = {
    index_values:'value_text is the original quote. value is numeric. as_of is the index date and observed_at is when we saw it.',
    prices:'price_text is the original quote. gpu_count and price_unit describe the offer. usd_per_gpu_hour is the converted rate.',
    document_changes:'doc_id identifies the document. summary and sections describe differences between snapshots.',
    source_status:'status records the outcome. rows counts observations. message explains failures.',
    corrections:'target_record_id identifies the original. action voids or replaces it. replacement holds amended fields.'
  }
  main.append(table(['CSV','Rows','Fields'],Object.entries(counts).map(([key,n])=>{
    const a = el('a',key+'.csv')
    a.href = 'data/downloads/'+encodeURIComponent(key)+'.csv'
    return [a,n,descriptions[key]]
  })))
  main.append(el('h2','Source status'),table(['Source','Status','Last attempt','Last success','Terms','Details'],
    health.sources.map(s=>[s.name,s.status,timestamp(s.last_attempt) ?? "never",timestamp(s.last_success) ?? "never",s.terms_status+' · '+(s.terms_checked_on ?? 'unreviewed')+(s.terms_changed_since_review ? ' · changed since review' : ''),s.status==='not_collected' ? 'Outside collection policy.' : s.message ?? '—'])))
  main.append(el('h2','Excluded price rows'),table(['Reason','Rows'],Object.entries(health.excluded_rows).map(([k,n])=>[k.replaceAll('_',' '),n])),
    el('p','We exclude non-USD prices, unknown terms, unknown billing periods, unsupported statistics and services outside virtual machines and marketplace offers.'),
    el('h2','Method documents with no saved copy visible to the page build'),el('p',health.documents_needing_capture.join(', ') || 'None'),
    outsideCollection(indices))
}
data().catch(failure)
