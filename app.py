import streamlit as st

@st.cache_resource(show_spinner="Cleaning data...")
def load():
    from run import con, results
    return con, {q: d for q, (s, d) in results.items()}

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
con, T = load()
st.title("Zippto Night Owl")
st.caption("Cleaned delivered orders. Since launch = 28 Sep to 22 Nov 2026. Night = 00:00-04:00 IST.")

ALL = ["Bengaluru", "Gurugram", "Hyderabad", "Mumbai"]
cities = st.sidebar.multiselect("City", ALL, default=ALL) or ALL
w = "city IN (" + ",".join(f"'{c}'" for c in cities) + ")"
cur = con.cursor()
q = lambda s: cur.execute(s).df()

m = q(f"""SELECT period, count(*) n, avg(gmv) aov, sum(gmv-refund) net_gmv,
 100*avg((delivered_minutes<=promised_minutes)::INT) on_time, 100*sum(refund)/sum(gmv) refund_rate,
 sum(revenue-rider_cost-packaging) margin FROM econ WHERE since_launch AND {w} GROUP BY 1 ORDER BY 1""")
cost = q(f"SELECT sum(cost) c FROM night_store_cost WHERE {w}").c[0]
m["cm_per_order"] = (m.margin - (m.period == "night") * cost) / m.n
night = m.set_index("period").loc["night"]
repeat = q(f"""SELECT 100*avg((n>=2)::INT) r FROM (SELECT customer_id, count(*) n FROM orders
 WHERE since_launch AND period='night' AND {w} GROUP BY 1)""").r[0]

a, b, c, d = st.columns(4)
a.metric("Delivered orders (16 weeks)", f"{q(f'SELECT count(*) n FROM orders WHERE {w}').n[0]:,}")
b.metric("Night share", f"{100*night.n/m.n.sum():.2f}%")
c.metric("Night margin per order", f"Rs {night.cm_per_order:.2f}")
d.metric("Night repeat rate", f"{repeat:.2f}%")

def chart(col, title, df, x, y):
    col.subheader(title)
    col.bar_chart(df, x=x, y=y)

l, r = st.columns(2)
chart(l, "Net GMV by city (Rs)", T["Q2"][T["Q2"].city.isin(cities)], "city", "net_gmv")
chart(r, "Contribution per night order (Rs)", T["Q7"][T["Q7"].city.isin(cities)], "city", "cm_per_night_order")
chart(l, "Contribution per order (Rs)", m, "period", "cm_per_order")
chart(r, "Average order value (Rs)", m, "period", "aov")
chart(l, "On-time %", m, "period", "on_time")
chart(r, "Refund rate %", m, "period", "refund_rate")
chart(l, "Night orders per assigned user (all cities)", T["Q12"], "grp", "per_user")
