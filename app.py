import os
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, "cleaned_telco_customer_churn.csv"))
df["ChurnLabel"] = df["Churn"].astype(str).replace({"1":"Yes","0":"No"})
if set(df["ChurnLabel"].unique()) <= {"0", "1"}:
    df["ChurnLabel"] = df["ChurnLabel"].map({"0":"No","1":"Yes"})

app = Dash(__name__, title="Telecom Customer Churn Explorer")
server = app.server

NAVY = "#142641"
TEAL = "#009196"
PALE = "#f1f6fa"

def churn_rate(frame):
    if len(frame) == 0:
        return 0
    return (frame["ChurnLabel"] == "Yes").mean() * 100

def kpi(label, value):
    return html.Div([
        html.Div(label, style={"fontSize":"13px","color":"#647180"}),
        html.Div(value, style={"fontSize":"28px","fontWeight":"700","color":TEAL})
    ], style={"background":"white","padding":"18px","borderRadius":"12px","flex":"1","boxShadow":"0 1px 5px #dbe3eb"})

app.layout = html.Div([
    html.Div([
        html.H1("Telecom Customer Churn Explorer", style={"marginBottom":"4px"}),
        html.P("Explore customer churn patterns in the IBM Telco Customer Churn dataset.")
    ], style={"background":NAVY,"color":"white","padding":"24px 30px"}),
    html.Div([
        html.Label("Contract type"),
        dcc.Dropdown(id="contract", options=[{"label":x,"value":x} for x in sorted(df["Contract"].dropna().unique())],
                     value=sorted(df["Contract"].dropna().unique()), multi=True, clearable=False),
        html.Label("Payment method", style={"marginTop":"14px","display":"block"}),
        dcc.Dropdown(id="payment", options=[{"label":x,"value":x} for x in sorted(df["PaymentMethod"].dropna().unique())],
                     value=sorted(df["PaymentMethod"].dropna().unique()), multi=True, clearable=False),
        html.Label("Internet service", style={"marginTop":"14px","display":"block"}),
        dcc.Dropdown(id="internet", options=[{"label":x,"value":x} for x in sorted(df["InternetService"].dropna().unique())],
                     value=sorted(df["InternetService"].dropna().unique()), multi=True, clearable=False),
    ], style={"background":"white","padding":"20px","margin":"20px 24px","borderRadius":"12px"}),
    html.Div(id="kpis", style={"display":"flex","gap":"14px","margin":"20px 24px"}),
    html.Div([
        html.Div(dcc.Graph(id="contract-chart"), style={"background":"white","padding":"12px","borderRadius":"12px","flex":"1","minWidth":"360px"}),
        html.Div(dcc.Graph(id="payment-chart"), style={"background":"white","padding":"12px","borderRadius":"12px","flex":"1","minWidth":"360px"})
    ], style={"display":"flex","flexWrap":"wrap","gap":"16px","margin":"20px 24px"}),
    html.Div([
        html.Div(dcc.Graph(id="tenure-chart"), style={"background":"white","padding":"12px","borderRadius":"12px","flex":"1","minWidth":"360px"}),
        html.Div(dcc.Graph(id="charges-chart"), style={"background":"white","padding":"12px","borderRadius":"12px","flex":"1","minWidth":"360px"})
    ], style={"display":"flex","flexWrap":"wrap","gap":"16px","margin":"20px 24px"}),
    html.P("Descriptive analysis only. Observed associations do not establish causes or predict an individual customer's behaviour.",
           style={"margin":"24px","color":"#647180","fontSize":"13px"})
], style={"fontFamily":"Arial, sans-serif","background":"#f5f7fa","minHeight":"100vh","color":NAVY})

@app.callback(
    Output("kpis","children"),
    Output("contract-chart","figure"),
    Output("payment-chart","figure"),
    Output("tenure-chart","figure"),
    Output("charges-chart","figure"),
    Input("contract","value"), Input("payment","value"), Input("internet","value")
)
def update(contract, payment, internet):
    sel = df[df["Contract"].isin(contract) & df["PaymentMethod"].isin(payment) & df["InternetService"].isin(internet)]
    rate = churn_rate(sel)
    churned = sel[sel["ChurnLabel"] == "Yes"]
    retained = sel[sel["ChurnLabel"] == "No"]
    kpis = [
        kpi("Customers in filtered view", f"{len(sel):,}"),
        kpi("Churn rate", f"{rate:.2f}%"),
        kpi("Churned customers", f"{len(churned):,}"),
        kpi("Avg. tenure of churned", f"{churned['tenure'].mean():.1f} mo" if len(churned) else "N/A")
    ]
    by_contract = sel.groupby("Contract", as_index=False).agg(churn=("ChurnLabel", lambda x:(x=="Yes").mean()*100))
    fig1 = px.bar(by_contract, x="Contract", y="churn", title="Churn rate by contract type", labels={"churn":"Churn rate (%)","Contract":"Contract"}, color_discrete_sequence=[TEAL])
    by_payment = sel.groupby("PaymentMethod", as_index=False).agg(churn=("ChurnLabel", lambda x:(x=="Yes").mean()*100))
    fig2 = px.bar(by_payment, x="churn", y="PaymentMethod", orientation="h", title="Churn rate by payment method", labels={"churn":"Churn rate (%)","PaymentMethod":"Payment method"}, color_discrete_sequence=[TEAL])
    tenure = sel.groupby("ChurnLabel", as_index=False).agg(avg_tenure=("tenure","mean"))
    fig3 = px.bar(tenure, x="ChurnLabel", y="avg_tenure", title="Average tenure by churn status", labels={"avg_tenure":"Average tenure (months)","ChurnLabel":"Churn"}, color_discrete_sequence=[TEAL])
    charges = sel.groupby("ChurnLabel", as_index=False).agg(avg_charges=("MonthlyCharges","mean"))
    fig4 = px.bar(charges, x="ChurnLabel", y="avg_charges", title="Average monthly charges by churn status", labels={"avg_charges":"Average monthly charges ($)","ChurnLabel":"Churn"}, color_discrete_sequence=[TEAL])
    for fig in (fig1,fig2,fig3,fig4):
        fig.update_layout(template="plotly_white", margin=dict(l=30,r=20,t=60,b=35))
    return kpis, fig1, fig2, fig3, fig4

if __name__ == "__main__":
    app.run(debug=True)
