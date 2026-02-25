import numpy as np
import streamlit as st
from scipy.interpolate import CubicSpline
import matplotlib.pyplot as plt

st.set_page_config(page_title="Πρόβλεψη Επαγόμενης Τάσης", layout="centered")

st.title("Πρόβλεψη Επαγόμενης Τάσης από Ύψος Πτώσης")
st.caption("Μοντέλο παρεμβολής Cubic Spline πάνω στα πειραματικά δεδομένα (600 & 1200 σπείρες).")

# -------------------------------
# Πειραματικά δεδομένα
# -------------------------------
height = np.array([10, 20, 30, 40, 50, 60, 70], dtype=float)  # cm

max_voltage_1200 = np.array([1.57, 2.09, 2.43, 2.76, 3.03, 3.23, 3.46], dtype=float)
min_voltage_1200 = np.array([-1.16, -1.78, -2.19, -2.54, -2.85, -3.06, -3.32], dtype=float)

max_voltage_600 = np.array([0.70, 0.93, 1.10, 1.25, 1.38, 1.50, 1.58], dtype=float)
min_voltage_600 = np.array([-0.52, -0.79, -0.99, -1.16, -1.31, -1.45, -1.52], dtype=float)

# -------------------------------
# Cubic spline interpolation
# -------------------------------
cs_max_1200 = CubicSpline(height, max_voltage_1200)
cs_min_1200 = CubicSpline(height, min_voltage_1200)
cs_max_600  = CubicSpline(height, max_voltage_600)
cs_min_600  = CubicSpline(height, min_voltage_600)

# -------------------------------
# UI controls
# -------------------------------
col1, col2 = st.columns([1.2, 1])

with col1:
    H_new = st.slider("Ύψος πτώσης (cm)", min_value=10.0, max_value=70.0, value=30.0, step=0.5)
    show_grid = st.checkbox("Εμφάνιση πλέγματος", value=True)
with col2:
    mode = st.radio("Τι να δείχνει το γράφημα;", ["Μέγιστη τάση (max)", "Ελάχιστη τάση (min)", "Και τα δύο"], index=0)

# -------------------------------
# Predictions
# -------------------------------
pred = {
    "1200_max": float(cs_max_1200(H_new)),
    "1200_min": float(cs_min_1200(H_new)),
    "600_max":  float(cs_max_600(H_new)),
    "600_min":  float(cs_min_600(H_new)),
}

st.subheader("Πρόβλεψη στο επιλεγμένο ύψος")
cA, cB = st.columns(2)
with cA:
    st.metric("1200 σπείρες (max)", f"{pred['1200_max']:.2f} V")
    st.metric("1200 σπείρες (min)", f"{pred['1200_min']:.2f} V")
with cB:
    st.metric("600 σπείρες (max)", f"{pred['600_max']:.2f} V")
    st.metric("600 σπείρες (min)", f"{pred['600_min']:.2f} V")

# -------------------------------
# Plot
# -------------------------------
x_smooth = np.linspace(height.min(), height.max(), 400)

fig, ax = plt.subplots()

if mode in ["Μέγιστη τάση (max)", "Και τα δύο"]:
    ax.plot(height, max_voltage_1200, marker="o", linestyle="None", label="1200 (data) max")
    ax.plot(x_smooth, cs_max_1200(x_smooth), linestyle="-", label="1200 (spline) max")

    ax.plot(height, max_voltage_600, marker="o", linestyle="None", label="600 (data) max")
    ax.plot(x_smooth, cs_max_600(x_smooth), linestyle="-", label="600 (spline) max")

if mode in ["Ελάχιστη τάση (min)", "Και τα δύο"]:
    ax.plot(height, min_voltage_1200, marker="x", linestyle="None", label="1200 (data) min")
    ax.plot(x_smooth, cs_min_1200(x_smooth), linestyle="--", label="1200 (spline) min")

    ax.plot(height, min_voltage_600, marker="x", linestyle="None", label="600 (data) min")
    ax.plot(x_smooth, cs_min_600(x_smooth), linestyle="--", label="600 (spline) min")

ax.axvline(H_new, linestyle=":")
ax.set_xlabel("Ύψος (cm)")
ax.set_ylabel("Τάση (V)")
ax.set_title("Τάση ως συνάρτηση του ύψους πτώσης")

ax.legend(loc="best", fontsize=8)
ax.grid(show_grid)

st.pyplot(fig)

with st.expander("Εμφάνιση δεδομένων"):
    st.write("**Ύψη (cm):**", height.tolist())
    st.write("**1200 σπείρες (max/min):**", list(zip(max_voltage_1200.tolist(), min_voltage_1200.tolist())))
    st.write("**600 σπείρες (max/min):**", list(zip(max_voltage_600.tolist(),  min_voltage_600.tolist())))
