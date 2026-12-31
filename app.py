import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import os

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="EV Range Analyzer — Dashboard Edition",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- MODERN LIGHT GREEN DASHBOARD CSS ----------------
st.markdown("""
<style>
    [data-testid="collapsedControl"] { display: none; }
    section[data-testid="stSidebar"] { display: none; }
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        max-width: 1320px;
    }
    .hero-banner {
        background: linear-gradient(135deg, #E0EFE3 0%, #FFFFFF 100%);
        border: 1px solid #C8E6C9;
        border-radius: 14px;
        padding: 16px 22px;
        margin-bottom: 18px;
    }
    .panel-box {
        background-color: #FFFFFF;
        border: 1px solid #D1E7D5;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(27, 58, 36, 0.05);
        margin-bottom: 12px;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #D1E7D5;
        border-top: 3px solid #2E7D32;
        border-radius: 10px;
        padding: 14px 12px;
        text-align: center;
        box-shadow: 0 1px 2px rgba(27, 58, 36, 0.04);
        margin-bottom: 10px;
    }
    .kpi-lbl { font-size: 0.78rem; color: #4A6B53; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; }
    .kpi-val { font-size: 1.45rem; font-weight: 700; color: #1B3A24; margin-top: 4px; }
    .kpi-sub { font-size: 0.75rem; color: #52735B; margin-top: 2px; }
    .badge-ok {
        background-color: #DCFCE7; color: #14532D;
        border: 1px solid #86EFAC; border-radius: 10px;
        padding: 12px 16px; font-weight: 600; margin-bottom: 14px;
    }
    .badge-fail {
        background-color: #FEE2E2; color: #991B1B;
        border: 1px solid #FCA5A5; border-radius: 10px;
        padding: 12px 16px; font-weight: 600; margin-bottom: 14px;
    }
    .ref-item {
        background-color: #FFFFFF;
        border: 1px solid #D1E7D5;
        border-left: 4px solid #2E7D32;
        border-radius: 8px;
        padding: 14px 16px;
        margin-bottom: 10px;
        color: #1B3A24;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- VEHICLE DATASET (2 CARS) ----------------
EV_DATASET = {
    "Hyundai IONIQ 6 (Long Range RWD)": {"mass": 1910, "cap": 74.0, "cd": 0.21, "af": 2.30, "fr": 0.010, "img": "car1.png", "tag": "Streamlined Sedan"},
    "MG ZS EV (Long Range)":            {"mass": 1620, "cap": 68.3, "cd": 0.28, "af": 2.50, "fr": 0.012, "img": "car2.png", "tag": "Compact SUV"},
}

MODES = {"Eco": 60, "Normal": 80, "Sport": 100}

# ---------------- PHYSICS ENGINE (Wang et al., 2018) ----------------
def run_ev_physics(ev_name, speed_kmh, wind_ms, load_kg, soc_init, soc_min, dist_km, max_time_h, heating_on):
    spec = EV_DATASET[ev_name]
    g, rho, eta = 9.81, 1.2, 0.95
    p_aux = 1000.0 if heating_on else 210.0

    m_total = spec["mass"] + load_kg
    v_ms = speed_kmh / 3.6
    v_rel = max(0.0, v_ms - wind_ms)

    f_r = spec["fr"] * m_total * g
    f_aero = 0.5 * rho * spec["cd"] * spec["af"] * (v_rel ** 2)

    p_bat_w = ((f_r + f_aero) * v_ms) / eta + p_aux
    p_bat_kw = p_bat_w / 1000.0

    t_hours = dist_km / speed_kmh
    e_trip = (p_bat_w * t_hours) / 1000.0
    e_100 = (e_trip / dist_km) * 100.0 if dist_km > 0 else 0.0

    c_b = spec["cap"]
    est_range = (c_b * (soc_init / 100.0) / e_100) * 100.0 if e_100 > 0 else 0.0
    usable_range = (c_b * (soc_init - soc_min)) / e_100 if e_100 > 0 else 0.0
    soc_final = soc_init - (e_trip / c_b) * 100.0

    soc_ok = soc_final >= soc_min
    time_ok = t_hours <= max_time_h

    return {
        "ev": ev_name, "speed_kmh": speed_kmh, "f_r": f_r, "f_aero": f_aero,
        "p_bat_kw": p_bat_kw, "e_100": e_100, "e_trip": e_trip,
        "est_range": est_range, "usable_range": usable_range,
        "t_hours": t_hours, "soc_final": soc_final,
        "soc_ok": soc_ok, "time_ok": time_ok,
        "feasible": soc_ok and time_ok, "p_aux": p_aux
    }

# ---------------- TOP HERO HEADER ----------------
st.markdown("<div class='hero-banner'>", unsafe_allow_html=True)
h1, h2, h3 = st.columns([1, 6, 1])
with h1:
    if os.path.exists("logo1.png"):
        st.image("logo1.png", use_container_width=True)
with h2:
    st.markdown("<h2 style='text-align:center; margin:0; color:#1B3A24;'>⚡ EV Motorway Energy & Range Analyzer</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; margin:4px 0 0 0; color:#4A6B53; font-size:0.92rem;'>Department of Automotive Engineering, UET Lahore &bull; PBL ICP 2026 &bull; Real-Time Dashboard Edition</p>", unsafe_allow_html=True)
with h3:
    if os.path.exists("logo2.png"):
        st.image("logo2.png", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

# ---------------- MAIN SPLIT WORKSPACE ----------------
ctrl_col, view_col = st.columns([1.05, 2.55], gap="large")

# LEFT: LIVE CONTROL DOCK
with ctrl_col:
    st.markdown("#### 🎛️ Simulation Controls")
    ev_names = list(EV_DATASET.keys())
    ev_primary = st.selectbox("Primary Vehicle", ev_names, index=0)
    ev_secondary = ev_names[1] if ev_primary == ev_names[0] else ev_names[0]
    p_spec = EV_DATASET[ev_primary]

    if os.path.exists(p_spec["img"]):
        st.image(p_spec["img"], caption=f"{ev_primary} ({p_spec['tag']})", use_container_width=True)
    else:
        st.info(f"**{ev_primary}** — {p_spec['cap']} kWh | {p_spec['mass']} kg | Cd {p_spec['cd']}")

    mode = st.segmented_control("Driving Mode", options=list(MODES.keys()), default="Normal")
    if mode is None:
        mode = "Normal"
    speed_kmh = MODES[mode]

    st.caption(f"Constant motorway speed: **{speed_kmh} km/h**")
    heating = st.toggle("Cabin Heating ON (1000 W)", value=False)

    st.markdown("---")
    distance = st.slider("Journey Distance (km)", 20, 600, 250, 10)
    load_kg = st.slider("Payload Mass (kg)", 0, 500, 150, 25)
    max_time = st.slider("Max Allowed Time (hrs)", 1.0, 10.0, 4.0, 0.25)

    st.markdown("---")
    soc_init = st.slider("Initial SOC (%)", 20, 100, 80, 5)
    soc_min = st.slider("Minimum Arrival SOC (%)", 5, 40, 10, 5)
    wind_ms = st.slider("Wind Speed (m/s)  [− Head | + Tail]", -15.0, 15.0, 0.0, 1.0)

# RUN LIVE CALCULATIONS
res_p = run_ev_physics(ev_primary, speed_kmh, wind_ms, load_kg, soc_init, soc_min, distance, max_time, heating)
res_s = run_ev_physics(ev_secondary, speed_kmh, wind_ms, load_kg, soc_init, soc_min, distance, max_time, heating)

# RIGHT: TABBED ANALYTICS WORKSPACE
with view_col:
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Live Overview",
        "📈 Visual Analytics",
        "⚖️ Scenario Matrix",
        "📚 References"
    ])

    # ---- TAB 1: LIVE OVERVIEW ----
    with tab1:
        if res_p["feasible"]:
            st.markdown(
                f"<div class='badge-ok'>✅ FEASIBLE — {ev_primary} completes {distance} km in {res_p['t_hours']:.2f} h "
                f"with {res_p['soc_final']:.1f}% SOC remaining (above {soc_min}% limit).</div>",
                unsafe_allow_html=True
            )
        else:
            issues = []
            if not res_p["soc_ok"]:
                issues.append(f"SOC drops to {res_p['soc_final']:.1f}% (min {soc_min}%)")
            if not res_p["time_ok"]:
                issues.append(f"Trip takes {res_p['t_hours']:.2f} h (max {max_time:.2f} h)")
            st.markdown(f"<div class='badge-fail'>❌ NOT FEASIBLE — {'; '.join(issues)}.</div>", unsafe_allow_html=True)

        def kpi(col, label, val, sub=""):
            col.markdown(
                f"<div class='kpi-card'><div class='kpi-lbl'>{label}</div>"
                f"<div class='kpi-val'>{val}</div><div class='kpi-sub'>{sub}</div></div>",
                unsafe_allow_html=True
            )

        k1, k2, k3, k4 = st.columns(4)
        kpi(k1, "Energy Usage", f"{res_p['e_100']:.2f}", "kWh / 100 km")
        kpi(k2, "Total Trip Energy", f"{res_p['e_trip']:.2f}", "kWh required")
        kpi(k3, "Est. Total Range", f"{res_p['est_range']:.1f}", f"Usable: {res_p['usable_range']:.1f} km")
        kpi(k4, "Battery Power", f"{res_p['p_bat_kw']:.2f}", f"kW (Aux: {res_p['p_aux']:.0f} W)")

        k5, k6, k7, k8 = st.columns(4)
        kpi(k5, "Rolling Resistance", f"{res_p['f_r']:.1f}", "N (F_r)")
        kpi(k6, "Aero Drag Force", f"{res_p['f_aero']:.1f}", "N (F_aero)")
        kpi(k7, "Journey Time", f"{res_p['t_hours']:.2f}", f"Limit: {max_time:.2f} hrs")
        soc_display = f"{max(0.0, res_p['soc_final']):.1f}%" if res_p["soc_final"] >= 0 else "0.0%"
        kpi(k8, "Arrival SOC", soc_display, f"Min safe: {soc_min}%")

        st.markdown("**Battery State of Charge (SOC) Remaining**")
        st.progress(max(0.0, min(1.0, res_p["soc_final"] / 100.0)))

        # Head-to-Head Side-by-Side Card
        st.markdown("##### Head-to-Head Comparison (Current Settings)")
        hc1, hc2 = st.columns(2)
        for col, (name, res) in zip([hc1, hc2], [(ev_primary, res_p), (ev_secondary, res_s)]):
            with col:
                st.markdown("<div class='panel-box'>", unsafe_allow_html=True)
                if os.path.exists(EV_DATASET[name]["img"]):
                    st.image(EV_DATASET[name]["img"], use_container_width=True)
                st.markdown(
                    f"**{name}**  \n"
                    f"Energy: **{res['e_100']:.2f} kWh/100km** &bull; "
                    f"Range: **{res['est_range']:.1f} km** &bull; "
                    f"Arrival SOC: **{max(0.0, res['soc_final']):.1f}%**"
                )
                st.markdown("</div>", unsafe_allow_html=True)

    # ---- TAB 2: VISUAL ANALYTICS ----
    with tab2:
        speeds = np.linspace(40, 140, 51)
        speed_rows = []
        for sp in speeds:
            for v_name in ev_names:
                r = run_ev_physics(v_name, sp, wind_ms, load_kg, soc_init, soc_min, distance, max_time, heating)
                speed_rows.append({"Speed (km/h)": sp, "Energy (kWh/100km)": r["e_100"], "Range (km)": r["est_range"], "Vehicle": v_name})
        df_sp = pd.DataFrame(speed_rows)

        c_a, c_b = st.columns(2)
        with c_a:
            fig1 = px.line(df_sp, x="Speed (km/h)", y="Energy (kWh/100km)", color="Vehicle", title="Energy Consumption vs. Speed", color_discrete_sequence=["#2E7D32", "#66BB6A"])
            fig1.update_layout(template="plotly_white", legend=dict(orientation="h", y=-0.25))
            st.plotly_chart(fig1, use_container_width=True)
        with c_b:
            fig2 = px.line(df_sp, x="Speed (km/h)", y="Range (km)", color="Vehicle", title="Estimated Range vs. Speed", color_discrete_sequence=["#2E7D32", "#66BB6A"])
            fig2.update_layout(template="plotly_white", legend=dict(orientation="h", y=-0.25))
            st.plotly_chart(fig2, use_container_width=True)

        dists = np.linspace(0, distance, 40)
        soc_rows = []
        for m_name, m_sp in MODES.items():
            r = run_ev_physics(ev_primary, m_sp, wind_ms, load_kg, soc_init, soc_min, distance, max_time, heating)
            for d in dists:
                e_used = (r["e_100"] / 100.0) * d
                soc_at_d = soc_init - (e_used / EV_DATASET[ev_primary]["cap"]) * 100.0
                soc_rows.append({"Distance (km)": d, "SOC (%)": max(0.0, soc_at_d), "Mode": m_name})
        fig3 = px.line(pd.DataFrame(soc_rows), x="Distance (km)", y="SOC (%)", color="Mode", title=f"SOC Depletion Along {distance} km Trip — {ev_primary}")
        fig3.add_hline(y=soc_min, line_dash="dash", line_color="#DC2626", annotation_text=f"Min SOC ({soc_min}%)")
        fig3.update_layout(template="plotly_white")
        st.plotly_chart(fig3, use_container_width=True)

    # ---- TAB 3: SCENARIO MATRIX & RECOMMENDATION ----
    with tab3:
        scenarios = []
        for v_name in ev_names:
            for w_lbl, w_val in [("No Wind (0 m/s)", 0.0), ("Headwind (-5 m/s)", -5.0), ("Tailwind (+5 m/s)", 5.0)]:
                for m_name, m_sp in MODES.items():
                    r = run_ev_physics(v_name, m_sp, w_val, load_kg, soc_init, soc_min, distance, max_time, heating)
                    scenarios.append({
                        "Vehicle": v_name,
                        "Wind": w_lbl,
                        "Mode": m_name,
                        "Speed (km/h)": m_sp,
                        "kWh/100km": round(r["e_100"], 2),
                        "Trip (kWh)": round(r["e_trip"], 2),
                        "Time (h)": round(r["t_hours"], 2),
                        "Final SOC (%)": round(r["soc_final"], 1),
                        "Status": "✅ Feasible" if r["feasible"] else "❌ Exceeds Limit",
                    })
        st.dataframe(pd.DataFrame(scenarios), use_container_width=True, hide_index=True)

        evals = [(m, run_ev_physics(ev_primary, sp, wind_ms, load_kg, soc_init, soc_min, distance, max_time, heating)) for m, sp in MODES.items()]
        feas = [(m, r) for m, r in evals if r["feasible"]]
        if feas:
            best_m, best_r = min(feas, key=lambda x: x[1]["e_trip"])
            st.success(f"**Optimal Strategy for {ev_primary}:** **{best_m} Mode ({best_r['speed_kmh']} km/h)** — consumes **{best_r['e_trip']:.2f} kWh** in **{best_r['t_hours']:.2f} hrs**, arriving with **{best_r['soc_final']:.1f}% SOC**.")
        else:
            st.error(f"**No feasible mode** for {ev_primary} under current constraints. Try increasing Initial SOC, reducing distance, or relaxing the max time limit.")

    # ---- TAB 4: REFERENCES ----
    with tab4:
        st.markdown("Peer-reviewed publications and vehicle specifications powering this dashboard:")
        references = [
            {
                "title": "1. Primary Motorway Energy Consumption Model",
                "citation": "Wang, J., Besselink, I., & Nijmeijer, H. (2018). Battery electric vehicle energy consumption prediction for a trip based on route information. Proceedings of the Institution of Mechanical Engineers, Part D: Journal of Automobile Engineering, 232(11), 1528–1542.",
                "link": "https://doi.org/10.1177/0954407017729938"
            },
            {
                "title": "2. EV Road-Load & Rolling Resistance Modelling",
                "citation": "Wang, J., Besselink, I., & Nijmeijer, H. (2015). Electric vehicle energy consumption modelling and prediction based on road information. World Electric Vehicle Journal, 7(4), 634–645.",
                "link": "https://www.researchgate.net/publication/323522522_Electric_Vehicle_Energy_Consumption_Modelling_and_Prediction_Based_on_Road_Information"
            },
            {
                "title": "3. Online EV Energy Consumption Prediction",
                "citation": "Wang, J., Besselink, I., & Nijmeijer, H. (2016). Online prediction of battery electric vehicle energy consumption. World Electric Vehicle Journal, 8(1), 213–224.",
                "link": "https://traffic2.fpz.hr/index.php/PROMTT/article/view/202"
            },
            {
                "title": "4. Hyundai IONIQ 6 Long Range 2WD Specifications",
                "citation": "EV Database — Hyundai IONIQ 6 Long Range RWD (74.0 kWh usable battery, 1,910 kg curb weight, Cd = 0.21).",
                "link": "https://ev-database.org/car/1718/Hyundai-IONIQ-6-Long-Range-2WD"
            },
            {
                "title": "5. MG ZS EV Long Range Specifications",
                "citation": "EV Database — MG ZS EV Long Range (68.3 kWh usable battery, 72.6 kWh nominal).",
                "link": "https://ev-database.org/car/1541/MG-ZS-EV-Long-Range"
            }
        ]
        for ref in references:
            st.markdown(
                f"<div class='ref-item'><strong>{ref['title']}</strong><br>"
                f"<span>{ref['citation']}</span><br>"
                f"<a href='{ref['link']}' target='_blank' style='color:#2E7D32; font-weight:600;'>Open Source ↗</a></div>",
                unsafe_allow_html=True
            )