import csv
import sqlite3
from collections import Counter
from itertools import groupby
from statistics import mean
from pathlib import Path

ROOT = Path(__file__).resolve().parent
class DataQualityError(Exception):
    pass

# One record per order; price is the complete order value in rupees.
RAW = [
 (1,'Asha','Electronics',1200,'2026-01','South','Chennai'),
 (2,'Ravi','Grocery',400,'2026-01','South','Madurai'),
 (3,'Asha','Grocery',600,'2026-02','South','Chennai'),
 (4,'Meera','Clothing',800,'2026-02','West','Pune'),
 (5,'Ravi','Electronics',1500,'2026-02','South','Madurai'),
 (6,'Dev','Clothing',300,'2026-03','West','Mumbai'),
 (7,'Meera','Grocery',None,'2026-03','West','Pune'),
 (8,'Dev','Grocery',500,'2026-03','West','Mumbai'),
]

def clean(rows):
    for row in rows:
        try:
            if row[3] is None:
                raise DataQualityError(f'Order {row[0]}: missing price')
            yield row
        except DataQualityError as exc:
            print(exc)

def grouped_sum(rows, index):
    key = lambda r: r[index]
    return [(k, sum(r[3] for r in g)) for k,g in groupby(sorted(rows,key=key),key)]

def revenue_per_category(rows):
    return grouped_sum(rows,2)

def top_customers(rows,n=3):
    return sorted(grouped_sum(rows,1),key=lambda x:(-x[1],x[0]))[:n]

def partition_orders(rows,threshold=1000):
    return [(label, sum(1 for r in rows if (r[3]>=threshold)==high))
            for label,high in [('High',True),('Low',False)]]

def monthly_sales(rows):
    return grouped_sum(rows,4)

def repeat_customers(rows):
    return sorted((k,v) for k,v in Counter(r[1] for r in rows).items() if v>1)

def average_basket(rows):
    return [('Average',round(mean(r[3] for r in rows),2))] if rows else []

def regional_counts(rows):
    nested = {region:{city:sum(1 for r in rows if r[5]==region and r[6]==city)
                      for city in sorted({r[6] for r in rows if r[5]==region})}
              for region in sorted({r[5] for r in rows})}
    return [(region,city,count) for region,cities in nested.items() for city,count in cities.items()]

QUERIES = {
 'Revenue per category': 'SELECT category,SUM(price) FROM sales WHERE price IS NOT NULL GROUP BY category ORDER BY category',
 'Top 3 customers': 'SELECT customer,SUM(price) AS revenue FROM sales WHERE price IS NOT NULL GROUP BY customer ORDER BY revenue DESC,customer LIMIT 3',
 'High/low orders': "SELECT 'High',COUNT(*) FROM sales WHERE price>=1000 UNION ALL SELECT 'Low',COUNT(*) FROM sales WHERE price<1000",
 'Monthly sales': 'SELECT month,SUM(price) FROM sales WHERE price IS NOT NULL GROUP BY month ORDER BY month',
 'Repeat customers': 'SELECT customer,COUNT(*) FROM sales WHERE price IS NOT NULL GROUP BY customer HAVING COUNT(*)>1 ORDER BY customer',
 'Average basket': "SELECT 'Average',ROUND(AVG(CAST(price AS FLOAT)),2) FROM sales WHERE price IS NOT NULL HAVING COUNT(*)>0",
 'Region/city counts': 'SELECT region,city,COUNT(*) FROM sales WHERE price IS NOT NULL GROUP BY region,city ORDER BY region,city'
}

def main():
    rows=list(clean(RAW))
    results=dict(zip(QUERIES,[revenue_per_category(rows),top_customers(rows),partition_orders(rows),monthly_sales(rows),repeat_customers(rows),average_basket(rows),regional_counts(rows)]))
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE TABLE sales(id INT,customer TEXT,category TEXT,price INT,month TEXT,region TEXT,city TEXT)')
        db.executemany('INSERT INTO sales VALUES (?,?,?,?,?,?,?)',RAW)
        with (ROOT/'results.csv').open('w',newline='',encoding='utf-8') as f:
            writer=csv.writer(f)
            writer.writerow(['Metric','Python result','SQL result (SQLite)','Status','Difference explanation'])
            for metric,query in QUERIES.items():
                sql=db.execute(query).fetchall()
                py=results[metric]
                writer.writerow([metric,py,sql,'MATCH' if py==sql else 'DIFFERENT','None' if py==sql else 'Investigate ordering, filters or rounding'])
                print(metric,py,sql,py==sql)
    # SQL Server equivalents (run against the same schema and data).
    with (ROOT/'sql_server_queries.sql').open('w',encoding='utf-8') as f:
        f.write('CREATE TABLE sales(id INT, customer VARCHAR(50), category VARCHAR(50), price INT NULL, month VARCHAR(7), region VARCHAR(50), city VARCHAR(50));\n')
        for row in RAW:
            values=', '.join('NULL' if x is None else str(x) if isinstance(x,int) else "'"+x.replace("'","''")+"'" for x in row)
            f.write(f'INSERT INTO sales VALUES ({values});\n')
        for metric,query in QUERIES.items():
            if metric=='Top 3 customers':
                query=query.replace('SELECT customer','SELECT TOP (3) customer').replace(' LIMIT 3','')
            if metric=='High/low orders':
                query="SELECT label, n FROM (SELECT 'High' AS label, COUNT(*) AS n FROM sales WHERE price>=1000 UNION ALL SELECT 'Low',COUNT(*) FROM sales WHERE price<1000) AS p ORDER BY label"
            f.write(f'\n-- {metric}\n{query};\n')

if __name__=='__main__':
    main()
