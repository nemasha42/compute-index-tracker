import {load,el,table,link,failure} from './common.js'

async function futures() {
  const {contracts} = await load('futures')
  const main = document.querySelector('main')
  main.append(el('p','Dated futures can hedge a rental period. Perpetuals have recurring funding payments, swaps depend on negotiated terms and binary events pay on an outcome.'))
  for (const [kind,title] of Object.entries({future:'Futures',perpetual:'Perpetuals',swap:'Swaps',binary:'Binary events'})) {
    const rows = contracts.filter(c=>c.instrument===kind).map(c=>{
      const index = el('a', c.index_name)
      index.href = 'methodology.html#'+encodeURIComponent(c.index_id ?? 'unmapped')
      const refs = el('div')
      for (const s of c.sources) refs.append(el('p',link(s.url,'Checked on '+s.checked_on)))
      return [el('div',c.name,el('p',c.venue),c.code),index,
        el('div',c.status_note,el('p',c.status_date)),c.contract_size,c.quote_unit,c.settlement_rule,
        c.listed_months,c.first_trade_date,c.volume_note,c.open_interest_note,refs]
    })
    main.append(el('h2',title),table(['Contract','Index','Status','Size','Quote','Settlement','Months','First trade','Volume','Open interest','Sources'],rows))
  }
}
futures().catch(failure)
