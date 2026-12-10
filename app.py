
import streamlit as st
import streamlit.components.v1 as components
import sys
import qrcode
from pathlib import Path
from io import BytesIO
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.vehicle_profiles import VEHICLES, TIRE_WIDTH_OPTIONS
from src.physics_engine import run_physics_test
from src.model_predictor import predict_risk

# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="ICA | Intelligent Cornering Assistant",
    page_icon="🏎️",
    layout="wide"
)

# ==================================================
# IMAGES
# ==================================================

VEHICLE_IMAGES = {
    "Mercedes-AMG GT S":
        "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR1IoUbkGG5cu_XwS8CQynSbuIOFiJkzqWQF9CNZXP0yQ&s=10",
    "Lexus RC F":
        "https://di-uploads-pod23.dealerinspire.com/lexusoflasvegas/uploads/2020/09/AVS_12_VIR.jpg",
    "Peugeot 207 TU5":
        "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQmOifKdrxgc-EdWcab36rt797BYzO3zySsN6b6G_Vh7A&s=10",
    "Bentley Continental GT Speed":
        "https://www.edmunds.com/assets/m/cs/cms/cb30e430-2c37-4656-8df0-cd7b5560e52c/2026+Bentley+Continental+GT+S+fornt+profile_1600.jpg",
    "Toyota Land Cruiser 80 1FZ-FE":
        "https://fourbieexchange.com/storage/uploads/6295/1997-toyota-land-cruiser-fzj80-1.jpg"
}

TRACK_IMAGES = {
    "Dry":
        "https://s100.iracing.com/wp-content/uploads/2024/09/spa-francorchamps-2024-screenshot-06.jpg",
    "Wet":
        "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQGnliqYOT6ljMz_p1Cy-9NWxv7fxtcGkIxpzksTDOKuw&s=10"
}

# Tire type images are intentionally preserved.
TIRE_IMAGES = {
    "High Grip":
        "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSVPoJFaNwmymY95O4RgJSn8_FsHhgonN_xL7zxtOsXBQ&s=10",
    "Balanced":
        "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQWQjnLpXTkqWzmXvlPUNonRMqtK_k68S5QhHu4szzXHQ&s=10",
    "Long Life":
        "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQvGzZWvmJtoz5LN87heO7rj55qclsD4NQs3GMpkwQWSA&s=10"
}

# ==================================================
# ENGINE SPECIFICATIONS
# ==================================================

ENGINE_SPECS = {
    "Mercedes-AMG GT S": {
        "code": "M178",
        "displacement": "3982 cc",
        "cylinders": "V8",
        "horsepower": "503 hp",
        "torque": "650 Nm",
        "aspiration": "Twin-Turbo"
    },
    "Lexus RC F": {
        "code": "2UR-GSE",
        "displacement": "4969 cc",
        "cylinders": "V8",
        "horsepower": "477 hp",
        "torque": "530 Nm",
        "aspiration": "Naturally Aspirated"
    },
    "Peugeot 207 TU5": {
        "code": "TU5JP4 / NFU",
        "displacement": "1587 cc",
        "cylinders": "Inline-4",
        "horsepower": "105 hp",
        "torque": "142 Nm",
        "aspiration": "Naturally Aspirated"
    },
    "Bentley Continental GT Speed": {
        "code": "EA825 V8 Hybrid",
        "displacement": "3996 cc",
        "cylinders": "V8",
        "horsepower": "771 hp (combined)",
        "torque": "1000 Nm (combined)",
        "aspiration": "Twin-Turbo Plug-in Hybrid"
    },
    "Toyota Land Cruiser 80 1FZ-FE": {
        "code": "1FZ-FE",
        "displacement": "4477 cc",
        "cylinders": "Inline-6",
        "horsepower": "212 hp",
        "torque": "373 Nm",
        "aspiration": "Naturally Aspirated"
    }
}

# ==================================================
# TIRE INFORMATION
# ==================================================

TIRE_INFO = {
    "High Grip": {
        "description": "Performance-focused tire setup",
        "factor": "1.10",
        "reference": "Bridgestone Potenza Sport"
    },
    "Balanced": {
        "description": "Balanced road performance setup",
        "factor": "1.00",
        "reference": "Goodyear Assurance Touring"
    },
    "Long Life": {
        "description": "Durability-focused setup",
        "factor": "0.90",
        "reference": "Cooper CS3 Touring"
    }
}

# ==================================================
# CSS
# ==================================================

st.markdown("""
<style>
.stApp {
    background: #0b1018;
    color: #e5e7eb;
    font-size: 18px;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1750px;
}

.main-title {
    font-size: 64px;
    font-weight: 950;
    letter-spacing: 5px;
    color: #ffffff;
}

.subtitle {
    color: #8fa4bd;
    font-size: 19px;
    letter-spacing: 3px;
}

.section-title {
    font-size: 29px;
    font-weight: 850;
    color: #eaf2fc;
    letter-spacing: 1px;
    margin-top: 27px;
    margin-bottom: 18px;
}

.fa-muted {
    color: #8b9bb0;
    font-size: 18px;
    font-weight: 400;
    margin-left: 9px;
}

.bi-label {
    color: #e5edf7;
    font-size: 22px;
    font-weight: 750;
    margin-bottom: 9px;
}

.bi-label span {
    color: #8b9bb0;
    font-size: 17px;
    font-weight: 400;
    margin-left: 8px;
}

.vehicle-card,
.info-card {
    background: linear-gradient(145deg, #192535, #101722);
    border: 1px solid #29394c;
    border-radius: 14px;
    padding: 18px;
    margin-top: 12px;
}

.vehicle-name {
    font-size: 29px;
    font-weight: 900;
    color: white;
}

.vehicle-subtitle {
    color: #9aadc2;
    font-size: 17px;
    margin-top: 5px;
}

.spec-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 15px;
    font-size: 18px;
}

.spec-table th {
    text-align: left;
    color: #a4b7ce;
    font-size: 17px;
    font-weight: 750;
    padding: 14px 10px;
    border-bottom: 1px solid #40516a;
}

.spec-table td {
    padding: 14px 10px;
    border-bottom: 1px solid #263547;
    color: #e1eaf5;
}

.spec-table td:last-child {
    text-align: right;
    color: #27d6ad;
    font-weight: 800;
}

.spec-fa {
    display: block;
    color: #8b9bb0;
    font-size: 16px;
    margin-top: 4px;
}

.track-title {
    font-size: 23px;
    color: #eaf2fc;
    font-weight: 850;
    margin-top: 10px;
}

.track-subtitle {
    font-size: 17px;
    color: #8b9bb0;
}

div[data-testid="stMetric"] {
    background: #172230;
    border: 1px solid #2a3a4e;
    padding: 21px;
    border-radius: 12px;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
    font-size: 38px;
}

div[data-testid="stMetricLabel"] {
    color: #a4b7ce;
    font-size: 18px;
}

.stButton button {
    border-radius: 10px;
    min-height: 66px;
    font-size: 21px;
    font-weight: 850;
    letter-spacing: 1px;
}

div[data-testid="stExpander"] {
    background: #111b29;
    border: 1px solid #29394c;
    border-radius: 10px;
}

label, .stCaption {
    font-size: 18px !important;
}

div[data-testid="stSelectbox"] label,
div[data-testid="stSlider"] label {
    font-size: 18px !important;
}

div[data-testid="stAlert"] {
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# LABEL HELPERS
# ==================================================

def bilingual_label(english, persian):
    st.markdown(
        f'<div class="bi-label">{english}'
        f'<span>{persian}</span></div>',
        unsafe_allow_html=True
    )


def section_title(english, persian):
    st.markdown(
        f'<div class="section-title">{english}'
        f'<span class="fa-muted">{persian}</span></div>',
        unsafe_allow_html=True
    )


# ==================================================
# TOP-DOWN VEHICLE / WHEEL LOAD DIAGRAM
# ==================================================

def render_wheel_load_diagram(wheel_loads):
    """Compact top-view car with load values placed directly on each tire."""
    if len(wheel_loads) != 4:
        st.warning(f"Expected 4 wheel-load values, received {len(wheel_loads)}.")
        return

    front_outer, front_inner, rear_outer, rear_inner = [float(v) for v in wheel_loads]

    def wheel(x, y, label, value, outer):
        fill = "#8f302f" if outer else "#174b55"
        stroke = "#ff756b" if outer else "#45c8c0"
        glow = "#ff554d" if outer else "#37c9c0"
        return f'''
        <g filter="url(#softShadow)">
          <rect x="{x}" y="{y}" width="58" height="92" rx="13" fill="#080d12" stroke="{stroke}" stroke-width="2.5"/>
          <rect x="{x+6}" y="{y+7}" width="46" height="78" rx="9" fill="{fill}" opacity=".96"/>
          <path d="M{x+12} {y+18} H{x+46} M{x+12} {y+74} H{x+46}" stroke="{glow}" stroke-width="1.5" opacity=".55"/>
          <text x="{x+29}" y="{y+39}" text-anchor="middle" fill="#f4f7fa" font-size="8.5" font-weight="700">{label}</text>
          <text x="{x+29}" y="{y+58}" text-anchor="middle" fill="#ffffff" font-size="11.5" font-weight="800">{value:,.0f}</text>
          <text x="{x+29}" y="{y+71}" text-anchor="middle" fill="#d8e2e9" font-size="8">N</text>
        </g>
        '''

    svg = f'''
    <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
      * {{ box-sizing:border-box; }} body {{ margin:0; background:transparent; font-family:Arial,sans-serif; }}
      .wrap {{ width:100%; display:flex; justify-content:center; }}
      svg {{ width:100%; max-width:560px; height:auto; display:block; }}
    </style></head><body><div class="wrap">
    <svg viewBox="0 0 480 510" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Top view car with wheel loads during a right turn">
      <defs>
        <linearGradient id="body" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#40566b"/><stop offset="1" stop-color="#172331"/></linearGradient>
        <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8ca8bb" stop-opacity=".72"/><stop offset="1" stop-color="#253b4d" stop-opacity=".9"/></linearGradient>
        <filter id="softShadow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
        <marker id="arrow" markerWidth="8" markerHeight="8" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6" fill="none" stroke="#f2b84b" stroke-width="1.5"/></marker>
      </defs>
      <text x="240" y="24" text-anchor="middle" fill="#e7edf4" font-size="15" font-weight="800" letter-spacing="2">WHEEL LOAD DISTRIBUTION</text>
      <text x="240" y="44" text-anchor="middle" fill="#93a8bb" font-size="10">TOP VIEW • RIGHT-HAND CORNER</text>

      <!-- Car body, front at top -->
      <path d="M177 95 Q180 67 205 62 L275 62 Q300 67 303 95 L320 145 L320 365 L302 426 Q297 448 275 452 L205 452 Q183 448 178 426 L160 365 L160 145 Z" fill="url(#body)" stroke="#8197aa" stroke-width="2.5"/>
      <path d="M190 125 Q194 91 218 88 L262 88 Q286 91 290 125 L300 185 L180 185 Z" fill="url(#glass)" stroke="#a8bdcc" stroke-width="1.5"/>
      <path d="M180 204 H300 V328 H180 Z" fill="#172838" stroke="#587084" stroke-width="1.5"/>
      <path d="M190 350 H290 L280 415 Q277 431 260 434 H220 Q203 431 200 415 Z" fill="url(#glass)" stroke="#8299ab" stroke-width="1.5"/>
      <path d="M240 92 V438" stroke="#a9bdca" stroke-dasharray="4 7" opacity=".18"/>
      <text x="240" y="258" text-anchor="middle" fill="#e6eef5" font-size="19" font-weight="900" letter-spacing="3">ICA</text>
      <text x="240" y="278" text-anchor="middle" fill="#9fb3c4" font-size="9" letter-spacing="2">VEHICLE</text>
      <text x="240" y="78" text-anchor="middle" fill="#dce6ef" font-size="9" font-weight="700">FRONT</text>
      <text x="240" y="444" text-anchor="middle" fill="#dce6ef" font-size="9" font-weight="700">REAR</text>

      <!-- Actual tire positions: left side is outside on a right turn -->
      {wheel(91, 126, "FRONT OUT", front_outer, True)}
      {wheel(331, 126, "FRONT IN", front_inner, False)}
      {wheel(91, 335, "REAR OUT", rear_outer, True)}
      {wheel(331, 335, "REAR IN", rear_inner, False)}

      <path d="M421 130 C457 190 457 310 421 378" fill="none" stroke="#f2b84b" stroke-width="3" stroke-linecap="round" marker-end="url(#arrow)"/>
      <text x="450" y="254" transform="rotate(90 450 254)" text-anchor="middle" fill="#f2b84b" font-size="10" font-weight="800">RIGHT TURN</text>
      <path d="M318 253 H285" stroke="#f2b84b" stroke-width="2.5" stroke-dasharray="4 4" marker-end="url(#arrow)"/>

      <rect x="96" y="475" width="11" height="11" rx="3" fill="#8f302f" stroke="#ff756b"/>
      <text x="113" y="484" fill="#e8aaa4" font-size="10">OUTER • HIGHER LOAD</text>
      <rect x="282" y="475" width="11" height="11" rx="3" fill="#174b55" stroke="#45c8c0"/>
      <text x="299" y="484" fill="#9dd9d8" font-size="10">INNER • LOWER LOAD</text>
    </svg></div></body></html>'''
    components.html(svg, height=530, scrolling=False)


# ==================================================
# QR CODE GENERATOR
# ==================================================

def make_qr_code(url):
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )

    qr.add_data(url)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="#0b1018",
        back_color="white"
    )

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)

    return buffer


# ==================================================
# HEADER
# ==================================================

left, right = st.columns([4, 1])

with left:
    st.markdown(
        '<div class="main-title">ICA</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">INTELLIGENT CORNERING ASSISTANT</div>',
        unsafe_allow_html=True
    )

with right:
    st.success("SYSTEM ONLINE")

st.divider()

# ==================================================
# CONFIGURATION
# ==================================================

section_title(
    "01 / SCENARIO CONFIGURATION",
    "تنظیم سناریوی رانندگی"
)

col1, col2, col3 = st.columns([1.25, 1, 1.1])

# ==================================================
# VEHICLE
# ==================================================

with col1:
    bilingual_label("SELECT VEHICLE", "انتخاب خودرو")

    vehicle_name = st.selectbox(
        "Vehicle",
        list(VEHICLES.keys()),
        label_visibility="collapsed"
    )

    vehicle = VEHICLES[vehicle_name]
    engine = ENGINE_SPECS[vehicle_name]

    st.image(
        VEHICLE_IMAGES[vehicle_name],
        use_container_width=True
    )

    st.markdown(
        f"""
        <div class="vehicle-card">
            <div class="vehicle-name">{vehicle_name}</div>
            <div class="vehicle-subtitle">
                MODEL YEAR / سال ساخت {vehicle["year"]}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    section_title(
        "VEHICLE SPECIFICATIONS",
        "مشخصات فیزیکی خودرو"
    )

    physical_specs = [
        ("Mass", "جرم خودرو", f'{vehicle["mass"]:,} kg'),
        ("Wheelbase", "فاصله محوری", f'{vehicle["wheelbase"] * 1000:.0f} mm'),
        ("Front Track", "عرض محور جلو", f'{vehicle["front_track"] * 1000:.0f} mm'),
        ("Rear Track", "عرض محور عقب", f'{vehicle["rear_track"] * 1000:.0f} mm'),
        ("CG Height", "ارتفاع مرکز جرم", f'{vehicle["cg_height"]:.2f} m'),
        ("Front Weight", "توزیع وزن جلو", f'{vehicle["front_weight_distribution"] * 100:.1f}%'),
        ("Aero CLA", "ضریب آیرودینامیکی", f'{vehicle["aero_cla"]:.2f}'),
        ("Drivetrain", "نوع انتقال قدرت", vehicle["drivetrain"]),
        ("Factory Tire Width", "عرض تایر کارخانه", f'{vehicle["factory_tire_width"]} mm')
    ]

    physical_html = "".join(
        f'<tr><td>{name}<span class="spec-fa">{fa}</span></td>'
        f'<td>{value}</td></tr>'
        for name, fa, value in physical_specs
    )

    st.markdown(
        f"""
        <table class="spec-table">
            <thead>
                <tr>
                    <th>PHYSICAL PARAMETER</th>
                    <th>VALUE</th>
                </tr>
            </thead>
            <tbody>{physical_html}</tbody>
        </table>
        """,
        unsafe_allow_html=True
    )

    section_title(
        "ENGINE SPECIFICATIONS",
        "مشخصات موتور"
    )

    engine_specs = [
        ("Engine Code", "کد موتور", engine["code"]),
        ("Displacement", "حجم موتور", engine["displacement"]),
        ("Cylinders", "تعداد و آرایش سیلندر", engine["cylinders"]),
        ("Horsepower", "قدرت موتور", engine["horsepower"]),
        ("Torque", "گشتاور", engine["torque"]),
        ("Aspiration", "نوع تنفس موتور", engine["aspiration"])
    ]

    engine_html = "".join(
        f'<tr><td>{name}<span class="spec-fa">{fa}</span></td>'
        f'<td>{value}</td></tr>'
        for name, fa, value in engine_specs
    )

    st.markdown(
        f"""
        <table class="spec-table">
            <thead>
                <tr>
                    <th>ENGINE PARAMETER</th>
                    <th>VALUE</th>
                </tr>
            </thead>
            <tbody>{engine_html}</tbody>
        </table>
        """,
        unsafe_allow_html=True
    )

    with st.expander("ADVANCED VEHICLE PARAMETERS / پارامترهای پیشرفته"):
        advanced_specs = [
            ("Aero Balance", vehicle["aero_balance"]),
            ("Front Roll Distribution", vehicle["front_roll_distribution"]),
            ("Tire Load Sensitivity", vehicle["tire_load_sensitivity"]),
            ("Vehicle Calibration Factor", vehicle["vehicle_calibration_factor"])
        ]

        for name, value in advanced_specs:
            st.write(f"**{name}:** {value}")


# ==================================================
# SPEED AND CORNER
# ==================================================

with col2:
    bilingual_label("VEHICLE SPEED", "سرعت خودرو")

    if "ica_speed" not in st.session_state:
        st.session_state["ica_speed"] = 120

    speed = st.slider(
        "Vehicle Speed (km/h)",
        min_value=0,
        max_value=250,
        value=int(st.session_state["ica_speed"]),
        step=1,
        key="ica_speed_slider",
        label_visibility="collapsed"
    )
    st.session_state["ica_speed"] = speed

    # Minimal analog cluster: 0 km/h at 8 o'clock, 250 km/h at 4 o'clock.
    import math

    cx, cy, radius_dial = 220, 205, 145

    def dial_point(value, r):
        # 8 o'clock = 210 degrees; 4 o'clock = -30 degrees.
        angle = math.radians(210 - (value / 250) * 240)
        return (cx + r * math.cos(angle), cy - r * math.sin(angle))

    tick_lines = []
    dial_numbers = []
    for value in range(0, 251, 10):
        major = value % 50 == 0
        x1, y1 = dial_point(value, radius_dial - (17 if major else 10))
        x2, y2 = dial_point(value, radius_dial)
        tick_lines.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="tick {"major" if major else "minor"}" />'
        )
        if major:
            tx, ty = dial_point(value, radius_dial - 36)
            dial_numbers.append(
                f'<text x="{tx:.1f}" y="{ty+5:.1f}" class="number">{value}</text>'
            )

    # Needle pivots at the bottom-center of the dial and points to the scale.
    needle_x, needle_y = dial_point(speed, radius_dial - 31)
    cluster_html = f'''
    <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
      * {{ box-sizing:border-box; }}
      body {{ margin:0; background:transparent; font-family:Arial,sans-serif; }}
      .cluster {{ width:100%; max-width:500px; margin:0 auto; padding:8px 8px 12px;
        background:radial-gradient(ellipse at 50% 45%, #202a34 0%, #0b1119 67%, #05080c 100%);
        border:1px solid #344354; border-radius:20px; box-shadow:inset 0 0 24px #000, 0 8px 22px #0005; }}
      svg {{ display:block; width:100%; height:auto; }}
      .arc {{ fill:none; stroke:#667789; stroke-width:5; stroke-linecap:round; }}
      .tick {{ stroke:#b9c7d3; stroke-linecap:round; }}
      .tick.major {{ stroke-width:3; }} .tick.minor {{ stroke-width:1.4; opacity:.65; }}
      .number {{ fill:#e5edf5; font-size:13px; font-weight:700; text-anchor:middle; }}
      .needle-glow {{ stroke:#ff263f; stroke-width:11; opacity:.28; stroke-linecap:round; filter:blur(5px); }}
      .needle {{ stroke:#ff334b; stroke-width:4; stroke-linecap:round; filter:drop-shadow(0 0 4px #ff263f) drop-shadow(0 0 9px #ff263f); }}
      .hub-outer {{ fill:#101820; stroke:#ff4055; stroke-width:2; filter:drop-shadow(0 0 5px #ff263f); }}
      .hub-inner {{ fill:#e9edf1; }}
      .digital {{ fill:#ffffff; font-size:42px; font-weight:800; text-anchor:middle; }}
      .unit {{ fill:#9eafbf; font-size:12px; letter-spacing:3px; text-anchor:middle; }}
      .brand {{ fill:#b7c5d1; font-size:11px; letter-spacing:4px; text-anchor:middle; }}
      .redline {{ fill:#ff5262; font-size:9px; letter-spacing:2px; text-anchor:middle; }}
    </style></head><body>
    <div class="cluster">
    <svg viewBox="0 0 440 345" role="img" aria-label="Speedometer {speed} kilometers per hour">
      <path class="arc" d="M94 277 A145 145 0 1 1 346 277" />
      {''.join(tick_lines)}
      {''.join(dial_numbers)}
      <text class="brand" x="220" y="75">ICA • PERFORMANCE</text>
      <line class="needle-glow" x1="220" y1="205" x2="{needle_x:.1f}" y2="{needle_y:.1f}" />
      <line class="needle" x1="220" y1="205" x2="{needle_x:.1f}" y2="{needle_y:.1f}" />
      <circle class="hub-outer" cx="220" cy="205" r="11" />
      <circle class="hub-inner" cx="220" cy="205" r="4" />
      <text class="digital" x="220" y="285">{speed}</text>
      <text class="unit" x="220" y="306">KM / H</text>
      <text class="redline" x="220" y="329">LIVE VEHICLE SPEED</text>
    </svg></div></body></html>'''

    components.html(cluster_html, height=365, scrolling=False)

    st.caption(
        "Select speed from 0 to 250 km/h / "
        "سرعت را بین ۰ تا ۲۵۰ کیلومتر بر ساعت انتخاب کن"
    )

    bilingual_label("CORNER RADIUS", "شعاع پیچ")

    radius = st.slider(
        "Corner Radius",
        30, 250, 100,
        label_visibility="collapsed"
    )

    st.caption(
        "Measured using a map tool / "
        "شعاع اندازه‌گیری‌شده با ابزار نقشه"
    )


# ==================================================
# ROAD AND TIRE
# ==================================================

with col3:
    bilingual_label("ROAD CONDITION", "وضعیت سطح جاده")

    road_condition = st.selectbox(
        "Road",
        ["Dry", "Wet"],
        label_visibility="collapsed"
    )

    section_title(
        "TRACK CONDITIONS",
        "شرایط مسیر"
    )

    st.image(
        TRACK_IMAGES[road_condition],
        use_container_width=True
    )

    if road_condition == "Dry":
        st.markdown(
            '<div class="track-title">DRY TRACK '
            '<span class="fa-muted">مسیر خشک</span></div>'
            '<div class="track-subtitle">'
            'Dry asphalt surface / آسفالت خشک</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div class="track-title">WET TRACK '
            '<span class="fa-muted">مسیر خیس</span></div>'
            '<div class="track-subtitle">'
            'Wet asphalt surface / آسفالت خیس</div>',
            unsafe_allow_html=True
        )

    st.divider()

    bilingual_label("TIRE COMPOUND", "نوع ترکیب لاستیک")

    tire_compound = st.selectbox(
        "Tire Compound",
        ["High Grip", "Balanced", "Long Life"],
        label_visibility="collapsed"
    )

    bilingual_label("TIRE WIDTH", "عرض تایر")

    tire_width = st.select_slider(
        "Tire Width",
        options=TIRE_WIDTH_OPTIONS,
        value=265,
        label_visibility="collapsed"
    )

    section_title(
        "TIRE CONFIGURATION",
        "مشخصات تایر"
    )

    # Keep the tire compound image.
    st.image(
        TIRE_IMAGES[tire_compound],
        use_container_width=True
    )


# ==================================================
# ANALYSIS BUTTON
# ==================================================

st.divider()

analyze = st.button(
    "RUN ICA ANALYSIS / اجرای تحلیل",
    type="primary",
    use_container_width=True
)

if analyze:
    physics = run_physics_test(
        vehicle_name=vehicle_name,
        speed_kmh=speed,
        radius=radius,
        road_condition=road_condition,
        tire_compound=tire_compound,
        tire_width=tire_width
    )

    ml = predict_risk(
        vehicle=vehicle_name,
        speed=speed,
        radius=radius,
        road_condition=road_condition,
        tire_compound=tire_compound,
        tire_width=tire_width
    )

    section_title(
        "02 / PHYSICS ENGINE ANALYSIS",
        "تحلیل موتور فیزیکی"
    )

    metrics = [
        ("LATERAL ACCELERATION", "شتاب جانبی",
         f'{physics["Lateral Acceleration"]} m/s²'),

        ("MAX LATERAL ACCELERATION", "حداکثر شتاب جانبی",
         f'{physics["Max Lateral Acceleration"]} m/s²'),

        ("GRIP UTILIZATION", "میزان استفاده از چسبندگی",
         f'{physics["Grip Utilization"] * 100:.1f}%'),

        ("DOWNFORCE", "نیروی رو به پایین",
         f'{physics["Downforce"]} N')
    ]

    metric_cols = st.columns(4)

    for col, (english, persian, value) in zip(metric_cols, metrics):
        with col:
            bilingual_label(english, persian)
            st.metric(
                english,
                value,
                label_visibility="collapsed"
            )

    section_title(
        "03 / TIRE LOAD DISTRIBUTION",
        "توزیع بار روی چرخ‌ها"
    )

    # The physics engine returns: front outer, front inner, rear outer, rear inner.
    # For a right turn, the outside wheels are on the vehicle's left side.
    wheel_loads = [float(value) for value in physics["Wheel Loads"]]
    if len(wheel_loads) == 4:
        render_wheel_load_diagram(wheel_loads)
        st.caption(
            "Right turn: lateral load transfer increases load on the left/outside wheels. "
            "پیچ به راست: بار جانبی به چرخ‌های سمت چپ خودرو (سمت بیرونی پیچ) منتقل می‌شود."
        )
    else:
        st.warning(
            f"Expected 4 wheel-load values, received {len(wheel_loads)}."
        )

    section_title(
        "04 / RISK ASSESSMENT",
        "ارزیابی ریسک"
    )

    risk_col1, risk_col2 = st.columns(2)

    with risk_col1:
        if physics["Exceeds Grip Limit"]:
            st.error("PHYSICS VERDICT: HIGH RISK / ریسک بالا")
        else:
            st.success(
                "PHYSICS VERDICT: WITHIN GRIP LIMIT / در محدوده چسبندگی"
            )

        st.metric(
            "Grip Force Capacity / ظرفیت نیروی چسبندگی",
            f'{physics["Grip Force"]:.0f} N'
        )

    with risk_col2:
        if ml["ML Prediction"] == 1:
            st.error("ML VERDICT: HIGH RISK / ریسک بالا")
        else:
            st.success("ML VERDICT: LOW RISK / ریسک پایین")

        st.metric(
            "ML Risk Probability / احتمال ریسک مدل",
            f'{ml["Risk Probability"]:.2f}%'
        )

        st.progress(
            min(ml["Risk Probability"] / 100, 1.0)
        )

        st.caption(
            "Logistic Regression / رگرسیون لجستیک"
            " | Threshold / آستانه: 45%"
        )

    st.divider()

    section_title(
        "05 / ICA ASSIST RECOMMENDATION",
        "پیشنهاد سیستم کمکی"
    )

    if physics["Exceeds Grip Limit"]:
        st.warning(
            f'RECOMMENDED SPEED / سرعت پیشنهادی: '
            f'{physics["Recommended Speed"]:.0f} km/h'
        )

        st.write(
            "Reduce vehicle speed to lower lateral acceleration demand."
        )

        st.caption(
            "برای کاهش شتاب جانبی موردنیاز، سرعت خودرو را کاهش دهید."
        )
    else:
        st.success(
            "CURRENT SPEED IS WITHIN THE ESTIMATED GRIP LIMIT."
        )

        st.caption(
            "سرعت فعلی در محدوده تخمینی چسبندگی قرار دارد."
        )

    st.divider()

    st.caption(
        "ICA combines a physics-based vehicle dynamics engine "
        "with a Logistic Regression risk estimator."
    )

    st.caption(
        "سامانه ICA موتور تحلیل دینامیک خودرو را با مدل رگرسیون لجستیک "
        "ترکیب می‌کند."
    )


# ==================================================
# QR CODE SECTION
# ==================================================

st.divider()

section_title(
    "06 / TRY ICA ON YOUR PHONE",
    "تجربه ICA روی تلفن همراه"
)

st.write(
    "Enter the public URL of your deployed ICA dashboard "
    "to generate a QR code."
)

st.caption(
    "آدرس عمومی داشبورد را وارد کن تا کد QR ساخته شود."
)

public_url = st.text_input(
    "PUBLIC ICA URL / آدرس عمومی ICA",
    placeholder="https://your-project.streamlit.app"
)

if public_url.strip():
    parsed = urlparse(public_url.strip())

    if parsed.scheme == "https" and parsed.netloc:
        qr_image = make_qr_code(public_url.strip())

        qr_col1, qr_col2 = st.columns([1, 2])

        with qr_col1:
            st.image(
                qr_image,
                caption="SCAN TO OPEN ICA / اسکن برای ورود",
                width=230
            )

        with qr_col2:
            st.success("QR CODE GENERATED / کد QR ساخته شد")

            st.markdown(
                f"[OPEN ICA DASHBOARD / باز کردن داشبورد]({public_url.strip()})"
            )

            st.caption(
                "Anyone with this QR code can open the public dashboard."
            )
    else:
        st.warning(
            "Please enter a valid public HTTPS URL."
            " / لطفاً یک آدرس عمومی معتبر با HTTPS وارد کن."
        )
else:
    st.info(
        "QR code will appear after the dashboard is published online."
        " / بعد از انتشار داشبورد روی اینترنت، QR نمایش داده می‌شود."
    )


# ==================================================
# FOOTER
# ==================================================

st.markdown("""
<div style="
    text-align:center;
    color:#71849b;
    font-size:16px;
    padding:35px 0 15px;
    letter-spacing:2px;
">
    ICA | INTELLIGENT CORNERING ASSISTANT
    <br>
    VEHICLE DYNAMICS & MACHINE LEARNING
</div>
""", unsafe_allow_html=True)
