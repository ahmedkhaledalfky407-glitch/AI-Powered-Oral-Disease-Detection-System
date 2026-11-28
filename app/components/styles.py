from __future__ import annotations

import streamlit as st


def inject_styles() -> None:
    """Inject the rich clinical theme: layered surfaces, motion, and media.

    Presentation only: an off-white blue-grey canvas with a slowly drifting
    aurora glow, gradient cards with layered shadows, animated accents, and
    treatments for the local photographic/illustrated media. Styling is
    scoped to Streamlit's generated keys and re-injected on every rerun.
    """
    st.html(f"""
    <style>
    :root {{
        --ov-bg: #EDF3F7;
        --ov-bg-deep: #DFEAF1;
        --ov-card: #FFFFFF;
        --ov-card-grad: linear-gradient(180deg, #FFFFFF 0%, #FAFCFD 100%);
        --ov-card-hover: #F0F7FB;
        --ov-border: #D5E3EC;
        --ov-border-strong: #B9CFDE;
        --ov-text: #17323E;
        --ov-muted: #5B7284;
        --ov-primary: #1D6FB8;
        --ov-primary-soft: #2E86C9;
        --ov-teal: #0E9594;
        --ov-glow: rgba(29, 111, 184, 0.14);
        --ov-shadow: 0 16px 38px rgba(23, 50, 62, 0.14);
        --ov-shadow-soft: 0 2px 6px rgba(23, 50, 62, 0.06), 0 14px 30px rgba(23, 50, 62, 0.08);
    }}

    /* ---------- Clear, readable base typography ---------- */
    html, body, [data-testid="stAppViewContainer"] {{
        font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        text-rendering: optimizeLegibility;
        letter-spacing: -0.01em;
        color: var(--ov-text);
    }}
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] li {{
        line-height: 1.7;
        font-size: 1rem;
        color: var(--ov-text);
    }}
    h1, h2, h3, h4 {{
        letter-spacing: -0.025em;
        line-height: 1.25;
        color: var(--ov-text);
    }}

    /* ---------- Layered app background with drifting aurora ---------- */
    html, body, [data-testid="stAppViewContainer"] {{
        background: var(--ov-bg);
    }}
    [data-testid="stAppViewContainer"] {{
        background:
            radial-gradient(900px 520px at 0% 0%, var(--ov-glow) 0%, transparent 60%),
            linear-gradient(180deg, var(--ov-bg) 0%, var(--ov-bg-deep) 120%) fixed;
    }}
    [data-testid="stAppViewContainer"]::before {{
        content: "";
        position: fixed;
        inset: -12%;
        z-index: 0;
        pointer-events: none;
        background:
            radial-gradient(560px 380px at 12% 8%, rgba(14, 149, 148, 0.10) 0%, transparent 65%),
            radial-gradient(720px 460px at 88% 22%, rgba(29, 111, 184, 0.13) 0%, transparent 65%),
            radial-gradient(520px 420px at 55% 96%, rgba(91, 155, 213, 0.10) 0%, transparent 65%);
        animation: ovAurora 22s ease-in-out infinite alternate;
    }}
    @keyframes ovAurora {{
        from {{ transform: translate3d(-1.5%, -1%, 0) scale(1); }}
        to {{ transform: translate3d(1.5%, 1.2%, 0) scale(1.05); }}
    }}
    [data-testid="stMain"] {{ position: relative; z-index: 1; }}
    [data-testid="stHeader"] {{
        background: rgba(255, 255, 255, 0.82);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-bottom: 1px solid var(--ov-border);
    }}
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #F6FAFC 0%, #E9F1F6 55%, #E0EBF3 100%);
        border-right: 1px solid var(--ov-border);
    }}
    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(255, 255, 255, 0.78);
        backdrop-filter: blur(6px);
        -webkit-backdrop-filter: blur(6px);
    }}

    /* ---------- Loading splash overlay ---------- */
    .ov-splash {{
        position: fixed;
        inset: 0;
        z-index: 999999;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 14px;
        background: var(--ov-bg-deep);
        animation: ovSplashOut 0.7s ease 1.4s forwards;
        pointer-events: none;
    }}
    .ov-splash::before,
    .ov-splash::after {{
        content: "";
        position: absolute;
        border-radius: 50%;
        filter: blur(60px);
        pointer-events: none;
    }}
    .ov-splash::before {{
        width: 380px;
        height: 380px;
        top: -120px;
        left: -100px;
        background: rgba(29, 111, 184, 0.13);
        animation: ovDrift1 6s ease-in-out infinite alternate;
    }}
    .ov-splash::after {{
        width: 320px;
        height: 320px;
        bottom: -110px;
        right: -80px;
        background: rgba(91, 155, 213, 0.10);
        animation: ovDrift2 7s ease-in-out infinite alternate;
    }}
    @keyframes ovDrift1 {{
        from {{ transform: translate(0, 0) scale(1); }}
        to {{ transform: translate(60px, 40px) scale(1.15); }}
    }}
    @keyframes ovDrift2 {{
        from {{ transform: translate(0, 0) scale(1); }}
        to {{ transform: translate(-50px, -30px) scale(1.1); }}
    }}

    .ov-splash-logo {{
        position: relative;
        width: 78px;
        height: 78px;
        border-radius: 22px;
        background: linear-gradient(135deg, #2E86C9, #1D6FB8);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 0 0 1px rgba(29, 111, 184, 0.18), 0 12px 40px rgba(29, 111, 184, 0.28);
    }}
    .ov-splash-logo::after {{
        content: "";
        position: absolute;
        left: 10px;
        right: 10px;
        top: 12px;
        height: 2px;
        border-radius: 999px;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.95), transparent);
        animation: ovScan 1.9s ease-in-out infinite;
        z-index: 3;
    }}
    @keyframes ovScan {{
        0%, 100% {{ top: 12px; opacity: 0; }}
        18% {{ opacity: 1; }}
        50% {{ top: 62px; opacity: 1; }}
        68% {{ opacity: 0; }}
    }}
    .ov-splash-ecg {{
        margin-top: 4px;
        opacity: 0.9;
    }}
    .ov-splash-ecg path {{
        stroke-dasharray: 340;
        stroke-dashoffset: 340;
        animation: ovEcg 2.3s ease-in-out infinite;
    }}
    @keyframes ovEcg {{
        0% {{ stroke-dashoffset: 340; opacity: 0.25; }}
        45% {{ stroke-dashoffset: 0; opacity: 1; }}
        100% {{ stroke-dashoffset: -340; opacity: 0.25; }}
    }}
    .ov-splash-logo svg {{
        position: relative;
        z-index: 2;
    }}
    .ov-splash-logo::before {{
        content: "";
        position: absolute;
        inset: -10px;
        border-radius: 30px;
        border: 2px solid rgba(29, 111, 184, 0.30);
        animation: ovRing 2.2s cubic-bezier(0.22, 1, 0.36, 1) infinite;
    }}
    @keyframes ovRing {{
        0% {{ transform: scale(0.8); opacity: 1; }}
        100% {{ transform: scale(1.6); opacity: 0; }}
    }}
    .ov-splash-title {{
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        background: linear-gradient(120deg, #2E86C9, #1D6FB8);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        margin-top: 6px;
    }}
    .ov-splash-sub {{
        color: var(--ov-muted);
        font-size: 0.9rem;
        letter-spacing: 0.01em;
    }}
    .ov-splash-bar {{
        width: 200px;
        height: 5px;
        margin-top: 10px;
        border-radius: 999px;
        background: var(--ov-border);
        overflow: hidden;
    }}
    .ov-splash-bar::after {{
        content: "";
        display: block;
        width: 40%;
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, transparent, var(--ov-primary), transparent);
        animation: ovSlide 1.1s ease-in-out infinite;
    }}
    .ov-splash-status {{
        color: var(--ov-muted);
        font-size: 0.8rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        animation: ovStatus 2.4s steps(3) infinite;
    }}
    .ov-splash-status::after {{
        content: "";
        animation: ovDots 1.2s steps(4) infinite;
    }}
    @keyframes ovStatus {{
        0%, 100% {{ opacity: 0.35; }}
        50% {{ opacity: 1; }}
    }}
    @keyframes ovDots {{
        0% {{ content: ""; }}
        25% {{ content: "."; }}
        50% {{ content: ".."; }}
        75% {{ content: "..."; }}
    }}
    @keyframes ovSplashOut {{
        to {{ opacity: 0; visibility: hidden; }}
    }}
    @keyframes ovSlide {{
        0% {{ transform: translateX(-120%); }}
        100% {{ transform: translateX(420%); }}
    }}

    /* ---------- Entrance animation for page content ---------- */
    @keyframes ovFadeInUp {{
        from {{ opacity: 0; transform: translateY(12px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    /* Page transition: fade + slide + a whisper of scale on every navigation */
    @keyframes ovPageIn {{
        from {{ opacity: 0; transform: translateY(14px) scale(0.998); }}
        to {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    /* fill: backwards (not both) so no permanent transform stays on these
       structural containers after the entrance has played. */
    [data-testid="stMain"] {{ animation: ovPageIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards; }}

    /* ---------- Sidebar entrance + live model-status pulse ---------- */
    [data-testid="stSidebar"] {{
        animation: ovSidebarIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
    }}
    @keyframes ovSidebarIn {{
        from {{ opacity: 0; transform: translateX(-10px); }}
        to {{ opacity: 1; transform: translateX(0); }}
    }}
    /* The sidebar's bordered card is the Active-model card: give it a
       breathing glow and a live status dot with an expanding pulse ring. */
    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {{
        position: relative;
        animation: ovFadeInUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both,
                   ovCardBreath 4.5s ease-in-out 1.2s infinite;
    }}
    @keyframes ovCardBreath {{
        0%, 100% {{ box-shadow: var(--ov-shadow-soft); }}
        50% {{ box-shadow: var(--ov-shadow-soft), 0 0 0 3px rgba(29, 111, 184, 0.06), 0 10px 26px rgba(29, 111, 184, 0.12); }}
    }}
    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"]::after {{
        content: "";
        position: absolute;
        top: 12px;
        right: 12px;
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #17B978;
        box-shadow: 0 0 0 0 rgba(23, 185, 120, 0.45);
        animation: ovStatusPulse 2.4s ease-out infinite;
        pointer-events: none;
    }}
    @keyframes ovStatusPulse {{
        0% {{ box-shadow: 0 0 0 0 rgba(23, 185, 120, 0.45); }}
        70% {{ box-shadow: 0 0 0 8px rgba(23, 185, 120, 0); }}
        100% {{ box-shadow: 0 0 0 0 rgba(23, 185, 120, 0); }}
    }}

    /* ---------- Modern interactive cards ---------- */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: var(--ov-card-grad);
        border: 1px solid var(--ov-border);
        border-radius: 14px;
        box-shadow: var(--ov-shadow-soft);
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.22s ease, border-color 0.22s ease, background 0.22s ease;
    }}
    [data-testid="stVerticalBlockBorderWrapper"]:hover {{
        transform: translateY(-3px);
        background: var(--ov-card-hover);
        border-color: var(--ov-border-strong);
        box-shadow: var(--ov-shadow);
    }}

    /* ---------- Staggered entrance for cards and metrics ---------- */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stMetric"] {{
        animation: ovFadeInUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}
    [data-testid="stColumn"]:nth-child(2) [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {{ animation-delay: 0.08s; }}
    [data-testid="stColumn"]:nth-child(3) [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {{ animation-delay: 0.16s; }}
    [data-testid="stColumn"]:nth-child(4) [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {{ animation-delay: 0.24s; }}
    [data-testid="stColumn"]:nth-child(5) [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stColumn"]:nth-child(5) [data-testid="stMetric"] {{ animation-delay: 0.32s; }}
    [data-testid="stColumn"]:nth-child(6) [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stColumn"]:nth-child(6) [data-testid="stMetric"] {{ animation-delay: 0.40s; }}

    /* ---------- Interactive metric tiles ---------- */
    [data-testid="stMetric"] {{
        background: linear-gradient(180deg, #FFFFFF 0%, #F6FAFC 100%);
        border: 1px solid var(--ov-border);
        border-top: 3px solid var(--ov-primary);
        border-radius: 14px;
        padding: 1rem 1.2rem;
        box-shadow: var(--ov-shadow-soft);
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.22s ease, border-color 0.22s ease;
        cursor: pointer;
    }}
    [data-testid="stMetric"]:hover {{
        transform: translateY(-2px);
        border-color: var(--ov-primary);
        box-shadow: var(--ov-shadow), 0 0 0 1px var(--ov-glow);
    }}
    [data-testid="stMetricLabel"] {{
        color: var(--ov-muted);
        font-size: 0.85rem;
        font-weight: 500;
        letter-spacing: 0.02em;
    }}
    [data-testid="stMetricValue"] {{
        color: var(--ov-text);
        font-size: 1.55rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }}

    /* ---------- Hero header (gradient title) ---------- */
    [data-testid="stKey-page_hero"] {{
        padding-bottom: 1rem;
        border-bottom: 1px solid var(--ov-border);
        margin-bottom: 0.4rem;
    }}
    [data-testid="stKey-page_hero"] h3 {{
        background: linear-gradient(120deg, var(--ov-primary), var(--ov-teal), var(--ov-primary-soft), var(--ov-primary));
        background-size: 220% auto;
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        font-weight: 800;
        letter-spacing: -0.03em;
        animation: ovGradientShift 7s ease-in-out infinite alternate;
    }}
    @keyframes ovGradientShift {{
        from {{ background-position: 0% center; }}
        to {{ background-position: 100% center; }}
    }}
    [data-testid="stKey-page_hero"] p {{
        color: var(--ov-muted);
        font-size: 1.02rem;
    }}

    /* ---------- Structured section headers ---------- */
    [data-testid^="stKey-ov_sec_"] h3 {{
        font-size: 1.02rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        padding-bottom: 0.4rem;
        margin-bottom: 0.6rem;
        border-bottom: 1px solid var(--ov-border);
        position: relative;
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }}
    [data-testid^="stKey-ov_sec_"] h3::after {{
        content: "";
        position: absolute;
        left: 0;
        bottom: -1px;
        width: 3rem;
        height: 2px;
        border-radius: 999px;
        background: linear-gradient(90deg, var(--ov-primary), transparent);
    }}
    [data-testid^="stKey-ov_sec_"] p {{
        color: var(--ov-muted);
    }}

    /* ---------- Equal-height cards in grid columns ---------- */
    [data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"] {{
        height: 100%;
    }}

    /* ---------- Interactive buttons ---------- */
    .stButton > button {{
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }}
    .stButton > button:hover {{
        box-shadow: 0 6px 18px var(--ov-glow);
        transform: translateY(-2px);
    }}
    .stButton > button:active {{
        transform: translateY(0) scale(0.98);
    }}
    .stButton > button[kind="primary"] {{
        background: linear-gradient(120deg, var(--ov-primary), var(--ov-primary-soft));
        border: none;
        color: #FFFFFF;
        box-shadow: 0 8px 20px var(--ov-glow);
    }}
    .stButton > button[kind="primary"]:hover {{
        box-shadow: 0 12px 26px var(--ov-glow);
    }}

    /* ---------- File uploader dropzone ---------- */
    [data-testid="stFileUploaderDropzone"] {{
        border: 1.5px dashed var(--ov-border-strong);
        border-radius: 14px;
        background: linear-gradient(180deg, #FFFFFF, #F0F7FB);
        transition: border-color 0.25s ease, background 0.25s ease, box-shadow 0.25s ease;
    }}
    [data-testid="stFileUploaderDropzone"]:hover {{
        border-color: var(--ov-primary);
        box-shadow: 0 8px 22px var(--ov-glow);
    }}

    /* ---------- Page links (quick actions) ---------- */
    .stPageLink a {{
        border-radius: 10px;
        padding: 0.5rem 0.75rem;
        margin-bottom: 0.2rem;
        transition: all 0.2s ease;
    }}
    .stPageLink a:hover {{
        background: var(--ov-card-hover);
        box-shadow: 0 4px 14px var(--ov-glow);
        transform: translateX(3px);
    }}

    /* ---------- Tabs ---------- */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
        border-bottom: 1px solid var(--ov-border);
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }}
    .stTabs [data-baseweb="tab"]:hover {{
        background: var(--ov-card-hover);
    }}

    /* ---------- Progress bars (animated gradient) ---------- */
    .stProgress > div > div > div {{
        border-radius: 999px;
        background: linear-gradient(90deg, var(--ov-primary), var(--ov-teal), var(--ov-primary-soft), var(--ov-primary));
        background-size: 220% 100%;
        animation: ovShimmer 2.6s linear infinite;
    }}
    @keyframes ovShimmer {{
        from {{ background-position: 0% 0; }}
        to {{ background-position: 220% 0; }}
    }}

    /* ---------- Rich media: hero, banners, gallery ---------- */
    [data-testid="stKey-ov_hero_media"],
    [data-testid="stKey-ov_about_media"] {{
        border-radius: 20px;
        overflow: hidden;
        border: 1px solid var(--ov-border);
        box-shadow: var(--ov-shadow);
        line-height: 0;
        animation: ovFadeInUp 0.7s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}
    [data-testid="stKey-ov_hero_media"] img {{
        width: 100%;
        height: 300px;
        object-fit: cover;
        object-position: center 38%;
        display: block;
        /* Mouse parallax: --ov-px/--ov-py are set by the motion layer.
           The constant 1.06 scale keeps edges covered while shifting. */
        transform: translate3d(calc(var(--ov-px, 0) * -10px), calc(var(--ov-py, 0) * -8px), 0) scale(1.06);
        transition: transform 0.45s ease-out;
    }}
    [data-testid="stKey-ov_about_media"] img {{
        width: 100%;
        height: 215px;
        object-fit: cover;
        object-position: center 30%;
        display: block;
        transition: transform 1.4s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    [data-testid="stKey-ov_about_media"]:hover img {{
        transform: scale(1.03);
    }}
    /* ---------- Hero stage: drifting mesh light + periodic scan sweep ---------- */
    [data-testid="stKey-ov_hero_media"] {{
        position: relative;
        --ov-px: 0;
        --ov-py: 0;
    }}
    [data-testid="stKey-ov_hero_media"]::before {{
        content: "";
        position: absolute;
        inset: -6%;
        z-index: 1;
        pointer-events: none;
        background:
            radial-gradient(420px 200px at 18% 20%, rgba(46, 134, 201, 0.20) 0%, transparent 65%),
            radial-gradient(380px 220px at 82% 78%, rgba(14, 149, 148, 0.18) 0%, transparent 65%),
            radial-gradient(300px 160px at 65% 15%, rgba(255, 255, 255, 0.16) 0%, transparent 60%);
        mix-blend-mode: screen;
        animation: ovMeshFloat 12s ease-in-out infinite alternate;
    }}
    @keyframes ovMeshFloat {{
        from {{ transform: translate3d(-1.5%, -1%, 0) scale(1); opacity: 0.75; }}
        to {{ transform: translate3d(1.5%, 1.5%, 0) scale(1.06); opacity: 1; }}
    }}
    [data-testid="stKey-ov_hero_media"]::after {{
        content: "";
        position: absolute;
        left: 0;
        right: 0;
        top: 0;
        height: 11%;
        z-index: 2;
        pointer-events: none;
        background: linear-gradient(180deg, transparent, rgba(120, 200, 255, 0.20) 45%, rgba(255, 255, 255, 0.50) 50%, rgba(120, 200, 255, 0.20) 55%, transparent);
        transform: translateY(-130%);
        animation: ovHeroScan 6.5s ease-in-out infinite;
    }}
    @keyframes ovHeroScan {{
        0%, 55% {{ transform: translateY(-130%); opacity: 0; }}
        62% {{ opacity: 1; }}
        90% {{ transform: translateY(960%); opacity: 1; }}
        97%, 100% {{ transform: translateY(960%); opacity: 0; }}
    }}
    [data-testid="stKey-ov_mission_media"] {{
        border-radius: 12px;
        overflow: hidden;
        line-height: 0;
        margin-bottom: 0.7rem;
        box-shadow: 0 10px 24px rgba(23, 50, 62, 0.12);
    }}
    [data-testid="stKey-ov_mission_media"] img {{
        width: 100%;
        height: 165px;
        object-fit: cover;
        object-position: center 42%;
        display: block;
        transition: transform 1.4s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    [data-testid="stKey-ov_mission_media"]:hover img {{
        transform: scale(1.04);
    }}
    [data-testid="stKey-ov_class_gallery"] [data-testid="stImage"] {{
        border-radius: 14px;
        overflow: hidden;
        line-height: 0;
        border: 1px solid var(--ov-border);
        box-shadow: 0 6px 18px rgba(23, 50, 62, 0.10);
        transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease;
    }}
    [data-testid="stKey-ov_class_gallery"] [data-testid="stImage"]:hover {{
        transform: translateY(-4px);
        box-shadow: var(--ov-shadow);
    }}
    [data-testid="stKey-ov_class_gallery"] img {{
        width: 100%;
        height: 118px;
        object-fit: cover;
        display: block;
        transition: transform 0.9s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    [data-testid="stKey-ov_class_gallery"] [data-testid="stImage"]:hover img {{
        transform: scale(1.07);
    }}
    [data-testid="stKey-ov_class_gallery"] [data-testid="stCaptionContainer"] {{
        text-align: center;
    }}
    [data-testid="stKey-ov_class_gallery"] [data-testid="stCaptionContainer"] p {{
        font-weight: 600;
        color: var(--ov-text);
    }}

    /* ---------- Motion layer: scroll reveal (classes driven by JS) ---------- */
    .ov-reveal {{
        opacity: 0 !important;
        transform: translateY(18px) scale(0.995) !important;
        transition: opacity 0.7s ease, transform 0.7s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .ov-reveal.ov-in {{
        opacity: 1 !important;
        transform: translateY(0) scale(1) !important;
    }}

    /* ---------- Motion layer: pointer tilt (class driven by JS) ---------- */
    .ov-tilt {{ transform-style: preserve-3d; }}
    [data-testid="stKey-ov_class_gallery"] [data-testid="stImage"].ov-tilt {{
        transition: transform 0.12s ease-out, box-shadow 0.3s ease;
    }}
    [data-testid="stVerticalBlockBorderWrapper"].ov-tilt {{
        transition: transform 0.15s ease-out, box-shadow 0.22s ease, border-color 0.22s ease, background 0.22s ease;
    }}
    [data-testid="stKey-ov_class_gallery"] [data-testid="stImage"]:hover {{
        box-shadow: var(--ov-shadow), 0 0 0 1px var(--ov-border-strong), 0 14px 34px rgba(29, 111, 184, 0.22);
    }}

    /* ---------- Motion layer: upload-zone scan sweep + pulse ring ---------- */
    [data-testid="stFileUploaderDropzone"] {{
        position: relative;
        animation: ovDropPulse 3.2s ease-in-out infinite;
    }}
    [data-testid="stFileUploaderDropzone"]::before {{
        content: "";
        position: absolute;
        inset: 0;
        border-radius: inherit;
        pointer-events: none;
        background: linear-gradient(115deg, transparent 32%, rgba(29, 111, 184, 0.08) 46%, rgba(255, 255, 255, 0.45) 50%, rgba(29, 111, 184, 0.08) 54%, transparent 68%);
        background-size: 260% 100%;
        background-position: 130% 0;
        animation: ovDropSheen 3.8s ease-in-out infinite;
    }}
    @keyframes ovDropSheen {{
        0% {{ background-position: 130% 0; }}
        55%, 100% {{ background-position: -130% 0; }}
    }}
    @keyframes ovDropPulse {{
        0%, 100% {{ box-shadow: 0 0 0 0 rgba(29, 111, 184, 0); }}
        50% {{ box-shadow: 0 0 0 4px rgba(29, 111, 184, 0.07), 0 10px 24px rgba(29, 111, 184, 0.10); }}
    }}

    /* ---------- Motion layer: richer progress bars (sweep + glow) ---------- */
    .stProgress > div > div > div {{
        position: relative;
        box-shadow: 0 0 10px rgba(14, 149, 148, 0.35);
    }}
    .stProgress > div > div > div::after {{
        content: "";
        position: absolute;
        inset: 0;
        border-radius: inherit;
        background: linear-gradient(115deg, transparent 30%, rgba(255, 255, 255, 0.50) 50%, transparent 70%);
        background-size: 250% 100%;
        background-position: 130% 0;
        animation: ovBarSweep 2.2s linear infinite;
    }}
    @keyframes ovBarSweep {{
        from {{ background-position: 130% 0; }}
        to {{ background-position: -130% 0; }}
    }}

    /* ---------- Motion layer: alert entrance + waiting-state breathing ---------- */
    [data-testid="stAlert"] {{
        animation: ovFadeInUp 0.5s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}
    [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {{
        animation: ovAlertBreath 3.4s ease-in-out infinite;
    }}
    @keyframes ovAlertBreath {{
        0%, 100% {{ box-shadow: 0 0 0 0 rgba(29, 111, 184, 0); }}
        50% {{ box-shadow: 0 0 0 4px rgba(29, 111, 184, 0.08); }}
    }}

    /* ---------- Motion layer: zero-height host for the injected script ---------- */
    [data-testid="stKey-ov_motion_host"] {{
        height: 0 !important;
        min-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden;
        line-height: 0;
    }}
    [data-testid="stKey-ov_motion_host"] iframe {{
        display: block;
    }}

    /* ---------- Respect reduced motion ---------- */
    @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }}
        /* Scroll-reveal must never hide content for reduced-motion users. */
        .ov-reveal {{
            opacity: 1 !important;
            transform: none !important;
        }}
    }}

    /* ---------- Custom scrollbar ---------- */
    ::-webkit-scrollbar {{ width: 10px; height: 10px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{
        background: var(--ov-border-strong);
        border-radius: 8px;
        border: 2px solid transparent;
        background-clip: content-box;
    }}
    ::-webkit-scrollbar-thumb:hover {{ background: var(--ov-primary); background-clip: content-box; }}
    </style>
    """)


def render_loading_splash() -> None:
    """Render a branded loading splash once per session using a session flag."""
    if st.session_state.get("ov_splash_shown"):
        return
    st.session_state["ov_splash_shown"] = True

    st.html("""
    <div class="ov-splash">
        <div class="ov-splash-logo">
            <svg width="38" height="38" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M12 3c1.6 0 2.6 1.2 2.6 2.8 0 .9-.4 1.7-1 2.2h-3.2c-.6-.5-1-1.3-1-2.2C9.4 4.2 10.4 3 12 3z" fill="white"/>
                <path d="M8.6 10h6.8l-1.4 8.2c-.1.5-.5.8-1 .8h-2c-.5 0-.9-.3-1-.8L8.6 10z" fill="white"/>
            </svg>
        </div>
        <div class="ov-splash-title">Oral Vision</div>
        <svg class="ov-splash-ecg" width="180" height="28" viewBox="0 0 180 28" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M2 14 H50 L61 5 L73 23 L83 14 H116 L127 8 L137 20 L145 14 H178" stroke="#1D6FB8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div class="ov-splash-sub">AI-powered oral disease detection</div>
        <div class="ov-splash-bar"></div>
        <div class="ov-splash-status">Loading dashboard</div>
    </div>
    """)
