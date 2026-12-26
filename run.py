import duckdb, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
con = duckdb.connect()
con.execute(open('sql/clean.sql').read())
parts = re.split(r'^-- (Q\d+)\n', open('sql/questions.sql').read(), flags=re.M)[1:]
results = {q: (sql.strip(), con.execute(sql).df()) for q, sql in zip(parts[::2], parts[1::2])}
if __name__ == '__main__':
    for q, (_, df) in results.items(): print(q, '\n', df.to_string(index=False), '\n')
