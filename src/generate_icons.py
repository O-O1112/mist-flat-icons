#!/usr/bin/env python3
"""Generate all 36+ Mist Flat (F2 Airy Pastel) 112x112 256-color-friendly icons
derived strictly from Xiaomi Vela MiWear 5.0 official system icon shapes."""

import os
import json
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OFF_DIR = os.path.join(ROOT, "assets", "official")
BUILD_DIR = os.path.join(ROOT, "build", "pngs")
DOCS_DIR = os.path.join(ROOT, "docs")

# Unified icon spec covering both xmb10p and xmb11/xmb11nfc (36 canonical app slots)
# Fields: key, official_png, zh, xmb10p_path, xmb11_path, bg_rgb, fg_rgb, mode
SPECS = [
    ("activities",    "activities__launcher.png",    "活力指标",   "app/launcher/activities.bin",    "app/activities/launcher.bin",          (255, 244, 232), (255, 82, 102),  "activities"),
    ("aivs",          "voice__aivs__launcher.png",   "小爱同学",   "app/launcher/aivs.bin",          "app/voice/aivs/launcher.bin",          (236, 244, 255), (37, 99, 235),   "multicolor"),
    ("alarm",         "alarm__launcher.png",         "闹钟",       "app/launcher/alarm.bin",         "app/alarm/launcher.bin",               (226, 242, 255), (22, 114, 242),  "white_fg"),
    ("alipay",        "alipay__alipay_luncher.png",  "支付宝",     "app/launcher/alipay.bin",        "app/alipay/launcher.bin",              (222, 241, 255), (22, 119, 255),  "white_fg"),
    ("breath",        "breath__launcher.png",        "呼吸",       "app/launcher/breath.bin",        "app/breath/launcher.bin",              (222, 245, 255), (14, 152, 224),  "white_fg"),
    ("calendar",      "calendar__launcher.png",      "日程",       "app/launcher/calendar.bin",      "app/calendar/launcher.bin",            (226, 242, 255), (29, 108, 240),  "calendar"),
    ("camera",        "remote_camera__launcher.png", "遥控拍照",   "app/launcher/camera.bin",        "app/remote_camera/launcher.bin",       (232, 240, 250), (30, 41, 59),    "camera"),
    ("card",          "nfccard__launcher.png",       "卡包",       "app/launcher/card.bin",          "app/nfccard/launcher.bin",             (226, 242, 255), (37, 99, 235),   "card"),
    ("chronograph",   "chronograph__launcher.png",   "秒表",       "app/launcher/chronograph.bin",   "app/chronograph/launcher.bin",         (224, 240, 255), (24, 112, 240),  "white_fg"),
    ("compass",       "compass__launcher.png",       "指南针",     "app/launcher/compass.bin",       "app/compass/launcher.bin",             (234, 239, 247), (239, 68, 68),   "compass"),
    ("debug",         "debug__launcher.png",         "调试",       "app/launcher/debug.bin",         None,                                   (255, 242, 218), (234, 108, 12),  "white_fg"),
    ("page_turner",   "_mat_page_turner.png",        "翻页器",     None,                             "app/page_turner/launcher.bin",         (228, 238, 255), (37, 99, 235),   "mat_fg"),
    ("findphone",     "find_phone__launcher.png",    "找手机",     "app/launcher/findphone.bin",     "app/find_phone/launcher.bin",          (224, 242, 255), (28, 116, 242),  "white_fg"),
    ("flashlight",    "flashlight__launcher.png",    "手电筒",     "app/launcher/flashlight.bin",    "app/flashlight/launcher.bin",          (255, 245, 208), (234, 138, 6),   "white_fg"),
    ("heartrate",     "heartrate__launcher.png",     "心率",       "app/launcher/heartrate.bin",     "app/heartrate/launcher.bin",           (255, 228, 236), (235, 42, 86),   "white_fg"),
    ("interconnect",  "interconnect__launcher.png",  "融合设备",   "app/launcher/interconnect.bin",  "app/interconnect/launcher.bin",        (226, 240, 255), (28, 116, 242),  "white_fg"),
    ("mijia",         "mijia__launcher.png",         "米家",       "app/launcher/mijia.bin",         "app/mijia/launcher.bin",               (220, 250, 236), (10, 164, 100),  "white_fg"),
    ("music",         "media__launcher.png",         "音乐",       "app/launcher/music.bin",         "app/media/launcher.bin",               (255, 230, 242), (225, 35, 98),   "white_fg"),
    ("mute",          "_mat_mute_phone.png",         "手机静音",   "app/launcher/mute.bin",          "app/mute_phone/launcher.bin",          (235, 238, 250), (71, 85, 105),   "mat_fg"),
    ("oxygen",        "oxygen__launcher.png",        "血氧",       "app/launcher/oxygen.bin",        "app/spo2/launcher.bin",                (255, 232, 235), (239, 54, 68),   "oxygen"),
    ("pressure",      "pressure__launcher.png",      "压力",       "app/launcher/pressure.bin",      "app/stress/launcher.bin",              (222, 250, 242), (12, 162, 132),  "white_fg"),
    ("recorder",      "recorder__launcher.png",      "录音",       "app/launcher/recorder.bin",      "app/recorder/launcher.bin",            (255, 234, 236), (239, 54, 68),   "recorder"),
    ("settings",      "settings__launcher.png",      "设置",       "app/launcher/settings.bin",      "app/settings/launcher.bin",            (235, 241, 248), (71, 85, 105),   "white_fg"),
    ("share",         "share__share.png",            "互传分享",   "app/launcher/share.bin",         "app/share/share.bin",                  (238, 240, 255), (99, 102, 241),  "multicolor"),
    ("sleep",         "sleep__launcher.png",         "睡眠",       "app/launcher/sleep.bin",         "app/sleep/launcher.bin",               (234, 232, 255), (92, 82, 234),   "white_fg"),
    ("sports",        "sports__launcher.png",        "运动",       "app/launcher/sports.bin",        "app/sports/launcher.bin",              (255, 244, 204), (30, 41, 59),    "dark_fg"),
    ("sports_course", "sports__course__launcher.png","运动课程",   "app/launcher/sports_course.bin", "app/sports/course/launcher.bin",       (232, 236, 255), (86, 90, 236),   "white_fg"),
    ("sports_record", "sports__record__launcher.png","运动记录",   "app/launcher/sports_record.bin", "app/sports/record/launcher.bin",       (255, 236, 224), (234, 92, 20),   "sports_record"),
    ("sports_status", "sports__training__launcher.png","训练状态", "app/launcher/sports_status.bin", "app/sports/training/launcher.bin",     (224, 249, 230), (20, 166, 74),   "white_fg"),
    ("timer",         "timer__launcher.png",         "计时器",     "app/launcher/timer.bin",         "app/timer/launcher.bin",               (226, 240, 255), (24, 110, 238),  "white_fg"),
    ("todo",          "todolist__launcher.png",      "待办",       "app/launcher/todo.bin",          "app/todolist/launcher.bin",            (255, 242, 224), (234, 108, 12),  "multicolor"),
    ("tomato_clock",  None,                          "番茄钟",     "app/launcher/tomato_clock.bin",  "app/tomato_clock/tomato_clock.bin",    (255, 234, 230), (235, 64, 52),   "tomato"),
    ("vitality",      "vitality__vitality_app.png",  "活力分",     "app/launcher/vitality.bin",      "app/vitality/vitality_app.bin",        (220, 250, 238), (12, 168, 108),  "white_fg"),
    ("weather",       "weather__launcher.png",       "天气",       "app/launcher/weather.bin",       "app/weather/launcher.bin",             (222, 243, 255), (245, 165, 20),  "multicolor"),
    ("womenhealth",   "womenhealth__launcher.png",   "女性健康",   "app/launcher/womenhealth.bin",   "app/womenhealth/launcher.bin",         (255, 230, 242), (235, 56, 126),  "white_fg"),
    ("worldclock",    "worldclock__worldclock.png",  "世界时钟",   "app/launcher/worldclock.bin",    "app/worldclock/worldclock.bin",        (226, 242, 255), (24, 104, 232),  "worldclock"),
    ("wxpay",         "wxpay__launcher.png",         "微信支付",   "app/launcher/wxpay.bin",         "app/wxpay/launcher.bin",               (222, 250, 232), (16, 172, 72),   "white_fg"),
]


def make_flat_disc(size, bg_rgb):
    cx = cy = (size - 1) / 2.0
    R = size * 0.464
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dist = np.sqrt(((xx - cx) / R) ** 2 + ((yy - cy) / R) ** 2)
    a = np.clip((1.0 - dist) * R * 0.85 + 0.5, 0.0, 1.0)
    out = np.zeros((size, size, 4), dtype=np.uint8)
    out[:, :, 0] = bg_rgb[0]
    out[:, :, 1] = bg_rgb[1]
    out[:, :, 2] = bg_rgb[2]
    out[:, :, 3] = np.clip(a * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def estimate_bg(arr, xx, yy, cx, cy):
    rr = np.sqrt((xx - cx)**2 + (yy - cy)**2)
    ring = (rr >= 56.0) & (rr <= 62.0) & (arr[:, :, 3] > 200)
    ry = yy[ring]
    rg = arr[ring][:, :3]
    ym = ry.mean()
    yn = ry - ym
    denom = (yn ** 2).sum() + 1e-6
    bg = np.zeros((arr.shape[0], arr.shape[1], 3), dtype=np.float32)
    for c in range(3):
        sl = (yn * (rg[:, c] - rg[:, c].mean())).sum() / denom
        bg[:, :, c] = np.clip(sl * (yy - ym) + rg[:, c].mean(), 0, 255)
    return bg, rr


def draw_activities_icon(size, bg_rgb):
    """Exact 3 concentric Xiaomi Vitality arches with crisp rounded caps, optically centered."""
    disc = make_flat_disc(size, bg_rgb)
    ov = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cx = size // 2
    # Shift pivot slightly below geometric center (+0.08*S) so the 3 upper arches sit optically balanced!
    cy = int(size * 0.625)
    arches = [
        (int(size * 0.315), (255, 78, 102, 255)),  # Outer Coral-Red
        (int(size * 0.215), (245, 158, 11, 255)),  # Middle Amber-Gold
        (int(size * 0.115), (14, 165, 233, 255)),  # Inner Sky-Cyan
    ]
    stroke = int(size * 0.068)
    cap_r = stroke // 2
    for r, col in arches:
        d.arc((cx - r, cy - r, cx + r, cy + r), start=180, end=360, fill=col, width=stroke)
        # Smooth rounded endcaps at left (cx - r + cap_r, cy) & right (cx + r - cap_r, cy)
        lx = cx - r + cap_r
        rx = cx + r - cap_r
        d.ellipse((lx - cap_r, cy - cap_r, lx + cap_r, cy + cap_r), fill=col)
        d.ellipse((rx - cap_r, cy - cap_r, rx + cap_r, cy + cap_r), fill=col)
    return Image.alpha_composite(disc, ov)


def draw_tomato_icon(size, bg_rgb, fg_rgb):
    disc = make_flat_disc(size, bg_rgb)
    ov = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cx = cy = size // 2
    # Crisp official-style clean tomato silhouette + green stem leaf + white clock hands
    r = int(size * 0.255)
    d.ellipse((cx - r, cy - r + 14, cx + r, cy + r + 14), fill=(*fg_rgb, 255))
    # Green leaves & stem
    d.polygon([(cx, cy - r + 18), (cx - 48, cy - r - 18), (cx - 10, cy - r - 6)], fill=(16, 176, 98, 255))
    d.polygon([(cx, cy - r + 18), (cx + 48, cy - r - 18), (cx + 10, cy - r - 6)], fill=(16, 176, 98, 255))
    d.rounded_rectangle((cx - 8, cy - r - 28, cx + 8, cy - r + 18), radius=6, fill=(14, 150, 84, 255))
    # Inner white timer hands
    d.line([(cx, cy - 32), (cx, cy + 16), (cx + 38, cy + 16)], fill=(255, 255, 255, 255), width=20, joint="curve")
    d.ellipse((cx - 12, cy + 4, cx + 12, cy + 28), fill=(255, 255, 255, 255))
    return Image.alpha_composite(disc, ov)


def extract_fg(spec):
    key, off_png, zh, _, _, bg_rgb, fg_rgb, mode = spec
    if mode == "tomato":
        return None

    im = Image.open(os.path.join(OFF_DIR, off_png)).convert("RGBA")
    w, h = im.size
    arr = np.array(im, dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0

    if mode == "mat_fg":
        # From material-xmb11: uniform dark navy bg (#0a3b5c), foreground is pale ice-blue glyph
        rr = np.sqrt((xx - cx)**2 + (yy - cy)**2)
        bg = arr[18, 56, :3]
        diff = np.sqrt(((arr[:, :, :3] - bg) ** 2).sum(axis=2))
        a = np.clip((diff - 18.0) / 30.0, 0.0, 1.0) * (arr[:, :, 3] / 255.0) * np.clip((49.0 - rr) / 2.0, 0.0, 1.0)
        out = np.zeros((h, w, 4), dtype=np.uint8)
        out[:, :, 0] = fg_rgb[0]; out[:, :, 1] = fg_rgb[1]; out[:, :, 2] = fg_rgb[2]
        out[:, :, 3] = np.clip(a * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(out, "RGBA")

    if mode == "activities":
        rr = np.sqrt((xx - cx)**2 + (yy - cy)**2)
        sat = np.max(arr[:, :, :3], axis=2) - np.min(arr[:, :, :3], axis=2)
        min_c = np.min(arr[:, :, :3], axis=2)
        # Keep strictly the 3 crisp upper white arches cleanly above y=70 (eliminates speckled bottom blend!)
        arch = np.clip((min_c - 188.0) / 36.0, 0.0, 1.0) * np.clip((75.0 - sat) / 45.0, 0.0, 1.0) * np.clip((72.0 - yy) / 6.0, 0.0, 1.0)
        a = arch * np.clip((63.5 - rr) / 2.2, 0.0, 1.0) * (arr[:, :, 3] / 255.0)
        ry = np.sqrt((xx - cx)**2 + (yy - 80.0)**2)
        c1, c2, c3 = np.array([255.0, 78, 102]), np.array([245.0, 158, 11]), np.array([14.0, 165, 233])
        w1 = np.clip((ry - 42.0) / 3.5, 0.0, 1.0)
        w2 = np.clip((ry - 26.0) / 3.5, 0.0, 1.0) * (1.0 - w1)
        w3 = 1.0 - w1 - w2
        rgb = w1[:, :, None]*c1 + w2[:, :, None]*c2 + w3[:, :, None]*c3
        out = np.zeros((h, w, 4), dtype=np.uint8)
        out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        out[:, :, 3] = np.clip(a * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(out, "RGBA")

    bg_pred, rr = estimate_bg(arr, xx, yy, cx, cy)
    diff = np.sqrt(((arr[:, :, :3] - bg_pred) ** 2).sum(axis=2))
    alpha_in = arr[:, :, 3] / 255.0
    edge_clip = np.clip((61.5 - rr) / 2.0, 0.0, 1.0)
    fg_alpha = np.clip((diff - 11.0) / 20.0, 0.0, 1.0) * alpha_in * edge_clip
    rgb = np.zeros((h, w, 3), dtype=np.float32)

    lum_fg = 0.299*arr[:,:,0] + 0.587*arr[:,:,1] + 0.114*arr[:,:,2]
    lum_bg = 0.299*bg_pred[:,:,0] + 0.587*bg_pred[:,:,1] + 0.114*bg_pred[:,:,2]

    if mode == "white_fg":
        denom_w = np.maximum(12.0, 255.0 - lum_bg)
        w_op = np.clip((lum_fg - lum_bg) / denom_w, 0.0, 1.0)
        if key == "settings":
            # settings official outer radial glow creates noise near r>50 -> keep crisp gear interior cleanly!
            fg_alpha = np.clip((w_op - 0.04) / 0.14, 0.0, 1.0) * w_op * alpha_in * np.clip((52.0 - rr) / 2.0, 0.0, 1.0)
        else:
            fg_alpha = np.clip(np.maximum(w_op * 1.15, fg_alpha * 0.72), 0.0, 1.0) * alpha_in * edge_clip
        rgb[:, :, 0] = fg_rgb[0]; rgb[:, :, 1] = fg_rgb[1]; rgb[:, :, 2] = fg_rgb[2]
    elif mode == "dark_fg":
        fg_alpha = np.clip((diff - 22.0) / 30.0, 0.0, 1.0) * alpha_in * edge_clip
        rgb[:, :, 0] = fg_rgb[0]; rgb[:, :, 1] = fg_rgb[1]; rgb[:, :, 2] = fg_rgb[2]
    elif mode == "calendar":
        ca_white = (fg_alpha > 0.1) & (lum_fg > 195)
        ca_blue = (fg_alpha > 0.1) & (lum_fg <= 195)
        rgb[ca_white] = np.array(fg_rgb, dtype=np.float32)
        rgb[ca_blue] = np.array([239.0, 246, 255])
    elif mode == "card":
        # Card wallet: white wallet + colorful stacked cards on top
        a_safe = np.maximum(fg_alpha, 0.24)[:, :, None]
        raw_fg = np.clip(bg_pred + (arr[:, :, :3] - bg_pred) / a_safe, 0, 255)
        sat = np.max(raw_fg, axis=2) - np.min(raw_fg, axis=2)
        white_wallet = (fg_alpha > 0.1) & (lum_fg > 215) & (sat < 35)
        rgb = raw_fg
        # Color white wallet body clean rich cobalt so it stands out on light blue pastel disc, keeping top rainbow cards!
        rgb[white_wallet] = np.array(fg_rgb, dtype=np.float32)
    elif mode == "camera":
        # Official camera has black body on cream white disc + red rec dot! Keep black body + red dot cleanly on crisp ice slate!
        fg_alpha = np.clip((diff - 24.0) / 30.0, 0.0, 1.0) * alpha_in * edge_clip
        a_safe = np.maximum(fg_alpha, 0.25)[:, :, None]
        rgb = np.clip(bg_pred + (arr[:, :, :3] - bg_pred) / a_safe, 0, 255)
    elif mode == "oxygen":
        # Official oxygen is red droplet on white disc with white 'O2' inside! Extract red droplet mask -> keep red + bright white O2
        redness = arr[:, :, 0] - np.maximum(arr[:, :, 1], arr[:, :, 2])
        fg_alpha = np.clip((diff - 22.0) / 28.0, 0.0, 1.0) * alpha_in * edge_clip
        # Where white O2 sits INSIDE the red droplet, make it pure crisp white!
        a_safe = np.maximum(fg_alpha, 0.28)[:, :, None]
        rgb = np.clip(bg_pred + (arr[:, :, :3] - bg_pred) / a_safe, 0, 255)
        white_text = (fg_alpha > 0.2) & (lum_fg > 205) & (redness < 35)
        rgb[white_text] = np.array([255.0, 255, 255])
    elif mode == "compass":
        # Dark dial circle in official compass: extract red needle + bright white pointer + outer ticks/N cleanly and render dark slate ticks/white-red needle on light slate disc!
        redness = arr[:, :, 0] - np.maximum(arr[:, :, 1], arr[:, :, 2])
        red_mask = np.clip((redness - 32.0) / 28.0, 0.0, 1.0)
        bright_mask = np.clip((lum_fg - 78.0) / 35.0, 0.0, 1.0)
        fg_alpha = np.maximum(red_mask, bright_mask) * alpha_in * edge_clip
        # White ticks & white south needle turn slate-navy (30,41,59) for crisp contrast on pale slate; keep coral-red north needle!
        rgb[fg_alpha > 0.05] = np.array([30.0, 41, 59])
        r_dom = red_mask > 0.35
        rgb[r_dom] = np.array([239.0, 54, 68])
    elif mode == "recorder":
        # Dark disc in official recorder: extract bright waveform bars & red needle/dot -> slate navy + red needle on soft rose pastel!
        redness = arr[:, :, 0] - np.maximum(arr[:, :, 1], arr[:, :, 2])
        red_mask = np.clip((redness - 35.0) / 28.0, 0.0, 1.0)
        bright_mask = np.clip((lum_fg - 68.0) / 32.0, 0.0, 1.0)
        fg_alpha = np.maximum(red_mask, bright_mask) * alpha_in * edge_clip
        rgb[fg_alpha > 0.05] = np.array([40.0, 48, 66])
        r_dom = red_mask > 0.3
        rgb[r_dom] = np.array([239.0, 54, 68])
    elif mode == "sports_record":
        # Orange gradient disc with white runner & translucent cream card: extract bright glyph and tint vivid tangerine!
        denom_w = np.maximum(15.0, 255.0 - lum_bg)
        w_op = np.clip((lum_fg - lum_bg) / denom_w, 0.0, 1.0)
        fg_alpha = np.clip(np.maximum(w_op * 1.15, fg_alpha * 0.7), 0.0, 1.0) * alpha_in * edge_clip
        rgb[:, :, 0] = fg_rgb[0]; rgb[:, :, 1] = fg_rgb[1]; rgb[:, :, 2] = fg_rgb[2]
    elif mode == "worldclock":
        sat = np.max(arr[:, :, :3], axis=2) - np.min(arr[:, :, :3], axis=2)
        hands = np.clip((lum_fg - 205.0) / 30.0, 0.0, 1.0) * np.clip((60.0 - sat) / 35.0, 0.0, 1.0)
        continents = np.clip((diff - 18.0) / 20.0, 0.0, 1.0) * (1.0 - hands) * np.clip((58.5 - rr) / 2.5, 0.0, 1.0)
        fg_alpha = np.clip(np.maximum(hands, continents * 0.78), 0.0, 1.0) * alpha_in * edge_clip
        rgb[continents > 0.12] = np.array([156.0, 206, 252])
        rgb[hands > 0.25] = np.array([22.0, 102, 232])
    else:
        # Multicolor (weather sun+cloud, todolist, aivs, share)
        a_safe = np.maximum(fg_alpha, 0.24)[:, :, None]
        rgb = np.clip(bg_pred + (arr[:, :, :3] - bg_pred) / a_safe, 0, 255)
        sat_fg = np.max(rgb, axis=2) - np.min(rgb, axis=2)
        hi_lum = (0.299*rgb[:,:,0] + 0.587*rgb[:,:,1] + 0.114*rgb[:,:,2]) > 215
        edge_band = (fg_alpha > 0.05) & (fg_alpha < 0.92) & hi_lum & (sat_fg < 45)
        rgb[edge_band] = 255.0

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(fg_alpha * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def build_icon_112(spec):
    key, _, zh, _, _, bg_rgb, fg_rgb, mode = spec
    S = 448
    if mode == "tomato":
        hi = draw_tomato_icon(S, bg_rgb, fg_rgb)
    elif mode == "activities":
        hi = draw_activities_icon(S, bg_rgb)
    else:
        fg = extract_fg(spec)
        fg_big = fg.resize((int(S * 0.95), int(S * 0.95)), Image.Resampling.LANCZOS)
        fg_c = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        off = (S - fg_big.width) // 2
        fg_c.paste(fg_big, (off, off), fg_big)
        disc = make_flat_disc(S, bg_rgb)
        hi = Image.alpha_composite(disc, fg_c)
    i112 = hi.resize((112, 112), Image.Resampling.LANCZOS)
    return i112.quantize(colors=255, method=Image.Quantize.FASTOCTREE).convert("RGBA")


def build_canopus_117():
    S = 468
    disc = make_flat_disc(S, (220, 250, 244))
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cx = cy = S // 2
    # Crisp turquoise diamond/compass emblem for Canopus Manager
    d.polygon([(cx, cy - 115), (cx + 115, cy), (cx, cy + 115), (cx - 115, cy)], fill=(13, 148, 136, 255))
    d.polygon([(cx, cy - 56), (cx + 56, cy), (cx, cy + 56), (cx - 56, cy)], fill=(255, 255, 255, 255))
    hi = Image.alpha_composite(disc, ov)
    return hi.resize((117, 117), Image.Resampling.LANCZOS)


def main():
    p10_dir = os.path.join(BUILD_DIR, "xmb10p")
    p11_dir = os.path.join(BUILD_DIR, "xmb11")
    pex_dir = os.path.join(BUILD_DIR, "extra")
    os.makedirs(p10_dir, exist_ok=True)
    os.makedirs(p11_dir, exist_ok=True)
    os.makedirs(pex_dir, exist_ok=True)
    os.makedirs(DOCS_DIR, exist_ok=True)

    manifest_map = {"xmb10p": [], "xmb11": []}
    preview_items = []

    for spec in SPECS:
        key, _, zh, p10, p11, _, _, _ = spec
        im = build_icon_112(spec)
        preview_items.append((key, zh, im))
        if p10:
            dst = os.path.join(p10_dir, f"{key}.png")
            im.save(dst, "PNG")
            manifest_map["xmb10p"].append({"key": key, "zh": zh, "png": f"xmb10p/{key}.png", "dest": p10})
        if p11:
            dst = os.path.join(p11_dir, f"{key}.png")
            im.save(dst, "PNG")
            manifest_map["xmb11"].append({"key": key, "zh": zh, "png": f"xmb11/{key}.png", "dest": p11})

    canopus_im = build_canopus_117()
    canopus_im.save(os.path.join(pex_dir, "canopus_manager.png"), "PNG")
    manifest_map["canopus_png"] = "extra/canopus_manager.png"

    with open(os.path.join(BUILD_DIR, "build_map.json"), "w", encoding="utf-8") as f:
        json.dump(manifest_map, f, ensure_ascii=False, indent=2)

    # Render full 37-slot visual contact sheet for inspection
    cols = 7
    rows = (len(preview_items) + cols - 1) // cols
    cell = 136
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (10, 12, 18, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, (key, zh, im) in enumerate(preview_items):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell + 12, r * cell + 8
        sheet.paste(im, (x0, y0), im)
        draw.text((c * cell + 10, y0 + 115), key[:18], fill=(226, 232, 240, 255))
    sheet_path = os.path.join(DOCS_DIR, "preview_all_37_f2.png")
    sheet.save(sheet_path)
    print(f"Generated {len(manifest_map['xmb10p'])} xmb10p + {len(manifest_map['xmb11'])} xmb11 + canopus_manager -> {sheet_path}")


if __name__ == "__main__":
    main()
