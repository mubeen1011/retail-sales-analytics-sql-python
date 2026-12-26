"""Generate reproducible synthetic sales transactions. No company or customer data."""
import csv, random, datetime as dt
from pathlib import Path
ROOT=Path(__file__).parent
rng=random.Random(26)
regions=['North','South','East','West']; channels=['Online','Store']
catalog=[('Electronics','Headphones',89,48),('Electronics','Keyboard',59,28),('Home','Lamp',45,19),('Home','Storage set',32,12),('Sports','Yoga mat',29,11),('Sports','Resistance bands',22,8)]
rows=[]
for i in range(1200):
    day=dt.date(2026,1,1)+dt.timedelta(days=rng.randrange(365))
    cat,product,price,cost=rng.choice(catalog)
    qty=rng.randint(1,5); discount=rng.choice([0,5,10,15,20])
    status='returned' if rng.random()<.07 else 'completed'
    rows.append([f'O{i+1:05}',day.isoformat(),rng.choice(regions),rng.choice(channels),cat,product,qty,price,cost,discount,status])
# deliberately duplicate rows and add 3 malformed records (invalid quantity, discount, date)
dirty=rows+rows[:15]+[
 ['BAD001','2026-03-05','North','Online','Home','Lamp',-2,45,19,10,'completed'],
 ['BAD002','2026-04-04','West','Store','Sports','Yoga mat',1,29,11,101,'completed'],
 ['BAD003','not-a-date','East','Online','Home','Lamp',1,45,19,0,'completed']]
rng.shuffle(dirty)
with (ROOT/'data'/'sales_raw.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['order_id','order_date','region','channel','category','product','quantity','unit_price','unit_cost','discount_pct','status']);w.writerows(dirty)
print('Wrote',len(dirty),'synthetic source records.')
