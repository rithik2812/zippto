import pandas as pd, numpy as np, json, os
p='outputs/clean_orders.csv'
df=pd.read_csv(p)
df['dt_ist']=pd.to_datetime(df['dt_ist'],utc=True).dt.tz_convert('Asia/Kolkata')
launch=pd.Timestamp('2026-09-28',tz='Asia/Kolkata')
s=df[df.dt_ist>=launch].copy()
s['night']=s.dt_ist.dt.hour.between(0,3)
# Refund GMV is negative adjustment stored in refund_gmv
s['refund_abs']=s['refund_gmv'].abs()
print('1 delivered',len(df))
print('launch delivered',len(s),'night',s.night.sum(),'day',(~s.night).sum())
print('2 net gmv', (s.groupby('city').apply(lambda x:x.gmv.sum()+x.refund_gmv.sum(),include_groups=False)).sort_values(ascending=False).to_dict())
print('3 night share',s.night.mean()*100)
print('4 AOV',s.groupby('night').gmv.mean().to_dict())
print('5 ontime',s.groupby('night').apply(lambda x:(x.delivered_minutes<=x.promised_minutes).mean()*100,include_groups=False).to_dict())
print('6 CM',s.groupby('night').contribution_margin.mean().to_dict())
print('7 city night CM',s[s.night].groupby('city').contribution_margin.mean().sort_values().to_dict())
nightcust=s[s.night].groupby('customer_id').size()
print('8 repeat',int((nightcust>=2).sum()),len(nightcust), (nightcust>=2).mean()*100)
print('9 refunds',s.groupby('night').apply(lambda x:x.refund_abs.sum()/x.gmv.sum()*100,include_groups=False).to_dict(), 'refund abs totals',s.groupby('night').refund_abs.sum().to_dict())
print('10 dup',3702,'exact',1133)
print('11 utc',int(pd.read_csv('../zippto_v11_raw/orders.csv').created_at.str.endswith('Z').sum()))
# experiment: night orders per assigned user, assignment denominators include zero order users
ass=pd.read_csv('experiment_assignment.csv')
ass['assigned_at']=pd.to_datetime(ass.assigned_at,utc=True).dt.tz_convert('Asia/Kolkata')
# Filter to orders at/after assignment and launch, join assignments; use all assignment users denominator
exp=s[s.night].merge(ass[['customer_id','experiment_group','assigned_at']],on='customer_id',how='inner')
exp=exp[exp.dt_ist>=exp.assigned_at]
counts=exp.groupby('experiment_group').size()
users=ass.groupby('experiment_group').customer_id.nunique()
means=(counts/users).to_dict()
print('12 counts',counts.to_dict(),'users',users.to_dict(),'means',means,'lift', (means['free_delivery']/means['control']-1)*100)
print('group night orders dates', exp.dt_ist.min(), exp.dt_ist.max())
print('assignment groups',users.to_dict(), 'assigned at range',ass.assigned_at.min(),ass.assigned_at.max())
