import streamlit as st
from compiler import analyze

SAMPLE = '''int n;
int i = 1;
int s = 0;
read n;
while (i <= n) {
    s = s + i;
    i = i + 1;
}
if (s > 10) { print "big"; } else { print s; }
'''

st.set_page_config(page_title="Nour Compiler", layout="wide")
st.title("Nour Mini-Language Analyzer")
code = st.text_area("Source code", SAMPLE, height=300)

if st.button("Analyze", type="primary"):
    r = analyze(code)
    errors = r["lexical"] + r["syntax"] + r["semantic"]
    tokens_tab, results_tab, errors_tab = st.tabs(["Tokens", "Results", f"Errors ({len(errors)})"])
    with tokens_tab:
        st.dataframe([t._asdict() for t in r["tokens"]], use_container_width=True)
    with results_tab:
        blocked = bool(r["lexical"] or r["syntax"])
        st.write("Syntax analysis:", "❌ failed" if r["syntax"] else "⚠️ lexical errors found" if r["lexical"] else "✅ correct")
        st.write("Semantic analysis:", "⏸️ not run" if blocked else "❌ failed" if r["semantic"] else "✅ correct")
        if r["symbols"]:
            st.table(r["symbols"])
    with errors_tab:
        for e in errors:
            st.error(f"{e.phase} error, line {e.line}, column {e.col}: {e.message}")
        if not errors:
            st.success("No errors")
