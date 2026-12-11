from pathlib import Path
import math
import pandas as pd
import plotly.express as px
import streamlit as st
from model import load_bom,scenario,CATEGORIES
st.set_page_config(page_title='RG1 | COGS Lab',layout='wide')
st.title('RG1 / COGS Lab')
st.caption('Assembly economics · process Pareto · production scenarios')
source=st.sidebar.file_uploader('Replace indented BOM',type='csv')
try: df,excluded=load_bom(source if source is not None else Path(__file__).with_name('bom.csv'))
except Exception as e: st.error(str(e)); st.stop()
scopes={'Left leg only':'1.3.2','Right leg only':'1.3.3','Both legs':None,'Full clinical kit':'1'}
choice=st.sidebar.radio('Analysis scope',list(scopes)); prefix=scopes[choice]
if prefix: df=df[df.item.str.startswith(prefix+'.')].copy()
else: df=df[df.item.str.startswith(('1.3.2.','1.3.3.'))].copy()
if df.empty: st.error('No rows match this assembly scope. Check item paths.'); st.stop()
st.sidebar.caption('Leg-only excludes waistpack, external cables and detachable patient accessories. All prices are USD.')

if 'modified_costs' not in st.session_state:
    st.session_state.modified_costs={}
if 'modified_processes' not in st.session_state:
    st.session_state.modified_processes={}
if 'selected_category' not in st.session_state:
    st.session_state.selected_category=None

with st.expander('Review / edit manufacturing classifications and BOM costs'):
    st.caption('Processes are inferred, not verified. Edit each line’s classification or enter a known extended cost (scope-adjusted). Changes apply throughout this session.')
    edited=st.data_editor(df[['item','part','description','vendor','total_qty','uom','process','cost','price_status']],disabled=['item','part','description','vendor','total_qty','uom','price_status'],column_config={'process':st.column_config.SelectboxColumn(options=CATEGORIES,required=True),'cost':st.column_config.NumberColumn(min_value=0,format='$%.2f',required=True)},hide_index=True,key='edit_'+choice,use_container_width=True)
    df['process']=edited.process; df['cost']=edited.cost.fillna(0); df.loc[df.cost.gt(0),'price_status']='Priced'
base=df.cost.sum(); missing=df.price_status.ne('Priced').sum()
a,b,c,d=st.columns(4); a.metric('Known material BOM',f'${base:,.2f}'); b.metric('Unique part IDs',df.loc[df.part.ne(''),'part'].nunique()); c.metric('BOM leaf lines',len(df)); d.metric('Missing / zero price lines',missing)
tabs=st.tabs(['Cost overview','Part Pareto','Assembly & suppliers','Scale simulator','Source audit','Category Breakdown'])
def bar(data,group,title):
    g=data.groupby(group,dropna=False).cost.sum().sort_values(ascending=True).reset_index(); g['share']=g.cost/base if base else 0
    fig=px.bar(g,x='cost',y=group,orientation='h',text=g.cost.map(lambda x:f'${x:,.2f}'),hover_data={'share':':.1%'},title=title); fig.update_layout(height=max(340,35*len(g)+100),xaxis_title='USD per selected scope',yaxis_title=None,margin=dict(l=10,r=65,t=50,b=20)); fig.update_traces(textposition='outside',cliponaxis=False)
    
    if group == 'process':
        st.plotly_chart(fig,use_container_width=True)
        st.write('Click a category below for detailed breakdown:')
        for cat in sorted(g[group].unique()):
            if st.button(f'View {cat}',key=f'cat_btn_{cat}'):
                st.session_state.selected_category=cat
    else:
        st.plotly_chart(fig,use_container_width=True)
with tabs[0]:
    bar(df,'process','Manufacturing / procurement cost drivers')
    g=df.groupby('process').cost.sum().sort_values(ascending=False).reset_index(); g['Share (%)']=g.cost/base*100 if base else 0; st.dataframe(g,hide_index=True,column_config={'cost':st.column_config.NumberColumn('Cost',format='$%.2f'),'Share (%)':st.column_config.NumberColumn(format='%.1f')},use_container_width=True)
with tabs[1]:
    cats=st.multiselect('Filter process',sorted(df.process.unique()),default=sorted(df.process.unique())); p=df[df.process.isin(cats)].groupby(['part','description','process','uom'],dropna=False).agg(cost=('cost','sum'),quantity=('total_qty','sum')).reset_index().sort_values('cost',ascending=False); p['Cumulative share (%)']=p.cost.cumsum()/p.cost.sum()*100 if p.cost.sum() else 0
    n=st.slider('Top parts',1,max(2,len(p)),min(15,max(2,len(p)))); top=p.head(n).copy(); top['component']=top.part+' · '+top.description; bar(top,'component','Highest-cost parts'); st.line_chart(p.reset_index(drop=True)['Cumulative share (%)']); st.dataframe(p,hide_index=True,use_container_width=True); st.download_button('Export part Pareto',p.to_csv(index=False),'part_pareto.csv')
with tabs[2]:
    bar(df,'subassembly' if choice.endswith('only') else 'assembly','Assembly cost breakdown'); suppliers=df.assign(vendor=df.vendor.replace('','Unspecified')); bar(suppliers,'vendor','Supplier spend')
with tabs[3]:
    st.subheader('Volume and process cost model'); st.caption('Enter negotiated reductions or process-transition estimates. These are assumptions, not quotes. Part overrides replace (not stack with) process reductions.')
    table=pd.DataFrame({'process':sorted(df.process.unique())}); table['Reduction (%)']=0.0
    table=st.data_editor(table,disabled=['process'],column_config={'Reduction (%)':st.column_config.NumberColumn(min_value=0,max_value=100,step=5,required=True)},hide_index=True,key='rates_'+choice)
    reductions=dict(zip(table.process,table['Reduction (%)'].fillna(0)))
    selected=st.multiselect('Override reduction for individual part IDs',sorted(df.part[df.part.ne('')].unique()),key='override_'+choice); overrides={p:st.number_input(f'{p} reduction (%)',0.,100.,0.,key=choice+p) for p in selected}
    a,b,c=st.columns(3); volume=a.number_input('Production quantity (selected scopes)',1,1000000,500); tooling=b.number_input('One-time tooling / NRE ($)',0.,value=0.,step=1000.); hours=c.number_input('Assembly and test hours / scope',0.,value=0.,step=.5)
    a,b,c=st.columns(3); rate=a.number_input('Loaded labor rate ($/hr)',0.,value=50.); scrap=b.number_input('Material scrap rate (%)',0.,99.,0.); overhead=c.number_input('Overhead markup (%)',0.,value=0.)
    out,s=scenario(df,reductions,overrides,volume,tooling,hours,rate,scrap,overhead)
    a,b,c,d=st.columns(4); a.metric('Future material BOM',f"${s['future']:,.2f}",f"-${s['savings']:,.2f}"); b.metric('Recurring modeled COGS',f"${s['recurring']:,.2f}"); c.metric('COGS incl. NRE allocation',f"${s['effective']:,.2f}"); d.metric('Material-only break-even',f"{math.ceil(s['break_even']):,}" if s['break_even'] is not None else 'N/A')
    comparison=out.groupby('process')[['cost','future_cost']].sum().reset_index(); comparison['savings']=comparison.cost-comparison.future_cost; st.plotly_chart(px.bar(comparison,x='process',y=['cost','future_cost'],barmode='group',title='Baseline vs future material cost'),use_container_width=True)
    vols=sorted(set([1,10,25,50,100,250,500,1000,2500,5000,10000,volume])); curve=pd.DataFrame({'Volume':vols,'Future incl. tooling':[s['recurring']+tooling/v for v in vols],'Baseline incl. same labor / scrap / overhead':[(base/(1-scrap/100)+hours*rate)*(1+overhead/100)]*len(vols)}); st.plotly_chart(px.line(curve,x='Volume',y=curve.columns[1:],log_x=True,markers=True,title='Effective cost vs production volume'),use_container_width=True)
    st.dataframe(comparison,hide_index=True); st.download_button('Export scenario line items',out.to_csv(index=False),'scenario.csv')
with tabs[4]:
    st.caption('Extended cost takes precedence over rounded unit cost; ancestor quantities multiply each leaf. Parents with children are not counted as purchased parts. Missing costs contribute zero until entered.')
    st.write('Nonzero parent prices excluded from roll-up (review for incremental labor or duplicate pricing):'); st.dataframe(excluded[['item','part','description','extended']],hide_index=True)
    st.write('Missing or zero prices in selected scope'); st.dataframe(df[df.price_status.ne('Priced')][['item','part','description','vendor','total_qty','uom','price_status']],hide_index=True)
    st.write('All source leaf lines'); st.dataframe(df[['item','part','description','qty','multiplier','total_qty','uom','unit','extended','cost','process','vendor','price_status']],hide_index=True); st.download_button('Export classified BOM',df.to_csv(index=False),'classified_bom.csv')

with tabs[5]:
    st.subheader('Category Breakdown & Part Modification')
    if st.session_state.selected_category is None:
        st.info('Select a category from the "Cost overview" tab to view details and modify parts.')
    else:
        cat=st.session_state.selected_category
        cat_df=df[df.process==cat].copy()
        if cat_df.empty:
            st.warning(f'No parts found in category: {cat}')
        else:
            col1,col2=st.columns([1,1])
            with col1:
                st.metric('Category Total Cost',f"${cat_df.cost.sum():,.2f}")
                st.metric('Number of Parts',len(cat_df))
                st.metric('% of Total BOM',f"{cat_df.cost.sum()/base*100:.1f}%")
            with col2:
                if st.button('← Back to overview'):
                    st.session_state.selected_category=None
                    st.rerun()
            
            st.divider()
            st.subheader(f'Parts in {cat}')
            
            edit_data=cat_df[['item','part','description','process','cost','uom','total_qty','vendor']].copy().reset_index(drop=True)
            edit_data['modified_cost']=edit_data.apply(lambda r:st.session_state.modified_costs.get((r['item'],r['part']),r['cost']),axis=1)
            edit_data['modified_process']=edit_data.apply(lambda r:st.session_state.modified_processes.get((r['item'],r['part']),r['process']),axis=1)
            
            edited_parts=st.data_editor(edit_data[['part','description','process','cost','modified_process','modified_cost','uom','total_qty','vendor']],
                disabled=['part','description','uom','total_qty','vendor','process','cost'],
                column_config={
                    'process':st.column_config.TextColumn('Original Process'),
                    'cost':st.column_config.NumberColumn('Original Cost',format='$%.2f'),
                    'modified_process':st.column_config.SelectboxColumn('New Process',options=CATEGORIES),
                    'modified_cost':st.column_config.NumberColumn('New Cost',format='$%.2f',min_value=0),
                    'uom':st.column_config.TextColumn(),
                    'total_qty':st.column_config.NumberColumn(format='%.0f'),
                    'vendor':st.column_config.TextColumn()
                },
                hide_index=True,
                use_container_width=True,
                key=f'edit_parts_{cat}_{choice}'
            )
            
            st.session_state.modified_costs={}
            st.session_state.modified_processes={}
            for pos in range(len(edited_parts)):
                orig_row=edit_data.iloc[pos]
                edited_row=edited_parts.iloc[pos]
                key=(orig_row['item'],orig_row['part'])
                if edited_row['modified_cost']!=orig_row['cost']:
                    st.session_state.modified_costs[key]=edited_row['modified_cost']
                if edited_row['modified_process']!=orig_row['process']:
                    st.session_state.modified_processes[key]=edited_row['modified_process']
            
            original_total=cat_df.cost.sum()
            modified_rows=cat_df.copy()
            for idx,row in modified_rows.iterrows():
                key=(row['item'],row['part'])
                if key in st.session_state.modified_costs:
                    modified_rows.at[idx,'cost']=st.session_state.modified_costs[key]
                if key in st.session_state.modified_processes:
                    modified_rows.at[idx,'process']=st.session_state.modified_processes[key]
            modified_total=modified_rows.cost.sum()
            
            st.divider()
            st.subheader('Cost Comparison')
            col1,col2,col3,col4=st.columns(4)
            col1.metric('Original Category Cost',f'${original_total:,.2f}')
            col2.metric('Modified Category Cost',f'${modified_total:,.2f}')
            col3.metric('Savings',f'${original_total-modified_total:,.2f}',delta=f"{(original_total-modified_total)/original_total*100:.1f}%" if original_total>0 else None)
            col4.metric('Impact on Total BOM',f'${(modified_total-original_total):,.2f}')
            
            if original_total!=modified_total:
                comparison_df=pd.DataFrame({
                    'Item': ['Original BOM', 'Modified BOM'],
                    'Category Cost': [original_total, modified_total],
                    'Full BOM Impact': [base, base-original_total+modified_total]
                })
                fig=px.bar(comparison_df,x='Item',y=['Category Cost','Full BOM Impact'],barmode='group',
                    text_auto='$.2f',title=f'{cat} Impact on COGS')
                fig.update_layout(yaxis_title='USD',xaxis_title=None,height=400)
                st.plotly_chart(fig,use_container_width=True)
                
                st.info(f"**Modified Full BOM Cost:** ${base-original_total+modified_total:,.2f} (vs original ${base:,.2f})")

