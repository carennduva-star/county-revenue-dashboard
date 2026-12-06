import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title='County Revenue Dashboard', layout='wide')
st.title('County Revenue Performance Dashboard')
st.caption('MBA mini-project | Illustrative data only, not official county records')
departments = ['Parking', 'Business Permits', 'Markets', 'Property Rates']
months = pd.date_range('2026-01-01', periods=12, freq='MS')
rows = []
for i, month in enumerate(months):
    for j, department in enumerate(departments):
        target = (j+2)*1000000
        actual = round(target*(0.75+((i*7+j*3)%35)/100))
        rows.append([month, department, target, actual])
df = pd.DataFrame(rows, columns=['Month','Department','Target','Actual'])
st.sidebar.header('Filter options')
selected = st.sidebar.multiselect('Revenue department', departments, default=departments)
period = st.sidebar.select_slider('Reporting period', options=list(months.strftime('%b %Y')), value=('Jan 2026','Dec 2026'))
start, end = [pd.to_datetime(x, format='%b %Y') for x in period]
f = df[df.Department.isin(selected) & df.Month.between(start,end)]
if f.empty:
    st.warning('Select at least one department to view results.')
    st.stop()
a,t = f.Actual.sum(),f.Target.sum()
c1,c2,c3 = st.columns(3)
c1.metric('Revenue collected', f'KES {a:,.0f}')
c2.metric('Revenue target', f'KES {t:,.0f}')
c3.metric('Target achievement', f'{a/t:.1%}')
monthly = f.groupby('Month',as_index=False)[['Actual','Target']].sum()
st.plotly_chart(px.line(monthly,x='Month',y=['Actual','Target'],markers=True,title='Monthly revenue performance',labels={'value':'Revenue (KES)','variable':'Measure'}),use_container_width=True)
by_dept = f.groupby('Department',as_index=False)[['Actual','Target']].sum()
left,right = st.columns(2)
with left:
    st.plotly_chart(px.bar(by_dept,x='Department',y=['Actual','Target'],barmode='group',title='Actual versus target by department',labels={'value':'Revenue (KES)','variable':'Measure'}),use_container_width=True)
with right:
    st.plotly_chart(px.pie(by_dept,names='Department',values='Actual',title='Share of revenue collected'),use_container_width=True)
with st.expander('View filtered data'):
    st.dataframe(f,use_container_width=True,hide_index=True)
    st.download_button('Download filtered data',f.to_csv(index=False),'revenue.csv','text/csv')
