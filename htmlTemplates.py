css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');

:root {
    --bg: #0d1117;
    --bg-deep: #151b23;
    --panel: rgba(20, 26, 34, 0.84);
    --panel-strong: rgba(24, 31, 41, 0.94);
    --panel-muted: rgba(18, 24, 32, 0.88);
    --border: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(109, 180, 193, 0.22);
    --ink: #edf3f8;
    --muted: #9aa8b5;
    --accent: #6db4c1;
    --accent-2: #c0e6ef;
    --accent-soft: rgba(109, 180, 193, 0.12);
    --warm: #d39a6a;
    --warm-soft: rgba(211, 154, 106, 0.12);
    --success: #4fb39f;
    --highlight: #d8b558;
    --user-bg: rgba(109, 180, 193, 0.14);
    --bot-bg: rgba(33, 42, 54, 0.92);
    --evidence-bg: linear-gradient(180deg, #151d26 0%, #1c2631 100%);
    --shadow: 0 24px 60px rgba(0, 0, 0, 0.34);
    --shadow-soft: 0 14px 36px rgba(0, 0, 0, 0.22);
}

.stApp {
    background:
        radial-gradient(circle at top left, rgba(109, 180, 193, 0.16), transparent 22%),
        radial-gradient(circle at top right, rgba(126, 91, 239, 0.14), transparent 20%),
        linear-gradient(180deg, var(--bg) 0%, var(--bg-deep) 100%);
    color: var(--ink);
    font-family: 'Manrope', sans-serif;
}

.block-container {
    max-width: 1440px;
    padding-top: 1.35rem;
    padding-bottom: 2rem;
}

[data-testid="column"] {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 30px;
    padding: 1.25rem;
    box-shadow: var(--shadow);
    backdrop-filter: blur(16px);
}

h1, h2, h3, [data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2 {
    color: var(--ink);
}

h1 {
    font-family: 'Fraunces', serif;
    font-size: 2.2rem;
    line-height: 1;
    letter-spacing: -0.04em;
    margin-bottom: 0.25rem;
}

h2, h3 {
    font-family: 'Manrope', sans-serif;
    font-weight: 700;
    letter-spacing: -0.03em;
}

.eyebrow {
    text-transform: uppercase;
    letter-spacing: 0.18em;
    font-size: 0.70rem;
    color: var(--accent);
    margin-bottom: 0.45rem;
    font-weight: 800;
}

.section-title {
    color: var(--ink);
    font-size: 0.98rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin: 0;
}

.status-strip,
.ingest-card,
.workspace-header,
.chat-shell-header,
.chat-composer-divider,
.chat-empty-state,
.panel-section-heading,
.selection-card,
.status-card,
.utility-card,
.empty-card,
.viewer-card,
.source-card {
    border-radius: 24px;
    border: 1px solid var(--border);
}

.workspace-header,
.workspace-header.compact {
    margin-bottom: 0.55rem;
    padding: 0;
    background: transparent;
    border: none;
    box-shadow: none;
}

.workspace-brand {
    display: flex;
    align-items: center;
    gap: 0.8rem;
}

.workspace-title-block {
    display: flex;
    flex-direction: column;
    gap: 0.12rem;
}

.workspace-logo {
    position: relative;
    width: 2.7rem;
    height: 2.5rem;
    flex: 0 0 auto;
}

.workspace-logo-page {
    position: absolute;
    width: 1.35rem;
    height: 1.7rem;
    border-radius: 0.35rem;
    border: 1px solid rgba(166, 229, 233, 0.18);
    box-shadow: none;
}

.workspace-logo-page-back {
    left: 0.15rem;
    top: 0.28rem;
    background: rgba(103, 197, 206, 0.26);
}

.workspace-logo-page-mid {
    left: 0.68rem;
    top: 0.12rem;
    background: rgba(118, 214, 223, 0.4);
}

.workspace-logo-page-front {
    left: 1.2rem;
    top: 0.48rem;
    background: linear-gradient(180deg, rgba(154, 232, 239, 0.92), rgba(112, 195, 204, 0.86));
    border-color: rgba(170, 238, 242, 0.22);
}

.workspace-title {
    font-family: 'Manrope', sans-serif;
    font-size: 1.9rem;
    line-height: 1.05;
    color: var(--ink);
    letter-spacing: -0.04em;
    font-weight: 800;
}

.workspace-header.compact .workspace-title {
    font-size: 1.32rem;
}

.workspace-header.compact .workspace-logo {
    width: 2.2rem;
    height: 2rem;
}

.workspace-header.compact .workspace-logo-page {
    transform: scale(0.88);
    transform-origin: top left;
}

.workspace-subtitle {
    margin-top: 0.18rem;
    color: var(--muted);
    font-size: 0.86rem;
    font-weight: 500;
}

.status-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    padding: 0.3rem 0;
    margin-bottom: 0.75rem;
    background: transparent;
    border: none;
}

.status-chip {
    display: inline-flex;
    align-items: center;
    border-radius: 999px;
    padding: 0.34rem 0.72rem;
    background: rgba(109, 180, 193, 0.1);
    border: 1px solid rgba(109, 180, 193, 0.18);
    color: var(--accent-2);
    font-size: 0.76rem;
    font-weight: 700;
    line-height: 1.2;
}

.ingest-card {
    padding: 0.1rem 0 0.1rem 0;
    margin-bottom: 0.15rem;
    background: transparent;
    border: none;
    box-shadow: none;
}

.chat-shell-header {
    padding: 0.05rem 0 0.3rem 0;
    margin: 0;
    background: transparent;
    border: none;
    box-shadow: none;
}

.chat-composer-divider {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin: 0;
    color: var(--muted);
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.chat-composer-shell {
    margin-top: 0.9rem;
}

.composer-shell-marker {
    height: 0;
    margin: 0;
}

.chat-composer-divider::before,
.chat-composer-divider::after {
    content: "";
    flex: 1;
    height: 1px;
    background: rgba(255, 255, 255, 0.08);
}

.selection-card {
    padding: 0.15rem 0;
    margin: 0.2rem 0 0.35rem 0;
    background: transparent;
    border: none;
}

.ingest-selection {
    margin-top: 0.25rem;
    margin-bottom: 0.35rem;
}

.compact-selection {
    margin-top: 0.2rem;
    margin-bottom: 0.3rem;
}

.post-process-selection {
    margin-bottom: 0.35rem;
}

.hero-card::before {
    content: "";
    position: absolute;
    top: -42px;
    right: -42px;
    width: 160px;
    height: 160px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(109,180,193,0.16), transparent 70%);
}

.ingest-card p,
.chat-shell-header p,
.selection-card p,
.hero-card p,
.status-card p,
.empty-card p,
.viewer-card p,
.source-card p {
    margin: 0;
    color: var(--muted);
    line-height: 1.68;
}

.ingest-title,
.hero-title {
    font-family: 'Fraunces', serif;
    font-size: 1.22rem;
    color: var(--ink);
    line-height: 1.08;
    letter-spacing: -0.03em;
    margin-bottom: 0.35rem;
    max-width: 26rem;
}

.ingest-title {
    font-size: 0.98rem;
    margin-bottom: 0.1rem;
    max-width: none;
}

.chat-shell-header .eyebrow {
    margin-bottom: 0.18rem;
}

.chat-shell-header p {
    color: rgba(237, 243, 248, 0.88) !important;
    font-size: 0.84rem;
    font-weight: 500;
    letter-spacing: -0.02em;
    line-height: 1.35;
}

.selection-title {
    color: var(--ink);
    font-weight: 600;
    letter-spacing: -0.02em;
    margin-bottom: 0.2rem;
    font-size: 0.84rem;
}

.selection-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
}

.selection-file-list {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
}

.selection-chip {
    display: inline-flex;
    align-items: center;
    max-width: 100%;
    border-radius: 10px;
    padding: 0.18rem 0.45rem;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.05);
    color: var(--muted);
    font-size: 0.74rem;
    font-weight: 600;
    line-height: 1.25;
}

.status-card {
    background: linear-gradient(135deg, var(--panel-strong) 0%, #1a222c 100%);
    padding: 0.85rem 0.95rem;
    margin-bottom: 0.8rem;
}

.status-card-body {
    color: var(--muted);
    line-height: 1.5;
}

.thinking-card {
    display: flex;
    flex-direction: column;
    gap: 0.32rem;
}

.thinking-loader {
    display: inline-flex;
    align-items: center;
    gap: 0.32rem;
    margin-top: 0.05rem;
}

.thinking-loader span {
    width: 0.42rem;
    height: 0.42rem;
    border-radius: 999px;
    background: rgba(118, 214, 223, 0.85);
    animation: thinking-pulse 1s ease-in-out infinite;
}

.thinking-loader span:nth-child(2) {
    animation-delay: 0.16s;
}

.thinking-loader span:nth-child(3) {
    animation-delay: 0.32s;
}

@keyframes thinking-pulse {
    0%, 80%, 100% {
        opacity: 0.28;
        transform: translateY(0);
    }
    40% {
        opacity: 1;
        transform: translateY(-2px);
    }
}

.utility-card {
    background: rgba(255,255,255,0.02);
    padding: 0.7rem 0.8rem;
    margin: 0.4rem 0 0.5rem 0;
    border-color: rgba(255,255,255,0.05);
    box-shadow: none;
}

.utility-card p {
    margin: 0.12rem 0;
    color: var(--muted);
    line-height: 1.45;
}

.utility-title {
    color: var(--ink);
    font-size: 0.84rem;
    font-weight: 700;
    letter-spacing: -0.01em;
    margin-bottom: 0.22rem;
}

.utility-meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
    margin-top: 0.45rem;
}

.utility-meta-chip {
    display: inline-flex;
    align-items: center;
    border-radius: 999px;
    padding: 0.18rem 0.55rem;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.05);
    color: var(--muted);
    font-size: 0.72rem;
    font-weight: 700;
}

.panel-section-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 0 0.3rem 0;
    margin-bottom: 0.1rem;
    background: transparent;
    border: none;
}

.panel-section-heading p {
    margin: 0;
    color: var(--ink) !important;
    font-size: 0.96rem;
    font-weight: 600;
    letter-spacing: -0.02em;
}

.chat-empty-state {
    background: transparent;
    border: none;
    padding: 0.1rem 0 0.25rem 0;
    margin: 0;
    min-height: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.chat-empty-state p {
    color: var(--muted) !important;
    font-size: 0.92rem;
}

.evidence-empty-state {
    background:
        radial-gradient(circle at top right, rgba(109, 180, 193, 0.08), transparent 30%),
        linear-gradient(135deg, rgba(21,29,38,0.95), rgba(17,23,31,0.92));
}

.evidence-skeleton {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin: 0.8rem 0 0.55rem 0;
}

.evidence-empty-caption {
    opacity: 0.88;
}

.empty-card {
    background: rgba(255,255,255,0.015);
    padding: 0.8rem 0.9rem;
    margin-top: 0.5rem;
    border-color: rgba(255,255,255,0.05);
}

.viewer-card {
    background: rgba(255,255,255,0.015);
    padding: 0.75rem 0.85rem;
    margin-bottom: 0.5rem;
    box-shadow: none;
    border-color: rgba(255,255,255,0.05);
}

.source-card {
    background: rgba(255,255,255,0.015);
    padding: 0.75rem 0.85rem;
    margin-bottom: 0.5rem;
    transition: transform 120ms ease, box-shadow 120ms ease, border-color 120ms ease;
    box-shadow: none;
    border-color: rgba(255,255,255,0.05);
}

.source-card:hover {
    transform: none;
    box-shadow: none;
    border-color: rgba(255,255,255,0.08);
}

.source-card.active-source {
    border-color: rgba(109, 180, 193, 0.18);
    box-shadow: none;
}

.source-meta {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-bottom: 0.65rem;
}

.source-chip {
    background: rgba(255,255,255,0.025);
    color: var(--muted);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 8px;
    padding: 0.16rem 0.45rem;
    font-size: 0.74rem;
    font-weight: 600;
}

.chat-message {
    padding: 0.85rem 1rem;
    border-radius: 16px;
    margin-bottom: 0.7rem;
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    width: fit-content;
    max-width: 88%;
    box-shadow: none;
    border: 1px solid rgba(255,255,255,0.04);
}

.chat-message.user {
    background: var(--user-bg);
    color: var(--ink);
    margin-left: auto;
    border-color: rgba(109, 180, 193, 0.12);
}

.chat-message.bot {
    background: var(--bot-bg);
    color: var(--ink);
    margin-right: auto;
    border-color: rgba(255,255,255,0.045);
}

.chat-message .avatar {
    width: 1.7rem;
    height: 1.7rem;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.74rem;
    font-weight: 800;
    flex: 0 0 auto;
    margin-top: 0.05rem;
}

.chat-message.user .avatar {
    background: rgba(109, 180, 193, 0.16);
    color: var(--accent-2);
}

.chat-message.bot .avatar {
    background: rgba(255,255,255,0.06);
    color: rgba(237, 243, 248, 0.78);
}

.chat-message .message {
    font-size: 0.98rem;
    line-height: 1.65;
    word-wrap: break-word;
}

.chat-message.user .message {
    color: var(--ink);
}

.chat-message.bot .message {
    color: var(--ink);
}

mark {
    background-color: var(--highlight);
    color: #11161c;
    padding: 0 0.18rem;
    border-radius: 0.22rem;
}

[data-testid="stVerticalBlock"] > [data-testid="element-container"] + div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 22px;
}

[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(17, 23, 31, 0.78);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 24px;
    padding: 0.8rem;
}

[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-message),
[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-empty-state) {
    min-height: 140px;
    background: transparent;
    border-color: rgba(255, 255, 255, 0.02);
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-ready-state) [data-testid="stVerticalBlockBorderWrapper"]:has(.chat-empty-state),
[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-ready-state) [data-testid="stVerticalBlockBorderWrapper"]:has(.chat-message) {
    min-height: 180px;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) {
    background: rgba(17, 23, 31, 0.34);
    border-color: rgba(255,255,255,0.025);
    box-shadow: none;
    padding: 0.6rem;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextInput"],
[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextArea"] {
    padding-top: 0;
    background: transparent;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stHorizontalBlock"] {
    align-items: stretch;
    gap: 0.45rem;
    padding-top: 0.2rem;
    margin-top: 0;
    background: transparent;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextInput"] > div,
[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextArea"] > div,
[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stHorizontalBlock"] > div {
    backdrop-filter: none;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stForm"] {
    margin-top: 0.2rem;
    padding: 0.35rem 0.45rem;
    border-radius: 18px;
    background: rgba(255,255,255,0.015);
    border: 1px solid rgba(255,255,255,0.03);
    box-shadow: none;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    gap: 0.45rem;
    padding-top: 0;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stForm"] [data-testid="stVerticalBlockBorderWrapper"] {
    background: transparent;
    border: none;
    box-shadow: none;
    padding: 0;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextInput"] div[data-baseweb="base-input"] > div,
[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextArea"] textarea {
    min-height: 52px;
    padding: 0 1rem;
    border-radius: 12px !important;
    background: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid rgba(255,255,255,0.025) !important;
    box-shadow: none;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextArea"] textarea {
    min-height: 68px !important;
    padding: 0.85rem 1rem !important;
    resize: none !important;
    line-height: 1.45;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stHorizontalBlock"] [data-testid="column"] {
    background: transparent;
    border: none;
    box-shadow: none;
    padding: 0;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stHorizontalBlock"] [data-testid="stButton"] button {
    min-height: 52px;
    width: 100%;
    min-width: 96px;
    border-radius: 12px;
    padding: 0.5rem 0.8rem;
    font-size: 0.88rem;
    display: flex;
    align-items: center;
    justify-content: center;
    white-space: nowrap;
    box-shadow: none;
    border-width: 1px;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) button[kind="secondary"] {
    background: rgba(255,255,255,0.03) !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2) [data-testid="stButton"] button {
    background: rgba(109,180,193,0.16);
    border-color: rgba(109,180,193,0.08);
    color: var(--ink);
    box-shadow: none;
    border-radius: 12px;
    font-weight: 800;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2) [data-testid="stButton"] button:disabled {
    background: rgba(255,255,255,0.04) !important;
    border-color: rgba(255,255,255,0.06) !important;
    color: var(--muted) !important;
    box-shadow: none;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stButton"] button[kind="secondaryFormSubmit"] {
    min-height: 52px;
    font-size: 0.84rem;
    border-radius: 12px;
    padding: 0.5rem 0.8rem;
    background: rgba(255,255,255,0.035);
    border-color: rgba(255,255,255,0.025);
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stButton"] button {
    line-height: 1;
    white-space: nowrap;
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stHorizontalBlock"] > [data-testid="column"]:last-child [data-testid="stButton"] button {
    min-height: 52px;
    max-width: none;
    margin-left: auto;
    border-radius: 12px;
    font-size: 0.84rem;
    background: rgba(255,255,255,0.035);
    color: var(--muted);
    border-color: rgba(255,255,255,0.025);
    align-self: stretch;
}

[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stFileUploader"]) {
    padding: 0.35rem;
    background: transparent;
    border-color: rgba(255,255,255,0.06);
    box-shadow: none;
}

[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stFileUploader"]) [data-testid="stButton"] button {
    min-height: 52px;
}

[data-testid="stExpander"] details {
    border: 1px solid rgba(255,255,255,0.04);
    border-radius: 12px;
    background: rgba(255,255,255,0.008);
    box-shadow: none;
}

[data-testid="stExpander"] details summary p {
    font-size: 0.88rem !important;
    color: rgba(237, 243, 248, 0.72) !important;
}

[data-testid="stExpander"] details[open] {
    border-color: rgba(255,255,255,0.05);
}

[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextInput"] input,
[data-testid="stVerticalBlockBorderWrapper"]:has(.chat-shell-header) [data-testid="stTextArea"] textarea {
    font-size: 1rem;
}

[data-baseweb="tab-list"] {
    gap: 0.15rem;
    padding: 0;
    margin-bottom: 0.6rem;
    border-radius: 0;
    background: transparent;
    border: none;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}

button[role="tab"] {
    border-radius: 0 !important;
    padding: 0.4rem 0.55rem 0.55rem 0.55rem !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    min-height: 36px;
    box-shadow: none !important;
}

button[role="tab"][aria-selected="true"] {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-bottom: 2px solid rgba(109,180,193,0.45) !important;
}

button[role="tab"][aria-selected="false"] {
    color: var(--muted) !important;
}

[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has(.source-card),
[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has(.viewer-card),
[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has(.empty-card) {
    background: transparent;
    border: none;
    box-shadow: none;
    padding: 0;
}

[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlockBorderWrapper"]:has(.source-card) [data-testid="stButton"] {
    margin-top: -0.15rem;
    margin-bottom: 0.65rem;
}

[data-testid="stMarkdownContainer"] p,
label,
small {
    color: var(--muted) !important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
[data-testid="stTextInput"] div[data-baseweb="base-input"] > div,
[data-testid="stNumberInput"] div[data-baseweb="input"] > div {
    border-radius: 18px !important;
    border-color: rgba(255,255,255,0.08) !important;
    background: rgba(255,255,255,0.04) !important;
    box-shadow: none !important;
    min-height: 48px;
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
div[data-baseweb="select"] input {
    font-family: 'Manrope', sans-serif;
    color: var(--ink) !important;
}

[data-testid="stSlider"] [role="slider"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
}

[data-testid="stSlider"] [data-testid="stTickBar"] {
    background: rgba(109, 180, 193, 0.14);
}

[data-testid="stButton"] button {
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.08);
    background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
    color: var(--ink);
    font-weight: 700;
    letter-spacing: -0.01em;
    padding: 0.48rem 0.95rem;
    transition: transform 120ms ease, box-shadow 120ms ease, border-color 120ms ease;
}

[data-testid="stButton"] button:hover {
    transform: translateY(-1px);
    border-color: rgba(109, 180, 193, 0.24);
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.16);
}

[data-testid="stFileUploader"] {
    margin-bottom: 0.3rem;
}

[data-testid="stFileUploader"] section {
    border-radius: 12px;
    border: 1px dashed rgba(255,255,255,0.10);
    background: rgba(255,255,255,0.01);
}

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, var(--accent) 0%, var(--warm) 100%);
}

iframe {
    border-radius: 22px;
    border: 1px solid var(--border);
    background: white;
    box-shadow: inset 0 0 0 1px rgba(255,255,255,0.02);
}

@media (max-width: 900px) {
    [data-testid="column"] {
        padding: 1rem;
        border-radius: 22px;
    }

    .chat-message {
        max-width: 100%;
    }

    h1 {
        font-size: 1.8rem;
    }

    .workspace-title,
    .workspace-header.compact .workspace-title {
        font-size: 1.2rem;
    }
}
</style>
"""

bot_template = """
<div class="chat-message bot">
    <div class="avatar">A</div>
    <div class="message">{{MSG}}</div>
</div>
"""

user_template = """
<div class="chat-message user">
    <div class="avatar">You</div>
    <div class="message">{{MSG}}</div>
</div>
"""

expander_css = ""
