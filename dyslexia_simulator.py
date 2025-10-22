import streamlit as st
import random
import time

st.set_page_config(page_title="阅读障碍体验模拟器", layout="wide")
st.title("📖 阅读障碍体验模拟器")

# ---------- 输入 ----------
text = st.text_area("请输入文字（中文或英文均可）", 
                    value="Please read this poem:白日依山尽，黄河入海流。欲穷千里目，更上一层楼。", height=160)

modes = st.multiselect(
    "选择模拟模式（可多选）：",
    [
        "字符翻转 (Character Reversal)",
        "顺序颠倒 (Transposition)",
        "视觉模糊 (Visual Blur)",
        "视觉漂移 (Visual Drift)",
        "慢速解码 (Slow Decoding)"
    ],
    default=["视觉漂移 (Visual Drift)"]
)

intensity = st.slider("模拟强度（1=轻度，5=重度）", 1, 5, 2)

compare_mode = st.checkbox("🔍 开启双视图对比模式（左：正常，右：模拟）")

st.markdown("---")

# ---------- 工具函数 ----------
def transposition_text(s, intensity):
    """对文本执行随机相邻字符交换（不产生HTML）"""
    if " " in s.strip():
        parts = s.split(" ")
        out_parts = []
        for p in parts:
            chars = list(p)
            for i in range(len(chars) - 1):
                if random.random() < intensity * 0.08:
                    chars[i], chars[i+1] = chars[i+1], chars[i]
            out_parts.append(''.join(chars))
        return " ".join(out_parts)
    else:
        chars = list(s)
        for i in range(len(chars) - 1):
            if random.random() < intensity * 0.08:
                chars[i], chars[i+1] = chars[i+1], chars[i]
        return ''.join(chars)


def build_styled_html_from_chars(base_text, modes, intensity):
    """
    为每个字符生成 HTML。
    - 外层 span（class 'drift'）负责动画（transform 动画）
    - 内层 span（可选）负责翻转 scaleX(-1) 或其它静态样式
    这样动画不会覆盖翻转。
    """
    html_parts = []

    p_flip = intensity * 0.12  # 翻转概率
    drift_range = 1 + intensity

    # CSS 动画定义（外层负责 translate 动画）
    animation_css = f"""
    <style>
    @keyframes driftA {{
        0% {{ transform: translate(0px, 0px); }}
        25% {{ transform: translate({drift_range}px, {-drift_range}px); }}
        50% {{ transform: translate({-drift_range}px, {drift_range}px); }}
        75% {{ transform: translate({drift_range/2}px, {drift_range/2}px); }}
        100% {{ transform: translate(0px, 0px); }}
    }}
    /* 微小变体，给每个字符不同的动画时长/延迟会更自然（通过内联 style 控制） */
    .drift {{
        display:inline-block;
        will-change: transform;
    }}
    </style>
    """

    container_style = ""
    if any(m.startswith("视觉模糊") for m in modes):
        blur_px = intensity
        container_style = f"filter: blur({blur_px}px);"

    for ch in base_text:
        # 保留空格（避免把空格包 span 导致排版问题）
        if ch == " ":
            html_parts.append(" ")
            continue

        # 决定本字符是否需要翻转
        need_flip = any(m.startswith("字符翻转") for m in modes) and (random.random() < p_flip)
        # 决定本字符是否需要漂移（即应用动画类）
        need_drift = any(m.startswith("视觉漂移") for m in modes)

        # 为了让每个字符的漂移动画参数不同（更自然），生成随机时长和延迟
        # 时长范围： 1.2s ~ 2.2s（随 intensity 略变）
        base_duration = max(0.8, 2.5 - 0.25 * intensity)
        duration = round(base_duration + random.uniform(-0.4, 0.4), 2)
        delay = round(random.uniform(0, 0.6), 2)

        # 生成内层样式（翻转或无翻转）
        inner_styles = []
        if need_flip:
            inner_styles.append("display:inline-block; transform: scaleX(-1);")
        else:
            inner_styles.append("display:inline-block;")

        inner_style_str = " ".join(inner_styles)

        # 如果需要漂移，则外层使用 class 'drift' 且内联样式指定动画时长与延迟，
        # 外层动画只影响 translate（keyframes driftA），不会改变内层的 scaleX。
        if need_drift:
            # 为外层构建 inline-style，设置 animation 名称、时长、延迟与节奏
            outer_style = f"animation: driftA {duration}s {delay}s infinite ease-in-out;"
            # 外层 span 包裹内层 span
            span_html = f"<span class='drift' style='{outer_style}'><span style='{inner_style_str}'>{ch}</span></span>"
        else:
            # 无漂移，直接渲染单层（或只有翻转）
            span_html = f"<span style='{inner_style_str}'>{ch}</span>"

        html_parts.append(span_html)

    final_html = animation_css + f"<div style='line-height:1.8; font-size:20px; {container_style}'>" + "".join(html_parts) + "</div>"
    return final_html


def slow_decode_and_display(s, intensity):
    output = st.empty()
    delay = 0.08 * (6 - intensity)
    displayed = ""
    for ch in s:
        displayed += ch
        output.markdown(f"<div style='font-size:20px; line-height:1.8'>{displayed}</div>", unsafe_allow_html=True)
        time.sleep(delay)


# ---------- 主流程 ----------
st.subheader("模拟结果")

if st.button("开始模拟"):
    st.markdown("---")

    # 先做纯文本变换（顺序颠倒）
    base_text = text
    if any(m.startswith("顺序颠倒") for m in modes):
        base_text = transposition_text(base_text, intensity)

    # 如果选择慢速解码，使用慢速展示（基于变换后的 base_text）
    if any(m.startswith("慢速解码") for m in modes):
        if compare_mode:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 👁️ 正常文本")
                st.markdown(f"<div style='font-size:20px; line-height:1.8'>{text}</div>", unsafe_allow_html=True)
            with col2:
                st.markdown("### 🌀 模拟文本（慢速解码）")
                slow_decode_and_display(base_text, intensity)
        else:
            slow_decode_and_display(base_text, intensity)
    else:
        final_html = build_styled_html_from_chars(base_text, modes, intensity)

        if compare_mode:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 👁️ 正常文本")
                st.markdown(f"<div style='font-size:20px; line-height:1.8'>{text}</div>", unsafe_allow_html=True)
            with col2:
                st.markdown("### 🌀 模拟文本")
                st.markdown(final_html, unsafe_allow_html=True)
        else:
            st.markdown(final_html, unsafe_allow_html=True)


