"""Shared visual theme: palette, fonts, CSS, and inline SVG icons."""

from __future__ import annotations

PALETTE = {
    "cream": "#F6F1E6",
    "paper": "#FFFDF8",
    "sand": "#EDE7D8",
    "forest": "#22331F",
    "forest_soft": "#2C4230",
    "sage": "#8FA98C",
    "sage_dark": "#5E7A5A",
    "orange": "#E8763A",
    "orange_dark": "#D9692F",
    "clay": "#B4452F",
    "muted": "#6E6A5E",
    "border": "#E4DCC9",
    "green": "#3F7A4E",
}

_ICON_ATTRS = (
    'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
    'stroke-linejoin="round" width="24" height="24"'
)

ICONS: dict[str, str] = {
    "book": f'<svg {_ICON_ATTRS}><path d="M4 5a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v15l-3.5-2-3.5 2-3.5-2L4 20V5z"/><path d="M8 7h6"/><path d="M8 11h6"/></svg>',
    "shield": f'<svg {_ICON_ATTRS}><path d="M12 3l7 3v6c0 4.2-3 7.3-7 9-4-1.7-7-4.8-7-9V6l7-3z"/><path d="M9 12l2 2 4-4"/></svg>',
    "compass": f'<svg {_ICON_ATTRS}><circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5 5-2z"/></svg>',
    "clock": f'<svg {_ICON_ATTRS}><circle cx="12" cy="12" r="9"/><path d="M12 7.5V12l3 2"/></svg>',
    "pause": f'<svg {_ICON_ATTRS}><circle cx="12" cy="12" r="9"/><path d="M9 9v6"/><path d="M15 9v6"/></svg>',
    "code": f'<svg {_ICON_ATTRS}><path d="M8 8l-4 4 4 4"/><path d="M16 8l4 4-4 4"/><path d="M13.5 6l-3 12"/></svg>',
}

CSS = """
<style>
/* Self-hosted fonts (app/static/fonts, served at /app/static/fonts). */
@font-face {
  font-family: 'Cormorant Garamond';
  font-style: normal;
  font-weight: 400 700;
  font-display: swap;
  src: url('/app/static/fonts/cormorant-garamond-var-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'Cormorant Garamond';
  font-style: normal;
  font-weight: 400 700;
  font-display: swap;
  src: url('/app/static/fonts/cormorant-garamond-var-latin-ext.woff2') format('woff2');
  unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;
}
@font-face {
  font-family: 'Cormorant Garamond';
  font-style: italic;
  font-weight: 400 700;
  font-display: swap;
  src: url('/app/static/fonts/cormorant-garamond-var-italic-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'Cormorant Garamond';
  font-style: italic;
  font-weight: 400 700;
  font-display: swap;
  src: url('/app/static/fonts/cormorant-garamond-var-italic-latin-ext.woff2') format('woff2');
  unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;
}
@font-face {
  font-family: 'Source Sans 3';
  font-style: normal;
  font-weight: 400 700;
  font-display: swap;
  src: url('/app/static/fonts/source-sans-3-var-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'Source Sans 3';
  font-style: normal;
  font-weight: 400 700;
  font-display: swap;
  src: url('/app/static/fonts/source-sans-3-var-latin-ext.woff2') format('woff2');
  unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;
}
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url('/app/static/fonts/ibm-plex-mono-400-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url('/app/static/fonts/ibm-plex-mono-400-latin-ext.woff2') format('woff2');
  unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;
}
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 500;
  font-display: swap;
  src: url('/app/static/fonts/ibm-plex-mono-500-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 500;
  font-display: swap;
  src: url('/app/static/fonts/ibm-plex-mono-500-latin-ext.woff2') format('woff2');
  unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;
}
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 600;
  font-display: swap;
  src: url('/app/static/fonts/ibm-plex-mono-600-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 600;
  font-display: swap;
  src: url('/app/static/fonts/ibm-plex-mono-600-latin-ext.woff2') format('woff2');
  unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;
}

:root {
  --ri-cream: #F6F1E6;
  --ri-paper: #FFFDF8;
  --ri-sand: #EDE7D8;
  --ri-forest: #22331F;
  --ri-forest-soft: #2C4230;
  --ri-sage: #8FA98C;
  --ri-sage-dark: #5E7A5A;
  --ri-orange: #E8763A;
  --ri-orange-dark: #D9692F;
  --ri-clay: #B4452F;
  --ri-muted: #6E6A5E;
  --ri-border: #E4DCC9;
  --ri-green: #3F7A4E;

  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 24px;
  --space-6: 32px;
  --space-7: 48px;
  --space-8: 64px;

  --radius-sm: 12px;
  --radius-md: 16px;
  --radius-lg: 22px;
  --radius-xl: 28px;

  --fs-xs: .74rem;
  --fs-sm: .86rem;
  --fs-base: .98rem;
  --fs-lg: 1.18rem;
  --fs-xl: clamp(1.65rem, 2.6vw, 2.25rem);
  --fs-display: clamp(2.5rem, 4.6vw, 3.5rem);
}

html, body, .stApp, [data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"],
p, li, label, button, input, textarea, select, [data-testid="stMetricValue"] {
  font-family: 'Source Sans 3', -apple-system, 'Segoe UI', sans-serif;
  -webkit-font-smoothing: antialiased;
}
h1, h2, .ri-display, .ri-hero h1, .ri-landing h1, .ri-block-head h2,
.ri-appbar-title, .ri-artcard-q, .ri-nav-name, .ri-band-value, .ri-step-num,
.ri-chat-empty-title, .ri-answer-text {
  font-family: 'Cormorant Garamond', Georgia, 'Times New Roman', serif;
  letter-spacing: -.01em;
}
.ri-brand-sub, .ri-side-label, .ri-eyebrow, .ri-section-title, .ri-appbar-eyebrow,
.ri-stat-label, .ri-answer-label, .ri-artcard-head, .ri-artcard-a b, .ri-hero-kicker,
.ri-band-label, .ri-pill, .ri-score, .ri-evidence-meta, .ri-trace-meta,
.ri-topnav-links, .ri-mono {
  font-family: 'IBM Plex Mono', 'SFMono-Regular', Consolas, monospace;
}

.stApp { background: var(--ri-cream); }
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display: none !important; }
button[data-testid="stExpandSidebarButton"] { visibility: visible !important; }
.block-container { width: 100%; max-width: min(100%, 1440px); margin: 0 auto; padding-top: .4rem; padding-bottom: 6rem; padding-inline: clamp(.8rem, 2.4vw, 2rem); }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #22331F 0%, #2C4230 100%);
  border-right: 1px solid rgba(255,255,255,0.06);
}
@media (min-width: 901px) {
  section[data-testid="stSidebar"] { width: 260px !important; min-width: 260px !important; }
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #F6F1E6 !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background: var(--ri-paper); border-radius: var(--radius-sm); border-color: rgba(255,255,255,0.18);
}
section[data-testid="stSidebar"] [data-baseweb="select"] * { color: var(--ri-forest) !important; }
section[data-testid="stSidebar"] input {
  background: var(--ri-paper) !important; color: var(--ri-forest) !important; border-radius: var(--radius-sm);
}
section[data-testid="stSidebar"] [data-testid="stNumberInput"] button {
  background: var(--ri-sand); color: var(--ri-forest);
}
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.12); margin: var(--space-4) 0; }
section[data-testid="stSidebar"] .stButton > button {
  background: rgba(255,255,255,0.08); color: #F6F1E6; border-color: rgba(255,255,255,0.18);
  min-height: 0; padding: .45rem .6rem; text-align: center; box-shadow: none;
  font-size: .82rem; white-space: nowrap;
}
section[data-testid="stSidebar"] [role="radiogroup"] label,
section[data-testid="stSidebar"] [role="radiogroup"] label p,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
  font-size: .86rem !important; white-space: nowrap;
}
section[data-testid="stSidebar"] .stButton > button:hover {
  background: rgba(255,255,255,0.16); border-color: var(--ri-orange); color: #FFFDF8;
}

/* ---------- Thin app topbar ---------- */
.st-key-app_topbar {
  position: sticky; top: 0; z-index: 90;
  background: var(--ri-cream);
  border-bottom: 1px solid var(--ri-border);
  padding: .2rem 0 .45rem;
  margin: 0 0 .35rem;
}
.st-key-app_topbar [data-testid="stHorizontalBlock"] {
  flex-wrap: nowrap; align-items: center; gap: .5rem;
}
.st-key-app_topbar [data-testid="stHorizontalBlock"] > div { min-width: 0; }
.ri-topbar-brand { display: flex; align-items: center; gap: .55rem; color: var(--ri-forest); }
.ri-topbar-brand b { font-size: 1.02rem; font-weight: 700; letter-spacing: -.01em; white-space: nowrap; }
.ri-topbar-logo {
  width: 30px; height: 30px; border-radius: 9px; background: var(--ri-forest);
  color: var(--ri-cream); display: inline-flex; align-items: center; justify-content: center;
}
.ri-topbar-logo svg { width: 17px; height: 17px; }
.ri-topbar-status {
  display: flex; align-items: center; justify-content: flex-end; gap: .4rem;
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .62rem;
  color: var(--ri-muted); white-space: nowrap;
}
.ri-status-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
.ri-status-dot.is-online { background: var(--ri-green); box-shadow: 0 0 0 3px rgba(63,122,78,.12); }
.ri-status-dot.is-local { background: var(--ri-sage); box-shadow: 0 0 0 3px rgba(143,169,140,.14); }
.ri-topbar-mode {
  background: #F8F3E8; border: 1px solid var(--ri-border);
  border-radius: 999px; padding: 1px 7px; color: var(--ri-sage-dark);
  text-transform: uppercase; letter-spacing: .05em;
}
.st-key-app_topbar .stButton > button {
  min-height: 0; padding: .3rem .55rem; font-size: .74rem; white-space: nowrap;
  border-radius: 999px;
}
.st-key-app_topbar button[role="radio"] {
  min-height: 0; font-size: .78rem; padding: .25rem .8rem;
}

.ri-brand { display: flex; gap: var(--space-3); align-items: center; margin: 0 0 var(--space-3); }
.ri-brand .ri-logo {
  width: 44px; height: 44px; border-radius: var(--radius-sm); background: var(--ri-orange);
  display: flex; align-items: center; justify-content: center; color: #fff;
  box-shadow: 0 6px 18px rgba(232,118,58,.30);
}
.ri-brand .ri-logo svg { width: 24px; height: 24px; }
.ri-brand-title { font-weight: 800; font-size: .95rem; line-height: 1.1; color: #FFFDF8; }
.ri-brand-sub { font-size: .58rem; color: #C9C2AE; letter-spacing: .12em; text-transform: uppercase; }
.ri-chiprow { display: flex; flex-wrap: wrap; gap: var(--space-2); margin: var(--space-3) 0; }
.ri-chip {
  background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.14);
  color: #F6F1E6; border-radius: 999px; padding: var(--space-1) var(--space-3); font-size: var(--fs-xs);
}
.ri-side-label {
  font-size: .64rem; letter-spacing: .16em; text-transform: uppercase;
  color: #C9C2AE !important; font-weight: 800; margin: var(--space-2) 0;
}
.ri-side-note { font-size: var(--fs-xs); color: #C9C2AE !important; line-height: 1.5; }

/* ---------- Chat app bar ---------- */
.ri-appbar {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-5);
  background: var(--ri-paper); border: 1px solid var(--ri-border);
  border-radius: var(--radius-lg); padding: var(--space-4) var(--space-5);
  margin-bottom: var(--space-5); box-shadow: 0 10px 30px rgba(34,51,31,.06);
}
.ri-appbar-eyebrow {
  font-size: .64rem; letter-spacing: .16em; text-transform: uppercase;
  color: var(--ri-sage-dark); font-weight: 800;
}
.ri-appbar-title { font-size: clamp(1.5rem, 2.2vw, 1.95rem); font-weight: 600; color: var(--ri-forest); margin: .1rem 0 .15rem; }
.ri-appbar-sub { font-size: var(--fs-sm); color: var(--ri-muted); }
.ri-appbar-chips { display: flex; gap: var(--space-2); flex-wrap: wrap; justify-content: flex-end; }
.ri-pill-hero {
  background: var(--ri-cream); border: 1px solid var(--ri-border); color: var(--ri-forest);
  border-radius: 999px; padding: var(--space-1) var(--space-3); font-size: var(--fs-xs); font-weight: 600;
}
.ri-pill-hero.ri-accent { background: var(--ri-orange); border-color: var(--ri-orange); color: #fff; }

.ri-section-title {
  font-size: .68rem; letter-spacing: .14em; text-transform: uppercase;
  color: var(--ri-sage-dark); font-weight: 800; margin: var(--space-4) 0 var(--space-2);
}

/* ---------- Buttons / pills ---------- */
.stButton > button {
  background: var(--ri-paper); color: var(--ri-forest); border: 1px solid var(--ri-border);
  border-radius: var(--radius-md); padding: var(--space-3) var(--space-4); font-weight: 650;
  text-align: center; white-space: normal; line-height: 1.25;
  box-shadow: 0 4px 14px rgba(34,51,31,.04); transition: all .15s ease;
}
.stButton > button:hover {
  border-color: var(--ri-orange); color: var(--ri-forest); transform: translateY(-1px);
  box-shadow: 0 10px 24px rgba(232,118,58,.16);
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
  background: var(--ri-orange) !important; color: #fff !important; border: none !important;
  border-radius: 999px !important; min-height: 0 !important; padding: var(--space-2) var(--space-5) !important;
  font-weight: 700 !important; text-align: center !important;
  box-shadow: 0 14px 30px rgba(232,118,58,.30) !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
  background: var(--ri-orange-dark) !important; color: #fff !important;
}

[data-testid="stPills"] { gap: var(--space-2); }
[data-testid="stPills"] button {
  background: var(--ri-paper); color: var(--ri-forest); border: 1px solid var(--ri-border);
  border-radius: 999px; font-weight: 600; font-size: var(--fs-sm);
  padding: var(--space-1) var(--space-3); box-shadow: none;
}
[data-testid="stPills"] button:hover { border-color: var(--ri-orange); color: var(--ri-forest); }
[data-testid="stPills"] button[aria-pressed="true"],
[data-testid="stPills"] button[aria-selected="true"],
[data-testid="stPills"] button[kind="pillsActive"] {
  background: var(--ri-orange); color: #fff; border-color: var(--ri-orange);
}

/* ---------- Composer ---------- */
[data-testid="stForm"] {
  background: var(--ri-paper); border: 1px solid var(--ri-border); border-radius: var(--radius-lg);
  padding: var(--space-4); box-shadow: 0 10px 30px rgba(34,51,31,.06);
}
[data-testid="stForm"] textarea {
  background: var(--ri-paper); border-radius: var(--radius-md); border: 1px solid var(--ri-border);
  color: var(--ri-forest);
}
[data-testid="stForm"] textarea:focus {
  border-color: var(--ri-orange); box-shadow: 0 0 0 3px rgba(232,118,58,.15);
}
[data-testid="stFormSubmitButton"] button {
  background: var(--ri-orange) !important; color: #fff !important; border: none !important;
  border-radius: 999px !important; min-height: 0 !important; font-weight: 700 !important;
  box-shadow: 0 10px 24px rgba(232,118,58,.28) !important; text-align: center !important;
}
[data-testid="stFormSubmitButton"] button:hover { background: var(--ri-orange-dark) !important; }

/* Chat composer as a floating pill, fixed above the page bottom */
[data-testid="stChatInput"] {
  position: fixed !important;
  bottom: 1rem;
  left: calc(50% + 130px);
  transform: translateX(-50%);
  width: min(960px, calc(100vw - 320px));
  z-index: 100;
  padding: 0 !important;
}
[data-testid="stChatInput"] > div {
  background: var(--ri-paper) !important;
  border: 1px solid var(--ri-border) !important;
  border-radius: 999px !important;
  padding: .4rem .45rem .4rem 1.1rem !important;
  box-shadow: 0 16px 38px rgba(34,51,31,.12) !important;
  min-height: 52px;
}
[data-testid="stChatInput"] > div:focus-within {
  border-color: var(--ri-orange) !important;
  box-shadow: 0 0 0 3px rgba(232,118,58,.14), 0 16px 38px rgba(34,51,31,.14) !important;
}
[data-testid="stChatInputTextArea"] { font-size: .95rem !important; }
[data-testid="stChatInputSubmitButton"] {
  background: var(--ri-orange) !important; color: #fff !important;
  border-radius: 50% !important; min-height: 0 !important;
  width: 36px !important; height: 36px !important;
}
[data-testid="stChatInputSubmitButton"]:hover { background: var(--ri-orange-dark) !important; }
[data-testid="stChatInputSubmitButton"] svg { fill: #fff !important; color: #fff !important; }

/* ---------- Results ---------- */
.ri-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--space-3); margin: var(--space-4) 0; }
.ri-stat {
  background: var(--ri-paper); border: 1px solid var(--ri-border); border-radius: var(--radius-md);
  padding: var(--space-3) var(--space-4); box-shadow: 0 6px 18px rgba(34,51,31,.05);
}
.ri-stat-label {
  font-size: .64rem; letter-spacing: .08em; text-transform: uppercase;
  color: var(--ri-muted); font-weight: 800;
}
.ri-stat-value { font-size: 1.25rem; font-weight: 800; color: var(--ri-forest); margin-top: var(--space-1); }
.ri-stat-accent { background: linear-gradient(135deg, #FBEBDD, #F7DCC6); border-color: #F0C6A6; }

.ri-answer { border-radius: var(--radius-lg); padding: var(--space-5); margin: var(--space-4) 0 0; border: 1px solid var(--ri-border); }
.ri-answer.ri-success { background: linear-gradient(135deg,#F4F8EF,#EAF1E2); border-color:#C9DBBB; }
.ri-answer.ri-abstain { background: linear-gradient(135deg,#FBF0EC,#F6DFD6); border-color:#E7C2B4; }
.ri-answer-label { font-size: .64rem; letter-spacing: .16em; text-transform: uppercase; font-weight: 800; }
.ri-success .ri-answer-label { color: var(--ri-green); }
.ri-abstain .ri-answer-label { color: var(--ri-clay); }
.ri-answer-text { font-size: clamp(1.5rem, 2.4vw, 1.95rem); font-weight: 600; color: var(--ri-forest); margin: var(--space-1) 0; max-width: 60ch; }
.ri-answer-meta { font-size: var(--fs-sm); color: var(--ri-muted); }

.ri-note {
  background: #FFF6E8; border: 1px solid #F0D9B5; border-radius: var(--radius-md);
  padding: var(--space-2) var(--space-3); color: #7A5A28; font-size: var(--fs-sm); margin: var(--space-3) 0;
}

.ri-claim { background: var(--ri-paper); border: 1px solid var(--ri-border); border-radius: var(--radius-md); padding: var(--space-3) var(--space-4); margin: var(--space-2) 0; display: flex; gap: var(--space-3); align-items: flex-start; }
.ri-claim-text { color: var(--ri-forest); font-weight: 600; }
.ri-claim-meta { color: var(--ri-muted); font-size: var(--fs-xs); margin-top: var(--space-1); }
.ri-pill { border-radius: 999px; padding: var(--space-1) var(--space-3); font-size: .64rem; font-weight: 800; text-transform: uppercase; letter-spacing: .06em; white-space: nowrap; }
.ri-pill-supported { background: #DCEAD6; color: #2F6339; }
.ri-pill-refuted { background: #F6D9D1; color: #8F2F1D; }
.ri-pill-dropped { background: #ECE7DA; color: var(--ri-muted); }
.ri-pill-abstain { background: #F7DCC6; color: #9A4B1E; }

.ri-evidence-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: var(--space-3); align-items: start; }
.ri-evidence { background: var(--ri-paper); border: 1px solid var(--ri-border); border-radius: var(--radius-md); padding: var(--space-4); box-shadow: 0 6px 18px rgba(34,51,31,.04); }
.ri-evidence-head { display: flex; justify-content: space-between; gap: var(--space-2); align-items: center; margin-bottom: var(--space-2); }
.ri-year { background: var(--ri-forest); color: var(--ri-cream); border-radius: 999px; padding: 2px var(--space-3); font-size: var(--fs-xs); font-weight: 800; }
.ri-score { font-size: var(--fs-xs); color: var(--ri-muted); }
.ri-evidence-title { font-weight: 750; color: var(--ri-forest); font-size: var(--fs-sm); }
.ri-evidence-meta { font-size: var(--fs-xs); color: var(--ri-muted); margin: var(--space-1) 0 var(--space-2); }
.ri-evidence-snippet { font-size: var(--fs-sm); color: #4A463C; line-height: 1.5; background: #F8F3E8; border-radius: var(--radius-sm); padding: var(--space-2) var(--space-3); max-height: 150px; overflow: auto; white-space: pre-wrap; }

.ri-timeline { list-style: none; margin: var(--space-2) 0; padding: 0; }
.ri-timeline li { position: relative; padding: var(--space-1) 0 var(--space-2) var(--space-5); border-left: 2px dashed #D8D0BD; margin-left: var(--space-2); }
.ri-timeline li:last-child { border-left-color: transparent; }
.ri-dot { position: absolute; left: -.55rem; top: .5rem; width: .8rem; height: .8rem; border-radius: 50%; background: var(--ri-orange); border: 2px solid var(--ri-cream); }
.ri-trace-text { color: var(--ri-forest); font-size: var(--fs-sm); }
.ri-trace-meta { color: var(--ri-muted); font-size: var(--fs-xs); margin-top: 2px; }

[data-testid="stExpander"] { border: 1px solid var(--ri-border) !important; border-radius: var(--radius-md) !important; background: var(--ri-paper); }
section[data-testid="stSidebar"] [data-testid="stExpander"] {
  background: rgba(255,255,255,0.06) !important;
  border-color: rgba(255,255,255,0.18) !important;
}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary span,
section[data-testid="stSidebar"] [data-testid="stExpander"] p,
section[data-testid="stSidebar"] [data-testid="stExpander"] div {
  color: #F6F1E6 !important;
}

/* ---------- Landing ---------- */
.ri-nav {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-5);
  padding-bottom: var(--space-4); border-bottom: 1px solid var(--ri-border); margin-bottom: var(--space-2);
}
.ri-nav-brand { display: flex; align-items: center; gap: var(--space-3); }
.ri-nav-brand .ri-logo {
  width: 40px; height: 40px; border-radius: var(--radius-sm); background: var(--ri-forest); color: var(--ri-cream);
  display: flex; align-items: center; justify-content: center;
}
.ri-nav-brand .ri-logo svg { width: 22px; height: 22px; }
.ri-nav-name { font-weight: 600; font-size: 1.3rem; color: var(--ri-forest); }
.ri-nav-links { display: flex; gap: var(--space-5); color: var(--ri-muted); font-size: var(--fs-sm); font-weight: 600; }
.ri-nav-links span { cursor: default; }

.ri-landing-hero {
  position: relative; overflow: hidden; display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, .95fr);
  gap: clamp(1.5rem, 4vw, 3rem); align-items: center;
  padding: clamp(1.5rem, 4vw, 2.75rem);
  background: linear-gradient(120deg, #FFFDF8 0%, #F4EDDC 62%, #EDE3CC 100%);
  border: 1px solid var(--ri-border); border-radius: var(--radius-xl);
  box-shadow: 0 18px 48px rgba(34,51,31,.08);
  margin: var(--space-4) 0 0;
}
.ri-hero-hint {
  text-align: center; color: var(--ri-muted); font-size: var(--fs-xs);
  margin: var(--space-2) 0 var(--space-5);
}
.ri-eyebrow {
  display: inline-flex; align-items: center; gap: var(--space-2); font-size: var(--fs-xs);
  letter-spacing: .18em; text-transform: uppercase; color: var(--ri-sage-dark);
  font-weight: 800; margin-bottom: var(--space-3);
}
.ri-eyebrow .ri-dotline { width: 26px; height: 2px; background: var(--ri-orange); display: inline-block; }
.ri-landing h1 { font-size: var(--fs-display); line-height: 1.02; margin: 0 0 var(--space-4); color: var(--ri-forest); letter-spacing: -.02em; }
.ri-landing h1 em { font-style: italic; color: var(--ri-sage-dark); }
.ri-lead { font-size: 1.02rem; line-height: 1.65; color: var(--ri-muted); max-width: 34rem; margin: 0 0 var(--space-5); }
.ri-trust { display: flex; gap: var(--space-4); flex-wrap: wrap; color: var(--ri-forest); font-size: var(--fs-sm); font-weight: 600; }
.ri-trust span { display: inline-flex; align-items: center; gap: var(--space-1); }
.ri-trust svg { width: 16px; height: 16px; color: var(--ri-sage-dark); }

.ri-hero-art { position: relative; z-index: 1; display: flex; justify-content: center; width: 100%; }
.ri-artcard {
  width: 100%; max-width: min(440px, 100%); background: var(--ri-paper); border: 1px solid var(--ri-border);
  border-radius: var(--radius-xl); padding: clamp(1rem, 2.4vw, 1.5rem);
  box-shadow: 0 30px 60px rgba(34,51,31,.14);
}
.ri-artcard-head { display: flex; align-items: center; gap: var(--space-2); font-size: var(--fs-xs); color: var(--ri-muted); font-weight: 700; text-transform: uppercase; letter-spacing: .1em; }
.ri-artcard-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--ri-green); }
.ri-artcard-q { font-size: 1.12rem; color: var(--ri-forest); margin: var(--space-3) 0 var(--space-4); line-height: 1.3; }
.ri-artcard-a { background: linear-gradient(135deg,#F4F8EF,#EAF1E2); border: 1px solid #C9DBBB; border-radius: var(--radius-md); padding: var(--space-3); }
.ri-artcard-a b { display: block; font-size: .62rem; letter-spacing: .14em; text-transform: uppercase; color: var(--ri-green); margin-bottom: 2px; }
.ri-artcard-a span { font-weight: 700; color: var(--ri-forest); }
.ri-artcard-src { margin-top: var(--space-3); font-size: var(--fs-xs); color: var(--ri-muted); }
.ri-artcard-src b { color: var(--ri-forest); }

.ri-stats-band {
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--space-4);
  background: var(--ri-forest); border-radius: var(--radius-xl);
  padding: clamp(1.5rem, 3vw, 2.25rem) clamp(1.25rem, 3vw, 2.25rem);
  margin: var(--space-6) 0 var(--space-7); box-shadow: 0 24px 50px rgba(34,51,31,.16);
}
.ri-band-item { padding-left: var(--space-4); border-left: 1px solid rgba(255,255,255,.14); }
.ri-band-item:first-child { border-left: none; padding-left: 0; }
.ri-band-value { font-size: 2.1rem; font-weight: 600; color: var(--ri-cream); line-height: 1; }
.ri-band-label { font-size: var(--fs-xs); letter-spacing: .1em; text-transform: uppercase; color: #BFC9B4; margin-top: var(--space-1); }

.ri-block { margin: var(--space-7) 0; }
.ri-block-head { max-width: 640px; margin-bottom: var(--space-5); }
.ri-block-head h2 { font-size: var(--fs-xl); font-weight: 600; color: var(--ri-forest); margin: var(--space-1) 0 var(--space-2); }
.ri-block-head p { color: var(--ri-muted); margin: 0; line-height: 1.6; }

.ri-feature-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-4); align-items: stretch; }
.ri-feature { display: flex; flex-direction: column; background: var(--ri-paper); border: 1px solid var(--ri-border); border-radius: var(--radius-lg); padding: var(--space-5); box-shadow: 0 8px 24px rgba(34,51,31,.05); }
.ri-feature-icon { width: 46px; height: 46px; border-radius: var(--radius-sm); background: #F1EAD8; color: var(--ri-sage-dark); display: flex; align-items: center; justify-content: center; margin-bottom: var(--space-3); }
.ri-feature:nth-child(2n) .ri-feature-icon { background: #FBEBDD; color: var(--ri-orange-dark); }
.ri-feature:nth-child(3n) .ri-feature-icon { background: #E7EFE4; color: var(--ri-green); }
.ri-feature-title { font-weight: 800; color: var(--ri-forest); font-size: 1rem; margin-bottom: var(--space-1); }
.ri-feature-text { color: var(--ri-muted); font-size: var(--fs-sm); line-height: 1.55; flex: 1; }

.ri-steps { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-4); }
.ri-step { border-top: 2px solid var(--ri-border); padding-top: var(--space-4); }
.ri-step-num { font-size: 2.3rem; color: var(--ri-sage); line-height: 1; }
.ri-step-title { font-weight: 800; color: var(--ri-forest); margin: var(--space-2) 0 var(--space-1); }
.ri-step-text { color: var(--ri-muted); font-size: var(--fs-sm); line-height: 1.55; }

.ri-cta-band {
  position: relative; overflow: hidden; background: linear-gradient(120deg, #2C4230, #22331F);
  border-radius: var(--radius-xl);
  margin: var(--space-7) 0 var(--space-3);
  padding: var(--space-7) var(--space-6) var(--space-6); text-align: center;
}
.ri-cta-band:before {
  content: ""; position: absolute; right: -80px; top: -80px; width: 260px; height: 260px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(232,118,58,.32), rgba(232,118,58,0) 70%);
}
.ri-cta-band h2 { font-size: var(--fs-xl); color: var(--ri-cream); margin: 0 0 var(--space-2); position: relative; }
.ri-cta-band p { color: #C9C2AE; margin: 0; position: relative; }

.ri-footer { margin-top: var(--space-7); text-align: center; color: var(--ri-muted); font-size: var(--fs-xs); line-height: 1.6; }

/* ---------- Chat ---------- */
.ri-chat-empty {
  padding: clamp(1.4rem, 4vw, 3rem) 0 .6rem;
  margin: 0 0 1rem;
}
.ri-chat-empty-title {
  font-family: 'Cormorant Garamond', Georgia, 'Times New Roman', serif;
  font-size: clamp(2.2rem, 4vw, 3.2rem); font-weight: 600; line-height: 1;
  color: var(--ri-forest); letter-spacing: -.015em; margin: 0;
}

.ri-user-row { display: flex; justify-content: flex-end; margin: var(--space-4) 0 var(--space-1); }
.ri-user-bubble {
  background: var(--ri-forest); color: var(--ri-cream);
  border-radius: 18px 18px 4px 18px; padding: var(--space-3) var(--space-4);
  max-width: min(82%, 46rem); line-height: 1.5; font-weight: 600;
  overflow-wrap: anywhere; box-shadow: 0 8px 22px rgba(34,51,31,.12);
}
.ri-user-meta { text-align: right; font-size: var(--fs-xs); color: var(--ri-muted); margin: 0 0 var(--space-3); }

[data-testid="stChatMessage"] {
  background: var(--ri-paper); border: 1px solid var(--ri-border);
  border-radius: var(--radius-lg); padding: var(--space-4);
  box-shadow: 0 8px 24px rgba(34,51,31,.05); margin-bottom: var(--space-4);
}
[data-testid="stChatMessage"] .ri-answer {
  border: 0; border-left: 3px solid var(--ri-sage); border-radius: 0;
  padding: var(--space-1) 0 var(--space-1) var(--space-3);
  margin: 0; background: transparent;
}
[data-testid="stChatMessage"] .ri-answer.ri-abstain { border-left-color: var(--ri-clay); }
.ri-msg-meta {
  font-size: var(--fs-xs); color: var(--ri-muted); letter-spacing: .02em;
  font-weight: 650; margin-bottom: var(--space-2);
}

/* CTA orange is darkened for readable white text (WCAG AA). */
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"],
[data-testid="stFormSubmitButton"] button {
  background: #B8501F !important; color: #fff !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover,
[data-testid="stFormSubmitButton"] button:hover { background: #9A3E1A !important; }
.ri-pill-hero.ri-accent { background: #B8501F; border-color: #B8501F; color: #fff; }

/* ---------- Landing v2: editorial hero ---------- */
.ri-topnav { margin: 0 0 1.15rem; }
.ri-topnav-inner {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-4);
  background: rgba(255,253,248,.9); backdrop-filter: blur(14px);
  border: 1px solid rgba(34,51,31,.10); border-radius: 999px;
  padding: .45rem .5rem .45rem .8rem; box-shadow: 0 14px 36px rgba(34,51,31,.09);
}
.ri-topnav-brand,
.ri-topnav-brand:visited { display: flex; align-items: center; gap: .6rem; color: var(--ri-forest) !important; text-decoration: none !important; }
.ri-topnav-brand .ri-logo {
  width: 36px; height: 36px; border-radius: 11px; background: var(--ri-forest);
  color: var(--ri-cream); display: flex; align-items: center; justify-content: center;
}
.ri-topnav-brand .ri-logo svg { width: 19px; height: 19px; }
.ri-topnav-brand b { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 1.18rem; font-weight: 600; letter-spacing: -.01em; color: var(--ri-forest) !important; }
.ri-topnav-links { display: flex; align-items: center; gap: clamp(1rem, 3vw, 2rem); }
.ri-topnav-links a { color: var(--ri-muted) !important; text-decoration: none !important; font-size: .8rem; font-weight: 650; }
.ri-topnav-links a:hover { color: var(--ri-forest); }
.ri-topnav-cta {
  display: inline-flex; align-items: center; gap: .35rem; text-decoration: none;
  background: var(--ri-forest); color: var(--ri-cream) !important;
  border-radius: 999px; padding: .55rem .95rem; font-size: .78rem; font-weight: 700;
  box-shadow: 0 8px 20px rgba(34,51,31,.18);
}
.ri-topnav-cta:hover { background: var(--ri-forest-soft); }

.ri-hero {
  position: relative; overflow: hidden; border-radius: 30px; min-height: min(650px, 70vh);
  background-color: var(--ri-forest);
  background-image:
    linear-gradient(100deg, rgba(14,26,15,.94) 0%, rgba(14,26,15,.78) 36%, rgba(14,26,15,.28) 68%, rgba(14,26,15,.08) 100%),
    url('/app/static/hero.jpg');
  background-size: cover; background-position: center;
  box-shadow: 0 30px 70px rgba(34,51,31,.22);
}
.ri-hero::after {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(120% 120% at 12% 18%, rgba(232,118,58,.18), transparent 55%);
}
.ri-hero-inner {
  position: relative; z-index: 2; display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(280px, .85fr);
  gap: clamp(1.5rem, 4vw, 3rem); align-items: end;
  min-height: inherit; padding: clamp(1.6rem, 4.5vw, 3.4rem);
}
.ri-hero-copy { color: #FFFDF8; max-width: 42rem; padding-bottom: clamp(3.6rem, 8vw, 6rem); }
.ri-hero-kicker {
  display: inline-flex; align-items: center; gap: .45rem;
  background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.22);
  color: #EDE8DB; border-radius: 999px; padding: .35rem .7rem;
  font-size: .63rem; letter-spacing: .13em; text-transform: uppercase; font-weight: 800;
}
.ri-hero h1 {
  font-family: 'Cormorant Garamond', Georgia, 'Times New Roman', serif;
  font-size: clamp(2.9rem, 5.8vw, 4.9rem); font-weight: 600; line-height: .94;
  letter-spacing: -.02em; color: #FFFDF8; margin: 1rem 0 .9rem;
}
.ri-hero h1 em { color: #DCE8D2; font-style: italic; }
.ri-hero-lead { color: #D8D2C2; font-size: clamp(.95rem, 1.3vw, 1.08rem); line-height: 1.65; max-width: 34rem; margin: 0; }
.ri-hero-actions { display: flex; gap: .55rem; flex-wrap: wrap; margin-top: 1.35rem; }
.ri-btn-primary, .ri-btn-ghost {
  display: inline-flex; align-items: center; gap: .4rem; text-decoration: none;
  border-radius: 999px; padding: .7rem 1.1rem; font-size: .8rem; font-weight: 700;
}
.ri-btn-primary { background: var(--ri-orange); color: #fff !important; box-shadow: 0 14px 30px rgba(232,118,58,.30); }
.ri-btn-primary:hover { background: var(--ri-orange-dark); }
.ri-btn-ghost { background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.22); color: #F6F1E6 !important; }
.ri-btn-ghost:hover { background: rgba(255,255,255,.15); }
.ri-hero-trust { display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; margin-top: 1.1rem; color: #C9D2C0; font-size: .7rem; font-weight: 600; }
.ri-hero-trust svg { width: 14px; height: 14px; color: #AFC39F; vertical-align: -2px; margin-right: .15rem; }
.ri-hero-card {
  justify-self: end; align-self: end; width: 100%; max-width: 22rem;
  margin-bottom: clamp(3.6rem, 8vw, 6rem);
  background: rgba(255,253,248,.95); backdrop-filter: blur(16px);
  border: 1px solid rgba(255,255,255,.45); border-radius: 22px;
  padding: 1rem 1.05rem; box-shadow: 0 26px 60px rgba(8,16,8,.30);
}
.ri-hero-card .ri-artcard-head { color: var(--ri-sage-dark); }
.ri-hero-card .ri-artcard-q { font-size: 1rem; margin: .55rem 0 .7rem; }
.ri-hero-card .ri-artcard-a { padding: .6rem .7rem; }
.ri-hero-card .ri-artcard-src { margin-top: .6rem; font-size: .66rem; }

/* Floating search bar under the hero */
.st-key-hero_search {
  max-width: 1000px; margin: -2.4rem auto 0; position: relative; z-index: 6;
  padding: 0 1rem;
}
.st-key-hero_search [data-testid="stForm"] {
  background: rgba(255,253,248,.97); backdrop-filter: blur(18px);
  border: 1px solid rgba(34,51,31,.12); border-radius: 999px;
  padding: .35rem .45rem; box-shadow: 0 22px 50px rgba(34,51,31,.17);
}
.st-key-hero_search [data-testid="stTextInput"] input,
.st-key-hero_search [data-baseweb="select"] > div {
  background: var(--ri-cream) !important; border-radius: 999px !important;
  border: 1px solid var(--ri-border) !important; min-height: 42px;
}
.st-key-hero_search [data-testid="stFormSubmitButton"] button {
  min-height: 42px !important; border-radius: 999px !important; background: var(--ri-forest) !important;
  color: var(--ri-cream) !important; font-size: .8rem !important;
}
.st-key-hero_search [data-testid="stFormSubmitButton"] button:hover { background: var(--ri-forest-soft) !important; }

.ri-section-head { max-width: 640px; margin: var(--space-7) 0 var(--space-4); }
.ri-section-head h2 { font-family: 'Cormorant Garamond', Georgia, serif; font-weight: 600; font-size: var(--fs-xl); color: var(--ri-forest); margin: var(--space-1) 0 var(--space-2); }
.ri-section-head p { color: var(--ri-muted); margin: 0; line-height: 1.6; }

/* ---------- Compact chat v2 ---------- */
[data-testid="stChatMessage"] {
  padding: var(--space-3) var(--space-4);
  border-radius: 6px 20px 20px 20px;
  margin: 0 auto var(--space-3) 0;
  max-width: min(90%, 980px);
  box-shadow: 0 4px 14px rgba(34,51,31,.04);
}
.st-key-chat_scroll {
  height: calc(100dvh - 185px);
  min-height: 380px;
  overflow-y: auto;
  padding: 0 .25rem 2rem;
  scrollbar-width: thin;
}
.st-key-chat_thread {
  max-width: 940px;
  margin: .2rem auto 2rem;
  padding: .2rem 0;
}
.ri-chat-head {
  display: flex; align-items: center; gap: .45rem; flex-wrap: wrap;
  margin: 0 0 .3rem;
}
.ri-chat-name { font-weight: 700; font-size: .88rem; color: var(--ri-forest); }
.ri-chat-mode {
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .58rem;
  letter-spacing: .06em; text-transform: uppercase; color: var(--ri-sage-dark);
  background: #F8F3E8; border: 1px solid var(--ri-border);
  border-radius: 999px; padding: 1px 7px;
}
.ri-chat-time {
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .6rem;
  color: var(--ri-muted); margin-left: auto;
}
.ri-chat-demo {
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .56rem;
  letter-spacing: .06em; text-transform: uppercase; color: var(--ri-orange-dark);
  background: #FBEBDD; border: 1px solid #F0C6A6; border-radius: 999px; padding: 1px 6px;
}
.ri-user-label {
  text-align: right; font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: .6rem; letter-spacing: .08em; text-transform: uppercase;
  color: var(--ri-muted); margin: var(--space-2) 4px 2px;
}
[data-testid="stChatMessage"] .ri-answer,
[data-testid="stChatMessage"] .ri-answer.ri-success,
[data-testid="stChatMessage"] .ri-answer.ri-abstain {
  border: 0; border-left: 3px solid var(--ri-sage); border-radius: 0;
  padding: 0 0 0 var(--space-3); margin: 0 0 var(--space-2); background: transparent;
}
[data-testid="stChatMessage"] .ri-answer.ri-abstain { border-left-color: var(--ri-clay); }
[data-testid="stChatMessage"] .ri-answer-text { font-size: clamp(1.3rem, 2vw, 1.65rem); }
[data-testid="stChatMessage"] .stButton > button {
  padding: .4rem .55rem; font-size: .76rem; border-radius: 10px; min-height: 0;
}
.ri-user-bubble {
  max-width: min(72%, 40rem); padding: .6rem .95rem;
  font-size: var(--fs-base); font-weight: 600; line-height: 1.45;
  border-radius: 14px 14px 4px 14px; box-shadow: none;
}
.ri-user-meta {
  text-align: right; font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: .66rem; letter-spacing: .01em; color: var(--ri-muted);
  margin: -2px 0 var(--space-3);
}
.ri-msg-meta {
  font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: .67rem; letter-spacing: .01em; color: var(--ri-muted);
  font-weight: 500; margin: 0 0 var(--space-2);
}
.ri-inline-head {
  display: flex; align-items: baseline; justify-content: space-between; gap: var(--space-3);
  margin: var(--space-3) 0 var(--space-2);
}
.ri-inline-head .ri-section-title { margin: 0; }
.ri-inline-count {
  font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: .66rem; color: var(--ri-muted); white-space: nowrap;
}
.ri-claim-list { display: flex; flex-direction: column; gap: 4px; }
.ri-claim-line {
  display: flex; align-items: baseline; gap: .55rem;
  background: var(--ri-paper); border: 1px solid var(--ri-border);
  border-radius: 10px; padding: .4rem .6rem; font-size: var(--fs-sm);
}
.ri-claim-line .ri-claim-text { flex: 1; font-weight: 600; color: var(--ri-forest); }
.ri-claim-line .ri-claim-meta {
  margin: 0; white-space: nowrap; font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: .64rem;
}
.ri-evidence-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-2); }
.ri-evidence { padding: var(--space-3); box-shadow: none; }
.ri-evidence-snippet { max-height: 180px; font-size: var(--fs-xs); line-height: 1.45; }
.ri-api-banner {
  background: #FFF6E8; border: 1px solid #F0D9B5; color: #7A5A28;
  border-radius: var(--radius-md); padding: var(--space-2) var(--space-3);
  font-size: var(--fs-sm); margin: 0 0 var(--space-4); line-height: 1.5;
}
.ri-api-banner code {
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .72rem;
  background: rgba(122,90,40,.10); padding: 1px 4px; border-radius: 4px;
}
.ri-active-mode {
  display: inline-block; background: rgba(232,118,58,.18);
  border: 1px solid rgba(232,118,58,.55); color: #FFFDF8;
  border-radius: 999px; padding: .15rem .65rem;
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .66rem;
  margin: .3rem 0 .5rem;
}

/* ---------- Tabs ---------- */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
  gap: var(--space-2); border-bottom: 1px solid var(--ri-border); margin-bottom: var(--space-4);
}
[data-testid="stTabs"] [data-baseweb="tab"] {
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .7rem;
  letter-spacing: .07em; text-transform: uppercase; color: var(--ri-muted);
  padding: var(--space-2) var(--space-3);
}
[data-testid="stTabs"] [aria-selected="true"] { color: var(--ri-forest); }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { background: var(--ri-orange); }

/* ---------- Configs & Benchmark ---------- */
.ri-bench-head { display: flex; align-items: baseline; gap: .6rem; margin: 0 0 .5rem; }
.ri-bench-head h2 { font-size: var(--fs-lg); font-weight: 600; color: var(--ri-forest); margin: 0; }
.ri-warn b { color: #8F2F1D; }
.ri-table-wrap {
  overflow-x: auto; border: 1px solid var(--ri-border);
  border-radius: var(--radius-md); background: var(--ri-paper);
  margin: var(--space-3) 0 var(--space-2);
}
.ri-bench-table { width: 100%; min-width: 0; border-collapse: collapse; font-size: var(--fs-sm); }
.ri-bench-table th {
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .62rem;
  letter-spacing: .07em; text-transform: uppercase; text-align: left;
  color: var(--ri-muted); padding: var(--space-2) var(--space-3);
  background: #F8F3E8; border-bottom: 1px solid var(--ri-border);
}
.ri-bench-table td {
  padding: var(--space-2) var(--space-3); border-bottom: 1px solid #EFE8D8;
  color: var(--ri-forest); vertical-align: top;
}
.ri-bench-table tr:last-child td { border-bottom: none; }
.ri-bench-table tr.is-active { background: #F4F8EF; }
.ri-bench-name { display: block; font-weight: 800; }
.ri-bench-sub { display: block; font-size: .68rem; color: var(--ri-muted); }
.ri-num { text-align: right; font-family: 'IBM Plex Mono', Consolas, monospace; font-variant-numeric: tabular-nums; }
.ri-bench-table th.ri-num { text-align: right; }
.ri-source {
  display: inline-block; border-radius: 999px; padding: 2px 7px;
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .6rem; white-space: nowrap;
}
.ri-source.is-local { background: #DCEAD6; color: #2F6339; }
.ri-source.is-report { background: #ECE7DA; color: var(--ri-muted); }
.ri-bench-provenance { font-size: .7rem; color: var(--ri-muted); line-height: 1.5; margin-bottom: var(--space-2); }
.ri-mode-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-2); }
.ri-mode-card {
  background: var(--ri-paper); border: 1px solid var(--ri-border);
  border-radius: 14px; padding: var(--space-3);
}
.ri-mode-card.is-active {
  background: #F4F8EF; border-color: var(--ri-sage-dark);
  box-shadow: inset 0 0 0 1px var(--ri-sage-dark);
}
.ri-mode-name {
  font-family: 'IBM Plex Mono', Consolas, monospace; font-size: .68rem;
  letter-spacing: .07em; text-transform: uppercase; font-weight: 600;
  color: var(--ri-sage-dark);
}
.ri-mode-card p { font-size: var(--fs-xs); color: var(--ri-muted); line-height: 1.45; margin: var(--space-1) 0 0; }

@media (max-width: 1100px) {
  .ri-feature-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ri-evidence-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ri-mode-grid { grid-template-columns: 1fr; }
}
@media (max-width: 900px) {
  [data-testid="stChatInput"] {
    left: 1rem; right: 1rem; bottom: .75rem;
    width: auto; transform: none;
  }
  button[data-testid="stExpandSidebarButton"] {
    position: fixed !important; top: .45rem !important; left: .45rem !important;
    width: 32px !important; height: 32px !important; z-index: 1000001 !important;
    display: inline-flex !important; align-items: center; justify-content: center;
    background: var(--ri-paper) !important; border: 1px solid var(--ri-border) !important;
    border-radius: 9px !important; color: var(--ri-forest) !important;
  }
  button[data-testid="stExpandSidebarButton"] svg { width: 18px !important; height: 18px !important; }
  .st-key-app_topbar { padding-left: 2.3rem; }
  .st-key-chat_scroll { height: calc(100dvh - 165px); padding-bottom: 5.5rem; }
  .ri-landing-hero { grid-template-columns: 1fr; gap: var(--space-5); }
  .ri-hero-art { justify-content: flex-start; margin-top: var(--space-3); }
  .ri-artcard { max-width: 520px; }
  .ri-topnav-links { display: none; }
  .ri-hero-inner { grid-template-columns: 1fr; align-items: start; }
  .ri-hero-card { display: none; }
  .ri-hero-copy { padding-bottom: 5.2rem; }
  .ri-stats-band, .ri-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ri-band-item:nth-child(odd) { border-left: none; padding-left: 0; }
  .ri-appbar { flex-direction: column; align-items: flex-start; }
  .ri-appbar-chips { justify-content: flex-start; }
  .ri-nav-links { display: none; }
}
@media (max-width: 720px) {
  .ri-feature-grid, .ri-steps { grid-template-columns: 1fr; }
  .ri-evidence-grid { grid-template-columns: 1fr; }
  .ri-user-bubble { max-width: 88%; }
  .ri-user-meta { text-align: right; white-space: normal; }
  [data-testid="stChatMessage"] { max-width: 100%; border-radius: 6px 16px 16px 16px; }
  .st-key-chat_thread { padding: .5rem; border-radius: 18px; }
  .ri-chat-time { margin-left: 0; }
  [data-testid="stChatInput"] > div { border-radius: 22px !important; }
  .ri-claim-line { flex-wrap: wrap; align-items: flex-start; }
  .ri-claim-line .ri-claim-meta { flex-basis: 100%; margin-left: 3.4rem; }
  .ri-inline-head { flex-direction: column; gap: 2px; align-items: flex-start; }
  .ri-bench-table { font-size: .72rem; }
  .ri-bench-table th, .ri-bench-table td { padding: .4rem .45rem; }
  .ri-bench-sub { display: none; }
  .ri-hero { min-height: 540px; border-radius: 22px; }
  .ri-hero-inner { padding: 1.35rem; }
  .ri-hero h1 { font-size: 2.45rem; }
  .ri-topnav-inner { padding: .4rem .45rem .4rem .65rem; }
  .ri-topnav-brand b { font-size: .92rem; }
  .st-key-hero_search { margin-top: -1.4rem; padding: 0 .5rem; }
  .st-key-hero_search [data-testid="stForm"] { border-radius: 20px; }
  .st-key-hero_search [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    flex-direction: column !important; gap: .4rem !important;
  }
  [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    flex-direction: column !important; gap: var(--space-2) !important;
  }
  .ri-landing h1 { letter-spacing: -.02em; }
}
@media (max-width: 600px) {
  .st-key-app_topbar [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important; gap: .25rem !important;
  }
  .ri-topbar-brand b, .ri-status-text { display: none; }
  .ri-topbar-logo { width: 28px; height: 28px; border-radius: 8px; }
  .ri-topbar-status { gap: .2rem; justify-content: center; }
  .ri-topbar-mode { font-size: .52rem; padding: 1px 4px; letter-spacing: 0; }
  .st-key-app_topbar .stButton > button { padding: .25rem .4rem; font-size: .68rem; }
  .ri-bench-table th:nth-child(2), .ri-bench-table td:nth-child(2),
  .ri-bench-table th:nth-child(3), .ri-bench-table td:nth-child(3),
  .ri-bench-table th:nth-child(4), .ri-bench-table td:nth-child(4) { display: none; }
  .ri-bench-table { font-size: .7rem; }
}
@media (max-width: 480px) {
  .ri-stats { grid-template-columns: 1fr; }
  .ri-band-item { border-left: none; padding-left: 0; }
}
</style>
"""
