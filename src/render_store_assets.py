#!/usr/bin/env python3
"""Render AstroBox v3 Store Artwork (1200x800 4:4:4 JPEGs <= 540KB + 192x192 circle icon)."""

import base64
import os
import subprocess
import tempfile
from io import BytesIO
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OFF_DIR = os.path.join(ROOT, "assets", "official")
DEC10_DIR = os.path.join(ROOT, "build", "decoded", "xmb10p")
PNG11_DIR = os.path.join(ROOT, "build", "pngs", "xmb11")
EXTRA_DIR = os.path.join(ROOT, "build", "pngs", "extra")
STORE_DIR = os.path.join(ROOT, "docs", "store")
RAW_DIR = os.path.join(STORE_DIR, "raw")
THUMB_DIR = os.path.join(STORE_DIR, "thumbs")

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)

BROWSER = next(
    p
    for p in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    )
    if os.path.exists(p)
)

FONT_SMILEY = r"C:\Users\liguo\.gemini\antigravity\scratch\cosmic-merge-band\docs\store\fonts\SmileySans-Oblique.ttf"
PRO_FRAME = r"C:\Users\liguo\.gemini\antigravity\scratch\band-level\docs\store\assets\band_pro_frame_white.png"


def to_data_uri(path, mime="image/png"):
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def img_to_uri(im):
    buf = BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def render_html(html, out_png):
    with tempfile.TemporaryDirectory() as td:
        hp = os.path.join(td, "index.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(html)
        subprocess.run(
            [
                BROWSER,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--screenshot={out_png}",
                "--window-size=1200,800",
                "--force-device-scale-factor=1",
                "file:///" + hp.replace("\\", "/"),
            ],
            check=True,
        )


def build_store_icon_192():
    # Crisp 2x2 showcase medallion on pure bright porcelain-ice frost circle (768 -> 192 RGBA)
    S = 768
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(bg)
    d.ellipse((20, 20, S - 20, S - 20), fill=(246, 250, 255, 255), outline=(214, 228, 248, 255), width=12)
    canvas = Image.alpha_composite(canvas, bg)

    quads = [
        ("alarm.png", (152, 152)),
        ("heartrate.png", (S - 152 - 216, 152)),
        ("activities.png", (152, S - 152 - 216)),
        ("mijia.png", (S - 152 - 216, S - 152 - 216)),
    ]
    for fn, pos in quads:
        im = Image.open(os.path.join(DEC10_DIR, fn)).convert("RGBA").resize((216, 216), Image.Resampling.LANCZOS)
        canvas.paste(im, pos, im)

    # Anti-aliased 192x192 PNG
    out_192 = canvas.resize((192, 192), Image.Resampling.LANCZOS)
    p = os.path.join(STORE_DIR, "icon_192_circle.png")
    out_192.save(p, "PNG", optimize=True)
    return p


font_css = (
    f"@font-face {{ font-family: 'SmileySans'; src: url('{to_data_uri(FONT_SMILEY, 'font/ttf')}') format('truetype'); }}"
    if os.path.exists(FONT_SMILEY)
    else ""
)

ALL_36_DISPLAY = [
    ("activities", "活力指标"), ("aivs", "小爱同学"), ("alarm", "闹钟"), ("alipay", "支付宝"),
    ("breath", "呼吸"), ("calendar", "日程"), ("camera", "遥控拍照"), ("card", "卡包"),
    ("chronograph", "秒表"), ("compass", "指南针"), ("debug", "调试"), ("findphone", "找手机"),
    ("flashlight", "手电筒"), ("heartrate", "心率"), ("interconnect", "融合设备"), ("mijia", "米家"),
    ("music", "音乐"), ("mute", "手机静音"), ("oxygen", "血氧"), ("pressure", "压力"),
    ("recorder", "录音"), ("settings", "设置"), ("share", "互传分享"), ("sleep", "睡眠"),
    ("sports", "运动"), ("sports_course", "运动课程"), ("sports_record", "运动记录"), ("sports_status", "训练状态"),
    ("timer", "计时器"), ("todo", "待办"), ("tomato_clock", "番茄钟"), ("vitality", "活力分"),
    ("weather", "天气"), ("womenhealth", "女性健康"), ("worldclock", "世界时钟"), ("wxpay", "微信支付"),
]

HERO_9 = [
    ("alarm", "闹钟"), ("heartrate", "心率"), ("weather", "天气"),
    ("sports", "运动"), ("settings", "设置"), ("music", "音乐"),
    ("timer", "计时器"), ("todo", "待办"), ("mijia", "米家"),
]

OFF_PAIRS = [
    ("alarm", "alarm__launcher.png", "闹钟"),
    ("heartrate", "heartrate__launcher.png", "心率"),
    ("weather", "weather__launcher.png", "天气"),
    ("sports", "sports__launcher.png", "运动"),
    ("settings", "settings__launcher.png", "设置"),
    ("music", "media__launcher.png", "音乐"),
    ("timer", "timer__launcher.png", "计时器"),
    ("todo", "todolist__launcher.png", "待办"),
    ("activities", "activities__launcher.png", "活力指标"),
    ("aivs", "voice__aivs__launcher.png", "小爱同学"),
    ("oxygen", "oxygen__launcher.png", "血氧"),
    ("worldclock", "worldclock__worldclock.png", "世界时钟"),
]


def main():
    icon_192_path = build_store_icon_192()
    icon_uri = to_data_uri(icon_192_path)
    bezel_uri = to_data_uri(PRO_FRAME) if os.path.exists(PRO_FRAME) else ""

    base_css = f"""
      {font_css}
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      html, body {{
        width: 1200px; height: 800px; overflow: hidden;
        font-family: 'Microsoft YaHei UI', sans-serif;
        position: relative; -webkit-font-smoothing: antialiased;
      }}
    """

    # 1. Cover (1200x800)
    hero_grid = "".join(
        f'<div class="wcell"><img src="{to_data_uri(os.path.join(DEC10_DIR, f"{k}.png"))}" /><span>{zh}</span></div>'
        for k, zh in HERO_9
    )
    cover_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8" /><style>
      {base_css}
      .bg {{
        position: absolute; inset: 0;
        background:
          radial-gradient(circle at 80% 48%, rgba(56, 189, 248, 0.22) 0%, transparent 56%),
          radial-gradient(circle at 16% 18%, rgba(255, 255, 255, 0.90) 0%, transparent 48%),
          linear-gradient(135deg, #F8FBFF 0%, #EAF4FF 52%, #E2F7F0 100%);
      }}
      .left {{ position: absolute; left: 68px; top: 112px; width: 650px; z-index: 4; }}
      .eyebrow {{ display: flex; align-items: center; gap: 18px; margin-bottom: 26px; }}
      .logo {{ width: 86px; height: 86px; border-radius: 50%; box-shadow: 0 12px 28px rgba(15, 23, 42, 0.14); }}
      .pill {{
        padding: 11px 24px; border-radius: 999px;
        background: rgba(37, 99, 235, 0.10); border: 1.5px solid rgba(37, 99, 235, 0.20);
        color: #1D4ED8; font-size: 25px; font-weight: 800;
      }}
      .title {{
        font-family: 'SmileySans', 'Microsoft YaHei UI', sans-serif;
        font-size: 128px; line-height: 1.04; color: #0F172A;
        letter-spacing: 3px; margin-bottom: 20px; white-space: nowrap;
      }}
      .subtitle {{ font-size: 36px; font-weight: 800; color: #059669; letter-spacing: 1px; margin-bottom: 42px; }}
      .strip {{ display: flex; gap: 16px; }}
      .chip {{
        height: 82px; border-radius: 24px; padding: 0 28px;
        display: flex; align-items: center; justify-content: center;
        font-size: 30px; font-weight: 900; box-shadow: 0 14px 28px rgba(15,23,42,0.10);
      }}
      .c1 {{ background: linear-gradient(180deg, #3B82F6 0%, #1D4ED8 100%); color: #fff; }}
      .c2 {{ background: linear-gradient(180deg, #10B981 0%, #059669 100%); color: #fff; }}
      .c3 {{ background: #FFFFFF; color: #0F172A; border: 2px solid #CBD5E1; }}

      .hero-area {{
        position: absolute; right: 72px; top: 20px; width: 426px; height: 855px;
        transform: scale(0.88) rotate(-2deg); transform-origin: center center; z-index: 3;
        filter: drop-shadow(0 32px 46px rgba(15, 23, 42, 0.25));
      }}
      .wf {{ position: relative; width: 426px; height: 855px; }}
      .wf img.bezel {{ position: absolute; inset: 0; width: 426px; height: 855px; z-index: 2; }}
      .scr {{
        position: absolute; left: 51px; top: 194px; width: 336px; height: 480px;
        border-radius: 54px; overflow: hidden; z-index: 3;
        background: #000000; padding: 28px 20px;
        display: flex; flex-direction: column; align-items: center;
      }}
      .wt {{ color: #94A3B8; font-size: 20px; font-weight: 700; margin-bottom: 22px; }}
      .wgrid {{ width: 100%; display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px 12px; }}
      .wcell {{ display: flex; flex-direction: column; align-items: center; gap: 7px; }}
      .wcell img {{ width: 82px; height: 82px; }}
      .wcell span {{ font-size: 14px; font-weight: 600; color: #E2E8F0; white-space: nowrap; }}
      .tag-free {{
        position: absolute; right: 38px; bottom: 82px; z-index: 5;
        padding: 14px 28px; border-radius: 24px;
        background: #0F172A; color: #6EE7B7; font-size: 30px; font-weight: 900;
        box-shadow: 0 20px 38px rgba(15,23,42,0.32); transform: rotate(3.5deg);
      }}
    </style></head><body>
      <div class="bg"></div>
      <div class="left">
        <div class="eyebrow">
          <img class="logo" src="{icon_uri}" />
          <div class="pill">v1.0.0 · 36颗系统图标全覆盖</div>
        </div>
        <div class="title">晨雾纯平</div>
        <div class="subtitle">明亮粉彩 · 忠于官方几何重制</div>
        <div class="strip">
          <div class="chip c1">免费开源</div>
          <div class="chip c2">2D 纯平</div>
          <div class="chip c3">10Pro / 11</div>
        </div>
      </div>
      <div class="tag-free">Mist Flat · 完全免费</div>
      <div class="hero-area">
        <div class="wf">
          {f'<img class="bezel" src="{bezel_uri}" />' if bezel_uri else ''}
          <div class="scr">
            <div class="wt">11:36</div>
            <div class="wgrid">{hero_grid}</div>
          </div>
        </div>
      </div>
    </body></html>"""

    # 2. Preview 1: Clean 36+1 Panorama Grid (9x4 inside frosted white card, very clear!)
    grid36 = "".join(
        f'<div class="gcell"><img src="{to_data_uri(os.path.join(DEC10_DIR, f"{k}.png"))}" /><span>{zh}</span></div>'
        for k, zh in ALL_36_DISPLAY
    )
    p1_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8" /><style>
      {base_css}
      body {{ background: linear-gradient(135deg, #F0F7FF 0%, #F8FAFC 55%, #ECFDF5 100%); color: #0F172A; }}
      .head {{ padding: 34px 56px 16px; display: flex; justify-content: space-between; align-items: flex-end; gap: 20px; }}
      .h1 {{ font-family: 'SmileySans', 'Microsoft YaHei UI', sans-serif; font-size: 50px; line-height: 1.05; white-space: nowrap; }}
      .sub {{ font-size: 18px; font-weight: 700; color: #475569; white-space: nowrap; }}
      .board {{
        margin: 8px 48px 32px; background: #FFFFFF; border-radius: 34px; padding: 26px 28px;
        box-shadow: 0 22px 50px rgba(15, 23, 42, 0.08);
        display: grid; grid-template-columns: repeat(9, 1fr); gap: 18px 10px;
      }}
      .gcell {{ display: flex; flex-direction: column; align-items: center; gap: 7px; }}
      .gcell img {{ width: 88px; height: 88px; }}
      .gcell span {{ font-size: 14px; font-weight: 700; color: #334155; white-space: nowrap; }}
    </style></head><body>
      <div class="head">
        <div class="h1">全套 36 颗系统图标一览</div>
        <div class="sub">另附 Band 11 翻页器与 Canopus 管理器图标 · 112×112 I8 解码实图</div>
      </div>
      <div class="board">{grid36}</div>
    </body></html>"""

    # 3. Preview 2: Official Before -> Mist Flat After + Dark AMOLED Preview
    pairs_html = "".join(
        f'''<div class="pair">
              <div class="imgs"><img src="{to_data_uri(os.path.join(OFF_DIR, off_f))}" /><span>→</span><img src="{to_data_uri(os.path.join(DEC10_DIR, f"{k}.png"))}" /></div>
              <div class="nm">{zh}</div>
            </div>'''
        for k, off_f, zh in OFF_PAIRS
    )
    watch_p2 = "".join(
        f'<div class="wc"><img src="{to_data_uri(os.path.join(DEC10_DIR, f"{k}.png"))}" /><span>{zh}</span></div>'
        for k, zh in HERO_9
    )
    p2_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8" /><style>
      {base_css}
      body {{ background: linear-gradient(135deg, #F8FAFC 0%, #EEF6FF 55%, #F0FDF4 100%); color: #0F172A; }}
      .left {{ position: absolute; left: 50px; top: 44px; width: 696px; }}
      .badge {{ display: inline-block; padding: 7px 18px; border-radius: 999px; background: #DCFCE7; color: #166534; font-size: 17px; font-weight: 800; margin-bottom: 12px; }}
      .h1 {{ font-family: 'SmileySans', 'Microsoft YaHei UI', sans-serif; font-size: 56px; margin-bottom: 10px; }}
      .sub {{ font-size: 18px; color: #475569; font-weight: 600; margin-bottom: 20px; }}
      .grid {{ background: #FFFFFF; border-radius: 28px; padding: 18px; box-shadow: 0 18px 40px rgba(15,23,42,0.06); display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
      .pair {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 18px; padding: 10px 8px; display: flex; flex-direction: column; align-items: center; gap: 6px; }}
      .imgs {{ display: flex; align-items: center; gap: 8px; }}
      .imgs img {{ width: 58px; height: 58px; }}
      .imgs span {{ font-size: 16px; color: #2563EB; font-weight: 900; }}
      .nm {{ font-size: 14px; font-weight: 800; color: #1E293B; }}

      .right {{ position: absolute; right: 50px; top: 48px; width: 356px; height: 704px; }}
      .bezel {{ width: 100%; height: 100%; background: #000000; border-radius: 64px; border: 14px solid #CBD5E1; box-shadow: 0 28px 56px rgba(15,23,42,0.18); padding: 36px 22px; display: flex; flex-direction: column; align-items: center; }}
      .wclk {{ font-size: 26px; font-weight: 800; color: #F8FAFC; margin-bottom: 24px; }}
      .wgrid {{ width: 100%; display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px 14px; }}
      .wc {{ display: flex; flex-direction: column; align-items: center; gap: 7px; }}
      .wc img {{ width: 84px; height: 84px; }}
      .wc span {{ font-size: 15px; color: #E2E8F0; font-weight: 600; }}
      .wn {{ margin-top: auto; padding: 9px 18px; border-radius: 999px; background: rgba(255,255,255,0.12); color: #E2E8F0; font-size: 13px; font-weight: 700; white-space: nowrap; }}
    </style></head><body>
      <div class="left">
        <div class="badge">Xiaomi 官方轮廓提取重塑 · 零瞎猜乱画</div>
        <div class="h1">忠于原版 × 舒畅纯平</div>
        <div class="sub">自官方 Vela 5.0 图标提取真实轮廓，转为柔亮马卡龙粉彩纯平底盘，在 AMOLED 黑色表盘上明亮清新。</div>
        <div class="grid">{pairs_html}</div>
      </div>
      <div class="right">
        <div class="bezel">
          <div class="wclk">11:36</div>
          <div class="wgrid">{watch_p2}</div>
          <div class="wn">Smart Band 10 Pro / 11 AMOLED 实测效果</div>
        </div>
      </div>
    </body></html>"""

    # 4. Preview 3: Usage, Device Support, Free & Open-Source Specs
    p3_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8" /><style>
      {base_css}
      body {{ background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 52%, #ECFDF5 100%); color: #0F172A; }}
      .head {{ padding: 44px 60px 18px; }}
      .tag {{ display: inline-block; padding: 8px 20px; border-radius: 999px; background: #DCFCE7; color: #166534; font-size: 20px; font-weight: 800; margin-bottom: 12px; }}
      .h1 {{ font-family: 'SmileySans', 'Microsoft YaHei UI', sans-serif; font-size: 62px; margin-bottom: 8px; }}
      .sub {{ font-size: 22px; color: #475569; font-weight: 600; }}
      .cards {{ margin: 14px 60px; display: flex; gap: 26px; }}
      .panel {{ flex: 1; background: #FFFFFF; border-radius: 28px; padding: 26px 28px; box-shadow: 0 20px 46px rgba(15,23,42,0.07); display: flex; flex-direction: column; gap: 14px; }}
      .pt {{ font-size: 26px; font-weight: 800; color: #0F172A; }}
      .pp {{ font-size: 19px; line-height: 1.55; color: #475569; font-weight: 600; }}
      .li {{ padding: 12px 16px; border-radius: 16px; background: #F1F5F9; font-size: 16px; font-weight: 700; color: #1E293B; display: flex; justify-content: space-between; white-space: nowrap; gap: 10px; }}
      .li span.v {{ color: #2563EB; }}
      .bar {{ position: absolute; left: 60px; right: 60px; bottom: 42px; height: 152px; background: #0F172A; border-radius: 28px; padding: 22px 34px; display: flex; align-items: center; justify-content: space-between; gap: 28px; color: #fff; }}
      .bi {{ flex: 1; display: flex; flex-direction: column; gap: 6px; }}
      .bn {{ font-size: 22px; font-weight: 800; color: #F8FAFC; white-space: nowrap; }}
      .bs {{ font-size: 16px; color: #6EE7B7; font-weight: 700; white-space: nowrap; }}
    </style></head><body>
      <div class="head">
        <div class="tag">MIT 完全免费开源 · 官方 corona-core v0.2.5 编译打包</div>
        <div class="h1">安装前置与设备规格清单</div>
        <div class="sub">告别强制付费，所有配色脚本与编码流程全量开源透明</div>
      </div>
      <div class="cards">
        <div class="panel">
          <div class="pt">依赖模块与启用步骤</div>
          <div class="pp">本资源包为标准 CRPack v1（.crpack），需搭配 Canopus 主题链路加载生效：</div>
          <div class="li"><span>1. 前置核心插件（必填）</span><span class="v">Canopus 管理器</span></div>
          <div class="li"><span>2. 主题挂载模块（推荐）</span><span class="v">Corona 主题管理器</span></div>
          <div class="li"><span>3. 额外附赠美化</span><span class="v">Canopus 管理器图标</span></div>
        </div>
        <div class="panel">
          <div class="pt">真机 LVGL I8 规格实测</div>
          <div class="pp">全部图标以 112×112 px 256 色 I8 优化量化并通过 corona inspect 全项校验：</div>
          <div class="li"><span>小米手环 10 Pro (xmb10p)</span><span class="v">LVGL v9 I8-RLE · 79.6 KB</span></div>
          <div class="li"><span>小米手环 11 / NFC</span><span class="v">LVGL v9 I8 · 74.2 KB</span></div>
          <div class="li"><span>官方商店授权形式</span><span class="v">完全免费 · 无付费门槛</span></div>
        </div>
      </div>
      <div class="bar">
        <div class="bi"><div class="bn">Xiaomi Smart Band 10 Pro</div><div class="bs">36 颗完整图标 · 含调试开关</div></div>
        <div class="bi"><div class="bn">Xiaomi Smart Band 11</div><div class="bs">36 颗完整图标 · 含翻页器</div></div>
        <div class="bi"><div class="bn">Xiaomi Smart Band 11 NFC</div><div class="bs">36 颗完整图标 · 含翻页器</div></div>
      </div>
    </body></html>"""

    jobs = [
        ("astrobox_cover", cover_html),
        ("astrobox_preview_1", p1_html),
        ("astrobox_preview_2", p2_html),
        ("astrobox_preview_3", p3_html),
    ]
    for name, html in jobs:
        raw_png = os.path.join(RAW_DIR, f"{name}.png")
        jpg_out = os.path.join(STORE_DIR, f"{name}.jpg")
        render_html(html, raw_png)
        im = Image.open(raw_png).convert("RGB")
        best_q = 94
        for q in (94, 90, 86, 82, 78):
            im.save(jpg_out, "JPEG", quality=q, optimize=True, progressive=True, subsampling=0)
            if os.path.getsize(jpg_out) <= 540 * 1024:
                best_q = q
                break
        print(f"Saved {name}.jpg: {os.path.getsize(jpg_out)/1024:.1f} KB (q={best_q})")

    cov = Image.open(os.path.join(STORE_DIR, "astrobox_cover.jpg"))
    th = cov.resize((280, 187), Image.Resampling.LANCZOS)
    th_p = os.path.join(THUMB_DIR, "thumb_astrobox_cover.jpg")
    th.save(th_p, "JPEG", quality=90, optimize=True, progressive=True, subsampling=0)
    print(f"Saved thumb_astrobox_cover.jpg: {os.path.getsize(th_p)/1024:.1f} KB")


if __name__ == "__main__":
    main()
