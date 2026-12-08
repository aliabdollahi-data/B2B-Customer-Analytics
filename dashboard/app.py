import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title='B2B Customer Intelligence', page_icon='📊', layout='wide')
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
IMAGES = ROOT / 'images'
TIERS = ['Base', 'Growth', 'Premium', 'Elite']
TC = dict(zip(TIERS, ['#94A3B8','#2563EB','#16A34A','#D97706']))
SEGMENTS = ['Champions','At-Risk','Growth Potential','Low Priority']
SC = dict(zip(SEGMENTS,['#16A34A','#DC2626','#2563EB','#94A3B8']))

@st.cache_data
def read_csv(name):
    return pd.read_csv(DATA / name)

def load(name):
    try:
        return read_csv(name)
    except (OSError, ValueError) as exc:
        st.error(f'Cannot load {name}: {exc}')
        st.stop()

def image(name):
    path = IMAGES / name
    if path.is_file():
        st.image(str(path), use_container_width=True)
    else:
        st.warning(f'Missing image: {name}')

def chart(fig):
    fig.update_layout(template='plotly_white', margin=dict(t=65,b=40,l=40,r=30))
    st.plotly_chart(fig, use_container_width=True)

def table(frame):
    st.dataframe(frame.round(2), use_container_width=True, hide_index=True)

def bar(frame,x,y,title,colors=None,order=None):
    fig=px.bar(frame,x=x,y=y,color=x if colors else None,color_discrete_map=colors,category_orders={x:order} if order else None,title=title,text_auto='.3s')
    fig.update_layout(showlegend=False)
    fig.update_traces(textposition='outside',cliponaxis=False)
    chart(fig)

def profile(field):
    out=df.groupby(field).agg(Customers=('Customer_ID','count'),Revenue=('Revenue_Current','sum'),Median_Revenue=('Revenue_Current','median'),Churned=('Churn','sum'),Churn_Rate=('Churn','mean')).reset_index()
    out['Churn_Rate']*=100
    out['Customer_Share']=100*out.Customers/len(df)
    out['Revenue_Share']=100*out.Revenue/df.Revenue_Current.sum()
    return out

df=load('customer_opportunities.csv')
required={'Customer_ID','Revenue_Current','Revenue_Previous','Revenue_Change_Pct','Churn','Tier','Segment','Customer_Score','Upsell_Score'}
if missing:=required-set(df.columns):
    st.error(f'Missing columns: {sorted(missing)}'); st.stop()

st.sidebar.title('Customer Intelligence')
st.sidebar.caption('B2B Analytics & Decision Support')
page=st.sidebar.radio('Navigation',['Executive Overview','Customer Segmentation','Customer Scoring','Churn Prediction','Economic Optimization','Sales Opportunities'])
st.sidebar.info('Independent Portfolio Project\n\n100% Synthetic Data\n\nDeveloped by Ali Abdollahi')
st.sidebar.markdown('[GitHub](https://github.com/aliabdollahi-data)')
st.title(page)

if page=='Executive Overview':
    total=df.Revenue_Current.sum(); previous=df.Revenue_Previous.sum()
    a,b,c,d,e=st.columns(5)
    a.metric('Total Customers',f'{len(df):,}')
    b.metric('Total Revenue',f'{total/1e9:.3f}B',help=f'Exact revenue: {total:,.2f} monetary units')
    c.metric('Revenue Growth',f'{(total/previous-1)*100:.2f}%' if previous else 'N/A')
    d.metric('Churn Rate',f'{df.Churn.mean()*100:.2f}%')
    e.metric('Median Revenue',f'{df.Revenue_Current.median():,.0f}')
    p=profile('Tier')
    a,b=st.columns(2)
    with a: bar(p,'Tier','Customers','Customer Distribution by Tier',TC,TIERS)
    with b: bar(p,'Tier','Revenue_Share','Revenue Share by Tier (%)',TC,TIERS)
    a,b=st.columns(2)
    with a: chart(px.bar(p,x='Tier',y=['Customer_Share','Revenue_Share'],barmode='group',category_orders={'Tier':TIERS},title='Customer Share vs Revenue Share (%)'))
    with b: bar(p,'Tier','Churn_Rate','Churn Rate by Tier (%)',TC,TIERS)
    st.subheader('Customer Tier Summary'); table(p)
    with st.expander('Exploratory Data Analysis'):
        for name in ['01_revenue_distribution.png','02_revenue_boxplot.png','03_revenue_change.png','04_industry_churn.png','05_correlation_matrix.png','06_revenue_by_churn.png']: image(name)

elif page=='Customer Segmentation':
    st.caption('Business-driven segmentation based on current revenue and revenue growth.')
    p=profile('Segment'); cols=st.columns(4)
    for col,s in zip(cols,SEGMENTS): col.metric(s,f'{(df.Segment==s).sum():,}')
    selected=st.multiselect('Segments',SEGMENTS,default=SEGMENTS)
    sub=df[df.Segment.isin(selected)&(df.Revenue_Current>0)]
    fig=px.scatter(sub,x='Revenue_Change_Pct',y='Revenue_Current',color='Segment',color_discrete_map=SC,log_y=True,hover_name='Customer_ID',opacity=.45,title='Customer Value and Revenue Trend')
    fig.add_vline(x=0,line_dash='dash'); fig.add_hline(y=df.Revenue_Current.median(),line_dash='dash'); chart(fig)
    a,b=st.columns(2)
    with a: bar(p,'Segment','Revenue_Share','Revenue Share (%)',SC,SEGMENTS)
    with b: bar(p,'Segment','Churn_Rate','Churn Rate (%)',SC,SEGMENTS)
    table(p)
    with st.expander('K-Means and PCA diagnostics'):
        st.warning('Silhouette scores were low (maximum about 0.1232). Two PCA components explain 32.17% of variance. Business rules were retained for interpretability, not because they prove natural clusters.')
        a,b=st.columns(2)
        with a: image('07_elbow_method.png')
        with b: image('08_silhouette_score.png')
        k=st.radio('Number of clusters',[3,4,8],horizontal=True)
        image(f'09_pca_clusters_k{k}.png')

elif page=='Customer Scoring':
    st.caption('Illustrative customer scoring and tier assignment.')
    a,b,c=st.columns(3)
    a.metric('Mean Score',f'{df.Customer_Score.mean():.2f}')
    b.metric('Median Score',f'{df.Customer_Score.median():.2f}')
    c.metric('Elite Customers',f'{(df.Tier=="Elite").sum():,}')
    fig=px.histogram(df,x='Customer_Score',nbins=40,title='Customer Score Distribution')
    for threshold in [40,60,80]: fig.add_vline(x=threshold,line_dash='dash',line_color='red')
    chart(fig)
    p=profile('Tier'); a,b=st.columns(2)
    with a: bar(p,'Tier','Customers','Customer Distribution',TC,TIERS)
    with b: bar(p,'Tier','Median_Revenue','Median Revenue',TC,TIERS)
    table(p)
    st.subheader('Segment and Tier Matrix'); st.dataframe(pd.crosstab(df.Segment,df.Tier).reindex(index=SEGMENTS,columns=TIERS,fill_value=0))
    tiers=st.multiselect('Filter customer tiers',TIERS,default=TIERS)
    sub=df[df.Tier.isin(tiers)].sort_values('Customer_Score',ascending=False)
    fields=['Customer_ID','Tier','Segment','Customer_Score','Revenue_Current']
    table(sub[fields]); st.download_button('Download filtered customers',sub[fields].to_csv(index=False),'filtered_customers.csv','text/csv')

elif page=='Churn Prediction':
    st.caption('Held-out test results on synthetic data. Positive class: churn.')
    m=load('model_comparison.csv'); table(m)
    if {'Model','Precision','Recall','F1_Score','Average_Precision'}.issubset(m.columns):
        chart(px.bar(m,x='Model',y=['Precision','Recall','F1_Score','Average_Precision'],barmode='group',title='Model Performance Comparison'))
    st.info('Churn is rare (1.93% overall). Accuracy alone is misleading. Logistic regression had higher average precision; random forest had higher F1 at the evaluated default thresholds.')
    model=st.selectbox('Confusion matrix',['Dummy_Classifier','Logistic_Regression','Random_Forest'],format_func=lambda x:x.replace('_',' '))
    image(f'13_{model}.png')
    a,b=st.columns(2)
    with a: image('14_roc_comparison.png')
    with b: image('15_precision_recall.png')

elif page=='Economic Optimization':
    st.caption('Scenario analysis using fixed held-out classification outcomes, not realized campaign profit.')
    t=load('threshold_test_comparison.csv'); table(t)
    a,b=st.columns(2)
    with a: image('16_threshold_optimization.png')
    with b: image('17_economic_optimization.png')
    st.subheader('Campaign Economics Simulator')
    a,b,c=st.columns(3)
    cost=a.number_input('Cost per contact',min_value=0.0,value=100.0,step=25.0)
    value=b.number_input('Value per retained customer',min_value=0.0,value=5000.0,step=500.0)
    rate=c.slider('Retention success (%)',0,100,30)/100
    if {'Strategy','TP','Contacts'}.issubset(t.columns):
        sim=t[['Strategy','TP','Contacts']].copy()
        sim=pd.concat([sim,pd.DataFrame([{'Strategy':'No Campaign','TP':0,'Contacts':0}])],ignore_index=True)
        sim['Cost']=sim.Contacts*cost; sim['Expected_Benefit']=sim.TP*value*rate
        sim['Net_Benefit']=sim.Expected_Benefit-sim.Cost
        best=sim.loc[sim.Net_Benefit.idxmax()]
        st.metric('Best among evaluated strategies',str(best.Strategy),f'{best.Net_Benefit:,.0f} net benefit')
        chart(px.bar(sim,x='Strategy',y='Net_Benefit',color='Net_Benefit',color_continuous_scale='RdYlGn',title='Scenario Net Benefit'))
        table(sim)
    else: st.warning('Simulator requires Strategy, TP and Contacts columns.')
    st.caption('Changing assumptions compares the saved strategies; it does not re-optimize the threshold or estimate causal retention effects.')
    with st.expander('Saved threshold analysis'): table(load('threshold_analysis.csv'))

elif page=='Sales Opportunities':
    targets=load('upsell_targets.csv')
    if not {'Revenue_Current','Tier','Upsell_Score'}.issubset(targets.columns): st.error('Missing target columns'); st.stop()
    eligible=df[(df.Churn==0)&(df.Revenue_Change_Pct>=0)&(df.Product_Count<6)]
    a,b,c=st.columns(3)
    a.metric('Total Customers',f'{len(df):,}'); b.metric('Eligible Customers',f'{len(eligible):,}'); c.metric('Target Customers',f'{len(targets):,}')
    chart(px.funnel(x=[len(df),len(eligible),len(targets)],y=['All Customers','Eligible','Targeted'],title='Upsell Selection Funnel'))
    image('18_upsell_opportunity.png')
    st.subheader('Revenue Opportunity Simulator')
    a,b=st.columns(2)
    conversion=a.slider('Conversion rate (%)',0,100,15)/100
    uplift=b.slider('Revenue uplift (%)',0,100,10)/100
    targets=targets.copy(); targets['Scenario_Incremental_Revenue']=targets.Revenue_Current*conversion*uplift
    st.metric('Expected Incremental Revenue',f'{targets.Scenario_Incremental_Revenue.sum():,.2f}')
    p=targets.groupby('Tier').agg(Customers=('Customer_ID','count'),Expected_Revenue=('Scenario_Incremental_Revenue','sum')).reindex(TIERS,fill_value=0).reset_index()
    bar(p,'Tier','Expected_Revenue','Expected Incremental Revenue by Tier',TC,TIERS); table(p)
    st.caption('Illustrative assumptions, not validated purchase probabilities or net profit. Eligibility assumes Churn represents known current status; if it is a future outcome, remove it before operational targeting.')
    tiers=st.multiselect('Target tiers',TIERS,default=TIERS)
    sub=targets[targets.Tier.isin(tiers)].sort_values('Upsell_Score',ascending=False)
    table(sub); st.download_button('Download target customers',sub.to_csv(index=False),'upsell_targets_scenario.csv','text/csv')

st.divider()
st.caption('B2B Customer Intelligence | Ali Abdollahi | Synthetic Data Portfolio Project | Monetary values in illustrative units')
