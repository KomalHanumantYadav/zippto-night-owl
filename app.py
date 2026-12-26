import streamlit as st

@st.cache_resource(show_spinner="Cleaning data...")
def load():
    from run import results
    return {q: d for q, (s, d) in results.items()}

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
T = load()
st.title("Zippto Night Owl")
st.caption("Cleaned delivered orders. Since launch = 28 Sep to 22 Nov 2026. Night = 00:00-04:00 IST.")
a, b, c, d = st.columns(4)
a.metric("Delivered orders (16 weeks)", f"{T['Q1'].iloc[0,0]:,}")
b.metric("Night share", f"{T['Q3'].iloc[0,0]}%")
c.metric("Night repeat rate", f"{T['Q8'].repeat_pct[0]}%")
d.metric("Free-delivery order lift", f"{T['Q12'].lift_pct[1]}%")

def chart(col, title, q, x, y):
    col.subheader(title)
    col.bar_chart(T[q], x=x, y=y)

l, r = st.columns(2)
chart(l, "Net GMV by city (Rs)", "Q2", "city", "net_gmv")
chart(r, "Contribution per night order (Rs)", "Q7", "city", "cm_per_night_order")
chart(l, "Contribution per order (Rs)", "Q6", "period", "cm_per_order")
chart(r, "Average order value (Rs)", "Q4", "period", "aov")
chart(l, "On-time %", "Q5", "period", "on_time_pct")
chart(r, "Refund rate %", "Q9", "period", "refund_rate_pct")
chart(l, "Night orders per assigned user", "Q12", "grp", "per_user")
