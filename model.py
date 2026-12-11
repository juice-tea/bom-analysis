import pandas as pd
import re

CATEGORIES=['Machined metal','Printed plastic','Carbon fiber structure','Carbon fiber accessories','PCBAs','Instrumentation','Motors','Fasteners','Purchased mechanical hardware','Wiring and connectors','Sheet metal / cut parts','Batteries and charger','FSR sensors','Labels and overlays','Other / review']
def classify(row):
    n=row['description'].lower(); v=row['vendor'].lower(); p=row['part']
    if 'torque sensor' in n: return 'Instrumentation'
    if n.startswith('pcba'): return 'PCBAs'
    if n.startswith('motor,'): return 'Motors'
    if 'carbon fiber' in n: return 'Carbon fiber structure' if 'support plate' in n else 'Carbon fiber accessories'
    if 'rapidmade' in v: return 'Printed plastic'
    if 'sendcutsend' in v.replace(' ',''): return 'Sheet metal / cut parts'
    if any(s in v for s in ['yuanhuijin','vok manufacturing','bde,','circular technologies']): return 'Machined metal'
    if re.match(r'(screw|washer|retaining ring|dowel pin|insert, heat set|nut)',n): return 'Fasteners'
    if re.match(r'(wire|lead|jumper|cable|connector|receptacle|plug|terminal|heat shrink|pin,.*connector)',n): return 'Wiring and connectors'
    if re.match(r'(bearing|belt|pulley|spring|cam lever|spacer)',n) and v: return 'Purchased mechanical hardware'
    if re.match(r'(battery|charger)',n): return 'Batteries and charger'
    if n.startswith('fsr'): return 'FSR sensors'
    if re.match(r'(label|overlay)',n): return 'Labels and overlays'
    return 'Other / review'

def load_bom(source):
    raw=pd.read_csv(source,dtype=str,keep_default_na=False)
    raw=raw.rename(columns={'Item No.':'item','Part/Assy Number':'part','Part Name / Description':'description','Quantity':'qty','Unit of Measure':'uom','Approved Vendor(s)':'vendor','Unit Cost':'unit','Extended Cost':'extended'})
    raw=raw[raw.item.str.match(r'^1(?:\.\d+)*$')].copy()
    if raw.item.duplicated().any(): raise ValueError('Duplicate item paths in BOM')
    for col in ['qty','unit','extended']:
        raw[col]=pd.to_numeric(raw[col].str.replace(r'[$,]','',regex=True),errors='coerce')
    if raw.qty.isna().any() or (raw.qty<0).any(): raise ValueError('Missing or negative quantity')
    paths=set(raw.item); qty=raw.set_index('item').qty.to_dict(); desc=raw.set_index('item').description.to_dict()
    parents={i.rsplit('.',1)[0] for i in paths if '.' in i}
    records=[]
    for _,r in raw.iterrows():
        if r['item'] in parents: continue
        tokens=r['item'].split('.'); ancestors=['.'.join(tokens[:i]) for i in range(1,len(tokens))]; factor=1
        for a in ancestors: factor*=qty.get(a,1)
        local=r.extended if pd.notna(r.extended) else r.unit*r.qty
        rec=r.to_dict(); rec.update(multiplier=factor,total_qty=r.qty*factor,cost=0 if pd.isna(local) else local*factor,price_status='Missing' if pd.isna(local) or (local==0 and pd.isna(r.unit)) else 'Zero' if local==0 else 'Priced',assembly=desc.get('.'.join(tokens[:3]),r.description),subassembly=desc.get('.'.join(tokens[:4]),r.description))
        rec['process']=classify(rec); records.append(rec)
    leaves=pd.DataFrame(records)
    excluded=raw[raw.item.isin(parents)&raw.extended.fillna(0).ne(0)]
    return leaves,excluded

def scenario(df, reductions, overrides, volume, tooling, hours, rate, scrap, overhead):
    out=df.copy(); out['reduction']=out.process.map(reductions).fillna(0)
    out['reduction']=out.part.map(overrides).fillna(out.reduction)
    out['future_cost']=out.cost*(1-out.reduction/100)
    base=out.cost.sum(); future=out.future_cost.sum(); labor=hours*rate
    recurring=(future/(1-scrap/100)+labor)*(1+overhead/100)
    return out,dict(base=base,future=future,savings=base-future,recurring=recurring,effective=recurring+tooling/volume,break_even=tooling/(base-future) if base>future else None)
