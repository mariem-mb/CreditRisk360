import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="CREDITRISK 360", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

# ---------- Design ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background: radial-gradient(circle at 85% 0%, #132d4b 0%, #091626 36%, #07111e 75%); color:#edf5ff;}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#0d1d31,#081321); border-right:1px solid #1b3552;}
h1,h2,h3 {font-family:'Manrope',sans-serif; color:#f4f8ff;}
p, label, span {color:#d5e2f1;}
.block-container {padding-top:2rem; padding-bottom:3rem; max-width:1450px;}
div[data-testid="stMetric"] {background:linear-gradient(145deg,#122943,#0e2035); border:1px solid #244461; padding:17px 19px; border-radius:16px; box-shadow:0 8px 25px #02091466;}
div[data-testid="stMetricLabel"] p {color:#91aac4!important; font-size:0.83rem;}
div[data-testid="stMetricValue"] {color:#f2f8ff!important; font-family:'Manrope';}
.stButton>button, .stDownloadButton>button {background:linear-gradient(100deg,#147eaa,#18b6b0); color:white; border:0; border-radius:10px; font-weight:700; padding:.55rem 1rem;}
.stButton>button:hover, .stDownloadButton>button:hover {background:linear-gradient(100deg,#1595c8,#22c9bd); color:white;}
div[data-testid="stForm"] {background:#10243a88; border:1px solid #244461; padding:18px; border-radius:16px;}
div[data-testid="stDataFrame"] {border:1px solid #244461; border-radius:12px; overflow:hidden;}
hr {border-color:#24415c;}
.cr-eyebrow {color:#43d5d0; font-size:.76rem; font-weight:800; letter-spacing:.16em; text-transform:uppercase;}
.cr-title {font-family:'Manrope';font-size:2.15rem;font-weight:800;letter-spacing:-.04em;margin:.15rem 0 .2rem;}
.cr-sub {color:#9db4cb;font-size:.98rem;margin-bottom:1.2rem;}
.cr-card {background:linear-gradient(145deg,#122943dd,#0d1e31dd);border:1px solid #244461;border-radius:17px;padding:19px 21px;height:100%;}
.cr-small {font-size:.78rem;color:#91aac4;text-transform:uppercase;letter-spacing:.08em;font-weight:700;}
.cr-big {font-family:'Manrope';font-size:1.55rem;font-weight:800;color:#f3f8ff;margin-top:.3rem;}
.cr-note {background:#102a40;border-left:3px solid #24b8b6;padding:12px 15px;border-radius:8px;color:#c8d9e9;}
</style>
""", unsafe_allow_html=True)

# ---------- Data & calculations ----------
def demo_data():
    return pd.DataFrame([
        {"Entreprise":"BIAT Services","Secteur":"Services financiers","EAD (DT)":850000,"Rating":"A","PoD (%)":2.0,"LGD (%)":45.0},
        {"Entreprise":"Carthage Industrie","Secteur":"Industrie","EAD (DT)":620000,"Rating":"BBB","PoD (%)":4.5,"LGD (%)":55.0},
        {"Entreprise":"Medina Distribution","Secteur":"Commerce","EAD (DT)":410000,"Rating":"BB","PoD (%)":8.0,"LGD (%)":60.0},
        {"Entreprise":"Green Agro","Secteur":"Agroalimentaire","EAD (DT)":530000,"Rating":"A","PoD (%)":2.8,"LGD (%)":40.0},
        {"Entreprise":"Atlas Construction","Secteur":"BTP","EAD (DT)":760000,"Rating":"B","PoD (%)":13.0,"LGD (%)":65.0},
        {"Entreprise":"Nova Textile","Secteur":"Industrie","EAD (DT)":290000,"Rating":"BB","PoD (%)":7.0,"LGD (%)":58.0},
    ])

RATING_POD = {"AAA":0.05,"AA":0.15,"A":0.50,"BBB":2.00,"BB":5.00,"B":12.00,"CCC":25.00,"CC":45.00,"C":70.00,"D":100.00}

def fmt_money(x):
    return f"{x:,.0f} DT".replace(",", " ")

def score_company(revenue, net_income, equity, assets, debt, financial_expenses, cash):
    # Score pédagogique, pondérations explicites et non réglementaires.
    ratios = {
        "Marge nette (%)": (net_income / revenue * 100) if revenue > 0 else 0,
        "ROA (%)": (net_income / assets * 100) if assets > 0 else 0,
        "ROE (%)": (net_income / equity * 100) if equity > 0 else 0,
        "Endettement (%)": (debt / assets * 100) if assets > 0 else 100,
        "Couverture des intérêts (x)": (net_income + financial_expenses) / financial_expenses if financial_expenses > 0 else 0,
        "Trésorerie / dette (%)": (cash / debt * 100) if debt > 0 else 100,
    }
    points = 0
    points += 20 if ratios["Marge nette (%)"] >= 10 else 15 if ratios["Marge nette (%)"] >= 5 else 8 if ratios["Marge nette (%)"] >= 0 else 0
    points += 20 if ratios["ROA (%)"] >= 8 else 15 if ratios["ROA (%)"] >= 4 else 8 if ratios["ROA (%)"] >= 0 else 0
    points += 15 if ratios["ROE (%)"] >= 15 else 10 if ratios["ROE (%)"] >= 8 else 5 if ratios["ROE (%)"] >= 0 else 0
    points += 20 if ratios["Endettement (%)"] <= 30 else 15 if ratios["Endettement (%)"] <= 50 else 7 if ratios["Endettement (%)"] <= 70 else 0
    points += 15 if ratios["Couverture des intérêts (x)"] >= 5 else 10 if ratios["Couverture des intérêts (x)"] >= 2 else 4 if ratios["Couverture des intérêts (x)"] >= 1 else 0
    points += 10 if ratios["Trésorerie / dette (%)"] >= 30 else 7 if ratios["Trésorerie / dette (%)"] >= 15 else 3 if ratios["Trésorerie / dette (%)"] >= 5 else 0
    if points >= 90: rating="AAA"
    elif points >= 82: rating="AA"
    elif points >= 72: rating="A"
    elif points >= 60: rating="BBB"
    elif points >= 48: rating="BB"
    elif points >= 35: rating="B"
    elif points >= 22: rating="CCC"
    else: rating="CC"
    pod = RATING_POD[rating]
    return points, rating, pod, ratios

def ecl(ead, pod_pct, lgd_pct):
    return ead * (pod_pct/100) * (lgd_pct/100)

def style_fig(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#d9e8f7", family="DM Sans"),
        margin=dict(l=15,r=15,t=45,b=15),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(gridcolor="#203b55", zerolinecolor="#203b55"),
        yaxis=dict(gridcolor="#203b55", zerolinecolor="#203b55"),
    )
    return fig

def header(kicker, title, subtitle):
    st.markdown(f'<div class="cr-eyebrow">{kicker}</div><div class="cr-title">{title}</div><div class="cr-sub">{subtitle}</div>', unsafe_allow_html=True)

def make_pdf(df, summary):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        buff=BytesIO()
        doc=SimpleDocTemplate(buff,pagesize=A4,rightMargin=1.5*cm,leftMargin=1.5*cm,topMargin=1.5*cm,bottomMargin=1.5*cm)
        styles=getSampleStyleSheet()
        title=ParagraphStyle("title",parent=styles["Title"],textColor=colors.HexColor("#12304a"),fontSize=21,spaceAfter=8)
        story=[Paragraph("CREDITRISK 360",title),Paragraph("Rapport de pilotage du risque de crédit",styles["Heading2"]),Paragraph(datetime.now().strftime("Généré le %d/%m/%Y à %H:%M"),styles["Normal"]),Spacer(1,14)]
        data=[["Indicateur","Valeur"]]+[[k,str(v)] for k,v in summary.items()]
        t=Table(data,colWidths=[8*cm,8*cm])
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#12304a")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#b9c8d6")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#edf4f8")]),("PADDING",(0,0),(-1,-1),7)]))
        story += [t,Spacer(1,18),Paragraph("Détail du portefeuille",styles["Heading2"])]
        cols=["Entreprise","Secteur","EAD (DT)","Rating","PoD (%)","LGD (%)","ECL (DT)"]
        d=[cols]+[[str(r[c]) for c in cols] for _,r in df.iterrows()]
        td=Table(d,repeatRows=1)
        td.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#167e9e")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#c5d2dc")),("FONTSIZE",(0,0),(-1,-1),7),("PADDING",(0,0),(-1,-1),5)]))
        story.append(td)
        story.append(Spacer(1,14))
        story.append(Paragraph("Note : les scores, ratings et probabilités de défaut de cette application sont pédagogiques. Ils ne constituent pas une notation bancaire officielle ni une recommandation de crédit.",styles["Italic"]))
        doc.build(story)
        buff.seek(0)
        return buff.getvalue()
    except Exception as ex:
        st.error(f"Erreur lors de la génération du PDF : {ex}")
        return None

if "portfolio" not in st.session_state:
    st.session_state.portfolio = demo_data()
if "use_demo" not in st.session_state:
    st.session_state.use_demo = True

# Sidebar
with st.sidebar:
    st.markdown('<div style="padding:8px 4px 20px 4px"><div style="font-size:2rem;color:#42d4d0;font-weight:800">◈ CR360</div><div style="font-size:.72rem;letter-spacing:.18em;color:#91aac4">CREDIT RISK INTELLIGENCE</div></div>', unsafe_allow_html=True)
    page=st.radio("NAVIGATION",["Vue d'ensemble","Scoring & Rating","Calculateur ECL","Portefeuille","Stress Testing","Credit Risk Insights"],label_visibility="visible")
    st.markdown("---")
    st.markdown('<div class="cr-small">ENVIRONNEMENT</div>',unsafe_allow_html=True)
    st.caption("Mode pédagogique • Données locales")
    if st.button("↻ Réinitialiser les données"):
        st.session_state.portfolio=demo_data()
        st.rerun()
    st.markdown("---")
    st.caption("CREDITRISK 360 · Version 1.0")

df=st.session_state.portfolio.copy()
df["ECL (DT)"]=df.apply(lambda r:ecl(r["EAD (DT)"],r["PoD (%)"],r["LGD (%)"]),axis=1)
total_ead=float(df["EAD (DT)"].sum()) if len(df) else 0
total_ecl=float(df["ECL (DT)"].sum()) if len(df) else 0
high_risk=int((df["PoD (%)"]>=10).sum()) if len(df) else 0
avg_pod=float(df["PoD (%)"].mean()) if len(df) else 0
sector_exposure=df.groupby("Secteur")["EAD (DT)"].sum().sort_values(ascending=False) if len(df) else pd.Series(dtype=float)
top_sector=sector_exposure.index[0] if len(sector_exposure) else "—"

# ---------- Pages ----------
if page=="Vue d'ensemble":
    header("CREDIT INTELLIGENCE PLATFORM","Vue d'ensemble","Une lecture claire de l'exposition, des pertes attendues et des concentrations du portefeuille.")
    a,b,c,d=st.columns(4)
    a.metric("Exposition totale",fmt_money(total_ead),f"{len(df)} emprunteurs")
    b.metric("Perte attendue (ECL)",fmt_money(total_ecl),f"{(total_ecl/total_ead*100 if total_ead else 0):.2f}% de l'exposition")
    c.metric("Emprunteurs à risque élevé",str(high_risk),"PoD ≥ 10%")
    d.metric("Secteur le plus exposé",top_sector)
    st.markdown("### Lecture du portefeuille")
    left,right=st.columns([1.15,1])
    with left:
        if len(df):
            fig=px.bar(df.sort_values("ECL (DT)",ascending=True),x="ECL (DT)",y="Entreprise",orientation="h",color="PoD (%)",color_continuous_scale=["#1bc6b4","#f0b44d","#ef6262"],title="Contribution à l'ECL par emprunteur")
            st.plotly_chart(style_fig(fig),use_container_width=True)
        else: st.info("Ajoutez des emprunteurs dans le module Portefeuille.")
    with right:
        if len(df):
            sec=df.groupby("Secteur",as_index=False)["EAD (DT)"].sum()
            fig=px.pie(sec,values="EAD (DT)",names="Secteur",hole=.64,title="Répartition de l'exposition par secteur")
            st.plotly_chart(style_fig(fig),use_container_width=True)
    st.markdown("### Emprunteurs à surveiller")
    if len(df):
        watch=df.sort_values("PoD (%)",ascending=False).head(4)[["Entreprise","Secteur","Rating","PoD (%)","EAD (DT)","ECL (DT)"]]
        st.dataframe(watch,hide_index=True,use_container_width=True)
    st.markdown('<div class="cr-note">Les indicateurs affichés sont calculés à partir des données du portefeuille. Les données initiales sont fictives et servent uniquement à la démonstration.</div>',unsafe_allow_html=True)

elif page=="Scoring & Rating":
    header("BORROWER ANALYTICS","Scoring & Rating","Évaluez la qualité financière d'un emprunteur à partir de ses principaux agrégats comptables.")
    with st.form("scoring_form"):
        st.markdown("#### Informations financières (DT)")
        c1,c2,c3=st.columns(3)
        revenue=c1.number_input("Chiffre d'affaires",min_value=0.0,value=5000000.0,step=100000.0)
        net_income=c2.number_input("Résultat net",value=450000.0,step=50000.0)
        equity=c3.number_input("Capitaux propres",min_value=0.0,value=2500000.0,step=100000.0)
        c4,c5,c6=st.columns(3)
        assets=c4.number_input("Total des actifs",min_value=0.0,value=6000000.0,step=100000.0)
        debt=c5.number_input("Dettes financières",min_value=0.0,value=1800000.0,step=100000.0)
        expenses=c6.number_input("Charges financières",min_value=0.0,value=120000.0,step=10000.0)
        cash=st.number_input("Trésorerie disponible",min_value=0.0,value=650000.0,step=50000.0)
        submitted=st.form_submit_button("Lancer l'analyse financière",use_container_width=True)
    if submitted:
        score,rating,pod,ratios=score_company(revenue,net_income,equity,assets,debt,expenses,cash)
        st.session_state.scoring_result={"score":score,"rating":rating,"pod":pod,"ratios":ratios}
    if "scoring_result" in st.session_state:
        res=st.session_state.scoring_result
        st.markdown("---")
        x1,x2,x3=st.columns(3)
        x1.metric("Score pédagogique",f'{res["score"]}/100')
        x2.metric("Classe de rating",res["rating"])
        x3.metric("PoD indicative",f'{res["pod"]:.2f}%')
        st.progress(res["score"]/100)
        r=pd.DataFrame({"Ratio":list(res["ratios"].keys()),"Valeur":list(res["ratios"].values())})
        l,rcol=st.columns([1,1])
        with l:
            st.markdown("#### Ratios calculés")
            st.dataframe(r.style.format({"Valeur":"{:.2f}"}),hide_index=True,use_container_width=True)
        with rcol:
            labels=["Marge nette","ROA","ROE","Solidité dette","Couverture intérêts","Trésorerie"]
            vals=[max(0,min(100,res["ratios"]["Marge nette (%)"]*5)),max(0,min(100,res["ratios"]["ROA (%)"]*10)),max(0,min(100,res["ratios"]["ROE (%)"]*4)),max(0,100-res["ratios"]["Endettement (%)"]),max(0,min(100,res["ratios"]["Couverture des intérêts (x)"]*15)),max(0,min(100,res["ratios"]["Trésorerie / dette (%)"]*2))]
            fig=go.Figure(go.Scatterpolar(r=vals,theta=labels,fill="toself",line_color="#24c4bd",fillcolor="rgba(36,196,189,.22)"))
            fig.update_layout(title="Profil financier relatif",polar=dict(bgcolor="rgba(0,0,0,0)",radialaxis=dict(visible=True,range=[0,100],gridcolor="#29445e")),showlegend=False)
            st.plotly_chart(style_fig(fig),use_container_width=True)
        if res["score"]>=72: st.success("Profil financier globalement solide selon le barème pédagogique.")
        elif res["score"]>=48: st.warning("Profil intermédiaire : certains indicateurs nécessitent une surveillance.")
        else: st.error("Profil fragile selon le barème pédagogique : analyse approfondie recommandée.")
    st.markdown('<div class="cr-note">Méthode pédagogique : score pondéré sur six indicateurs. Les seuils de rating et les PoD associées sont des hypothèses illustratives, non des paramètres officiels d’agence ou de banque.</div>',unsafe_allow_html=True)

elif page=="Calculateur ECL":
    header("EXPECTED CREDIT LOSS","Calculateur ECL","Mesurez la perte de crédit attendue et observez la sensibilité aux paramètres du risque.")
    c1,c2,c3=st.columns(3)
    with c1: ead=st.number_input("EAD — Exposition au défaut (DT)",min_value=0.0,value=100000.0,step=10000.0)
    with c2: pod=st.slider("PoD — Probabilité de défaut (%)",0.0,100.0,5.0,.5)
    with c3: lgd=st.slider("LGD — Perte en cas de défaut (%)",0.0,100.0,60.0,.5)
    loss=ecl(ead,pod,lgd)
    st.markdown("---")
    m1,m2,m3=st.columns(3)
    m1.metric("Perte attendue",fmt_money(loss))
    m2.metric("Taux de perte attendu",f"{pod*lgd/100:.2f}%")
    m3.metric("Exposition après recouvrement",fmt_money(ead-loss))
    fig=go.Figure(go.Indicator(mode="gauge+number",value=loss/max(ead,1)*100,title={"text":"ECL / EAD (%)"},number={"suffix":"%"},gauge={"axis":{"range":[0,100]},"bar":{"color":"#27c4bd"},"steps":[{"range":[0,5],"color":"#143b46"},{"range":[5,15],"color":"#554522"},{"range":[15,100],"color":"#552d38"}]}))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",font={"color":"#e8f2fb"},height=300)
    st.plotly_chart(fig,use_container_width=True)
    st.markdown("#### Analyse de sensibilité")
    scenario=pd.DataFrame({"Scénario":["Base","PoD +20%","LGD +20%","EAD +20%","Stress combiné"],"ECL":[loss,ecl(ead,min(pod*1.2,100),lgd),ecl(ead,pod,min(lgd*1.2,100)),ecl(ead*1.2,pod,lgd),ecl(ead*1.2,min(pod*1.5,100),min(lgd*1.25,100))]})
    fig=px.bar(scenario,x="Scénario",y="ECL",color="Scénario",color_discrete_sequence=["#23c5bd","#3998c7","#e6ae52","#9b83d6","#e66b75"],title="Impact des variations d'hypothèses")
    st.plotly_chart(style_fig(fig),use_container_width=True)
    st.caption("Formule appliquée : ECL = PoD × LGD × EAD. Les pourcentages sont convertis en décimales dans le calcul.")

elif page=="Portefeuille":
    header("PORTFOLIO MANAGEMENT","Gestion du portefeuille","Ajoutez et gérez les emprunteurs, puis suivez leur contribution au risque global.")
    with st.expander("＋ Ajouter un emprunteur",expanded=False):
        with st.form("add_borrower"):
            a,b,c=st.columns(3)
            name=a.text_input("Nom de l'entreprise")
            sector=b.selectbox("Secteur",["Industrie","Commerce","Services financiers","Agroalimentaire","BTP","Transport","Autre"])
            rating=c.selectbox("Rating",list(RATING_POD.keys()),index=3)
            d,e,f=st.columns(3)
            exposure=d.number_input("EAD (DT)",min_value=0.0,value=100000.0,step=10000.0)
            p=e.number_input("PoD (%)",min_value=0.0,max_value=100.0,value=float(RATING_POD[rating]),step=.1)
            g=f.number_input("LGD (%)",min_value=0.0,max_value=100.0,value=50.0,step=1.0)
            add=st.form_submit_button("Ajouter au portefeuille")
            if add:
                if not name.strip(): st.error("Veuillez saisir le nom de l'entreprise.")
                else:
                    new={"Entreprise":name.strip(),"Secteur":sector,"EAD (DT)":exposure,"Rating":rating,"PoD (%)":p,"LGD (%)":g}
                    st.session_state.portfolio=pd.concat([st.session_state.portfolio,pd.DataFrame([new])],ignore_index=True)
                    st.success(f"{name} a été ajouté.")
                    st.rerun()
    df=st.session_state.portfolio.copy()
    if len(df):
        df["ECL (DT)"]=df.apply(lambda r:ecl(r["EAD (DT)"],r["PoD (%)"],r["LGD (%)"]),axis=1)
        st.dataframe(df.style.format({"EAD (DT)":"{:,.0f}","PoD (%)":"{:.2f}%","LGD (%)":"{:.2f}%","ECL (DT)":"{:,.0f}"}),hide_index=True,use_container_width=True)
        with st.expander("✎ Modifier ou supprimer un emprunteur"):
            chosen=st.selectbox("Choisir l'entreprise",df["Entreprise"].tolist())
            idx=st.session_state.portfolio.index[st.session_state.portfolio["Entreprise"]==chosen][0]
            row=st.session_state.portfolio.loc[idx]
            with st.form("edit_borrower"):
                aa,bb,cc=st.columns(3)
                en=aa.text_input("Nom",value=row["Entreprise"])
                es=bb.selectbox("Secteur",["Industrie","Commerce","Services financiers","Agroalimentaire","BTP","Transport","Autre"],index=["Industrie","Commerce","Services financiers","Agroalimentaire","BTP","Transport","Autre"].index(row["Secteur"]) if row["Secteur"] in ["Industrie","Commerce","Services financiers","Agroalimentaire","BTP","Transport","Autre"] else 6)
                er=cc.selectbox("Rating",list(RATING_POD.keys()),index=list(RATING_POD.keys()).index(row["Rating"]))
                aa2,bb2,cc2=st.columns(3)
                ee=aa2.number_input("EAD (DT)",min_value=0.0,value=float(row["EAD (DT)"]))
                pp=bb2.number_input("PoD (%)",min_value=0.0,max_value=100.0,value=float(row["PoD (%)"]))
                ll=cc2.number_input("LGD (%)",min_value=0.0,max_value=100.0,value=float(row["LGD (%)"]))
                save=st.form_submit_button("Enregistrer les modifications")
                if save:
                    st.session_state.portfolio.loc[idx]=[en,es,ee,er,pp,ll]
                    st.success("Modifications enregistrées.")
                    st.rerun()
            if st.button("Supprimer cet emprunteur",type="secondary"):
                st.session_state.portfolio=st.session_state.portfolio.drop(index=idx).reset_index(drop=True)
                st.rerun()
        st.markdown("#### Concentration sectorielle")
        sec=df.groupby("Secteur",as_index=False).agg({"EAD (DT)":"sum","ECL (DT)":"sum"})
        fig=px.bar(sec,x="Secteur",y="EAD (DT)",color="ECL (DT)",color_continuous_scale=["#1bc6b4","#e8b45a","#e66b75"],title="Exposition et intensité de perte par secteur")
        st.plotly_chart(style_fig(fig),use_container_width=True)
        summary={"Nombre d'emprunteurs":len(df),"Exposition totale":fmt_money(df["EAD (DT)"].sum()),"ECL totale":fmt_money(df["ECL (DT)"].sum()),"PoD moyenne":f'{df["PoD (%)"].mean():.2f}%'}
        pdf=make_pdf(df,summary)
        if pdf:
            st.download_button("Télécharger le rapport PDF",data=pdf,file_name="CREDITRISK360_rapport.pdf",mime="application/pdf")
        csv=df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Exporter le portefeuille en CSV",data=csv,file_name="portefeuille_creditrisk360.csv",mime="text/csv")
    else:
        st.info("Le portefeuille est vide. Ajoutez un emprunteur pour commencer.")

elif page=="Stress Testing":
    header("SCENARIO ANALYSIS","Stress Testing & What-if","Évaluez la résistance du portefeuille à une dégradation des conditions de crédit.")
    df=st.session_state.portfolio.copy()
    if len(df):
        base_ecl=sum(ecl(r["EAD (DT)"],r["PoD (%)"],r["LGD (%)"]) for _,r in df.iterrows())
        st.markdown("#### Paramètres du scénario")
        mode=st.radio("Scénario",["Défavorable","Crise","Personnalisé"],horizontal=True)
        if mode=="Défavorable": pod_mult,lgd_mult=1.25,1.10
        elif mode=="Crise": pod_mult,lgd_mult=1.60,1.25
        else:
            x,y=st.columns(2)
            pod_mult=x.slider("Multiplicateur PoD",1.0,3.0,1.3,.05)
            lgd_mult=y.slider("Multiplicateur LGD",1.0,2.0,1.15,.05)
        stressed=df.copy()
        stressed["PoD stress (%)"]=(stressed["PoD (%)"]*pod_mult).clip(upper=100)
        stressed["LGD stress (%)"]=(stressed["LGD (%)"]*lgd_mult).clip(upper=100)
        stressed["ECL stress (DT)"]=stressed.apply(lambda r:ecl(r["EAD (DT)"],r["PoD stress (%)"],r["LGD stress (%)"]),axis=1)
        stress_ecl=stressed["ECL stress (DT)"].sum()
        delta=stress_ecl-base_ecl
        q1,q2,q3=st.columns(3)
        q1.metric("ECL de référence",fmt_money(base_ecl))
        q2.metric("ECL après stress",fmt_money(stress_ecl),f"+{delta:,.0f} DT".replace(",", " "))
        q3.metric("Variation de l'ECL",f"{(delta/base_ecl*100 if base_ecl else 0):.1f}%")
        comp=pd.DataFrame({"Situation":["Référence","Après stress"],"ECL":[base_ecl,stress_ecl]})
        fig=px.bar(comp,x="Situation",y="ECL",color="Situation",color_discrete_sequence=["#22bdb5","#e56c79"],title="Comparaison des pertes attendues")
        st.plotly_chart(style_fig(fig),use_container_width=True)
        stressed["Surcroît ECL (DT)"]=stressed["ECL stress (DT)"]-stressed.apply(lambda r:ecl(r["EAD (DT)"],r["PoD (%)"],r["LGD (%)"]),axis=1)
        st.markdown("#### Emprunteurs les plus sensibles")
        st.dataframe(stressed.sort_values("Surcroît ECL (DT)",ascending=False)[["Entreprise","PoD (%)","PoD stress (%)","LGD (%)","LGD stress (%)","ECL stress (DT)","Surcroît ECL (DT)"]].style.format({c:"{:,.2f}" for c in ["PoD (%)","PoD stress (%)","LGD (%)","LGD stress (%)"]}|{"ECL stress (DT)":"{:,.0f}","Surcroît ECL (DT)":"{:,.0f}"}),hide_index=True,use_container_width=True)
    else: st.info("Ajoutez des emprunteurs pour lancer un stress test.")

elif page=="Credit Risk Insights":
    header("PORTFOLIO INTELLIGENCE","Credit Risk Insights","Des alertes fondées sur les données : concentration, emprunteurs sensibles et facteurs de perte.")
    df=st.session_state.portfolio.copy()
    if len(df):
        df["ECL (DT)"]=df.apply(lambda r:ecl(r["EAD (DT)"],r["PoD (%)"],r["LGD (%)"]),axis=1)
        total=df["EAD (DT)"].sum()
        loss=df["ECL (DT)"].sum()
        insights=[]
        if total>0:
            top=df.loc[df["EAD (DT)"].idxmax()]
            share=top["EAD (DT)"]/total*100
            if share>=30: insights.append(("ÉLEVÉ","Concentration individuelle",f'{top["Entreprise"]} représente {share:.1f}% de l’exposition totale. Une dépendance élevée à un seul emprunteur peut amplifier les pertes en cas de défaut.'))
            else: insights.append(("INFO","Exposition principale",f'{top["Entreprise"]} est le premier emprunteur en montant, avec {share:.1f}% de l’exposition totale.'))
        sector=df.groupby("Secteur")["EAD (DT)"].sum().sort_values(ascending=False)
        if len(sector) and total>0:
            sname=sector.index[0]; sshare=sector.iloc[0]/total*100
            insights.append(("SURVEILLANCE" if sshare>=40 else "INFO","Concentration sectorielle",f'Le secteur {sname} représente {sshare:.1f}% de l’exposition.'))
        worst=df.sort_values("PoD (%)",ascending=False).iloc[0]
        insights.append(("ÉLEVÉ" if worst["PoD (%)"]>=10 else "SURVEILLANCE","Emprunteur le plus risqué",f'{worst["Entreprise"]} présente la PoD la plus élevée ({worst["PoD (%)"]:.2f}%) et une ECL de {fmt_money(worst["ECL (DT)"])}.'))
        if total>0:
            rate=loss/total*100
            insights.append(("SURVEILLANCE" if rate>=5 else "INFO","Intensité de perte attendue",f'L’ECL représente {rate:.2f}% de l’exposition totale du portefeuille.'))
        for level,title_,desc in insights:
            color="#e56c79" if level=="ÉLEVÉ" else "#e8b45a" if level=="SURVEILLANCE" else "#28c4bd"
            st.markdown(f'<div class="cr-card" style="margin-bottom:12px;border-left:4px solid {color}"><div class="cr-small">{level} · {title_}</div><div style="margin-top:8px;color:#dceafa">{desc}</div></div>',unsafe_allow_html=True)
        st.markdown("#### Répartition de la contribution à l'ECL")
        fig=px.treemap(df,path=["Secteur","Entreprise"],values="ECL (DT)",color="PoD (%)",color_continuous_scale=["#20bdb4","#e7b45a","#e36b78"],title="Cartographie des contributions au risque")
        st.plotly_chart(style_fig(fig),use_container_width=True)
        st.caption("Les alertes utilisent des seuils simples et transparents. Elles constituent une aide à l'analyse, pas une décision automatique de crédit.")
    else: st.info("Ajoutez des emprunteurs pour générer les insights.")

st.markdown("---")
st.markdown('<div style="text-align:center;color:#718ba5;font-size:.76rem">CREDITRISK 360 · Outil pédagogique de gestion du risque de crédit · Les modèles et seuils ne constituent pas une notation officielle.</div>',unsafe_allow_html=True)
