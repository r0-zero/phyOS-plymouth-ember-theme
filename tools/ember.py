# Assets for the "ember" theme: a dark metal phyOS logo that heats up to a
# glow while embers rise around it.
NAME = "ember"
ORANGE = hex_rgb("#ff7a1a")
GOLD = hex_rgb("#ffc24a")
WHITE_HOT = hex_rgb("#fff3d6")
STEEL = hex_rgb("#2a2624")


def heat_logo(logo_path, size, pad):
    """The logo filled with a hot gradient: white core fading to orange edges."""
    src = Image.open(logo_path).convert("RGBA")
    src = src.crop(src.getbbox())
    s = size / max(src.size)
    w, h = round(src.size[0] * s), round(src.size[1] * s)
    a = np.asarray(src.resize((w, h), Image.LANCZOS))[..., 3].astype(np.float32) / 255
    # distance into the shape, approximated by blurring the mask
    inner = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(5))).astype(np.float32) / 255
    t = np.clip((inner - 0.45) / 0.5, 0, 1)[..., None]
    col = (np.array(ORANGE, np.float32) * (1 - t) + np.array(GOLD, np.float32) * t * 0.6
           + np.array(WHITE_HOT, np.float32) * t * 0.4)
    out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32)
    out[pad:pad + h, pad:pad + w, :3] = col
    out[pad:pad + h, pad:pad + w, 3] = a * 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def spark(out, name, size, core, halo, blur):
    c = canvas(size, size)
    d = ImageDraw.Draw(c)
    m = size * SS // 2
    r = core * SS
    d.ellipse((m - r, m - r, m + r, m + r), fill=WHITE_HOT + (255,))
    g = np.asarray(c).astype(np.float32)
    halo_img = c.filter(ImageFilter.GaussianBlur(blur * SS))
    ha = np.asarray(halo_img).astype(np.float32)
    ha[..., :3] = halo
    ha[..., 3] = np.clip(ha[..., 3] * 3.2, 0, 255)
    res = Image.fromarray(ha.astype(np.uint8))
    res.alpha_composite(Image.fromarray(g.astype(np.uint8)))
    save(finish(res, size, size), os.path.join(out, name))


def make(out, logo_path):
    w, h = 1920, 1080
    rgb = radial_gradient(w, h, w / 2, h * 0.47, (34, 13, 6), (3, 1, 1), 950, 0.75)
    dither_save_rgb(rgb, os.path.join(out, "background.png"))

    pad = 50
    # cold steel logo with a faint lit edge
    src = Image.open(logo_path).convert("RGBA")
    src = src.crop(src.getbbox())
    s = 170 / max(src.size)
    lw, lh = round(src.size[0] * s), round(src.size[1] * s)
    a = np.asarray(src.resize((lw, lh), Image.LANCZOS))[..., 3].astype(np.float32) / 255
    edge = a - np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(
        ImageFilter.MinFilter(5))).astype(np.float32) / 255
    cold = np.zeros((lh + 2 * pad, lw + 2 * pad, 4), np.float32)
    cold[pad:pad + lh, pad:pad + lw, :3] = (np.array(STEEL, np.float32)[None, None, :]
                                             + edge[..., None] * np.array((90, 60, 45), np.float32))
    cold[pad:pad + lh, pad:pad + lw, 3] = a * 255
    save(Image.fromarray(np.clip(cold, 0, 255).astype(np.uint8)), os.path.join(out, "logo-cold.png"))

    save(heat_logo(logo_path, 170, pad), os.path.join(out, "logo-hot.png"))
    save(tint_logo(logo_path, 170, ORANGE, ORANGE, 26, pad), os.path.join(out, "logo-glow.png"))

    spark(out, "spark-1.png", 26, 2.4, GOLD, 4)
    spark(out, "spark-2.png", 34, 3.2, ORANGE, 6)
    spark(out, "spark-3.png", 46, 3.8, (255, 90, 30), 9)

    # a soft pool of light under the logo
    gw, gh = 760, 220
    y, x = np.mgrid[0:gh, 0:gw].astype(np.float32)
    v = np.exp(-(((x - gw / 2) / (gw * 0.3)) ** 2 + ((y - gh / 2) / (gh * 0.22)) ** 2))
    pool = np.zeros((gh, gw, 4), np.float32)
    pool[..., :3] = ORANGE
    pool[..., 3] = v * 90
    save(Image.fromarray(pool.astype(np.uint8)), os.path.join(out, "pool.png"))

    bar_assets(out, ORANGE, 520)
    password_assets(out, ORANGE, GOLD, (14, 6, 3, 220))


TITLE = "phyOS Ember"
DESCRIPTION = "Dark metal phyOS logo heating to a glow while embers rise around it"

SCRIPT = r'''
# phyOS "ember" Plymouth theme: a dark metal phyOS logo that heats up to a
# glow while embers rise around it.

Window.SetBackgroundTopColor(0.012, 0.004, 0.004);
Window.SetBackgroundBottomColor(0.012, 0.004, 0.004);

W = Window.GetWidth();
H = Window.GetHeight();
X0 = Window.GetX();
Y0 = Window.GetY();
u = Math.Min(W / 1920, H / 1080);
cx = X0 + W / 2;
cy = Y0 + H * 0.45;

tc.red = 1.0; tc.green = 0.94; tc.blue = 0.86;
dim.red = 0.9; dim.green = 0.6; dim.blue = 0.4;

fun scaled(name) {
    local.img = Image(name);
    return img.Scale(img.GetWidth() * u, img.GetHeight() * u);
}

fun centered(img, z) {
    local.s = Sprite(img);
    s.SetPosition(cx - img.GetWidth() / 2, cy - img.GetHeight() / 2, z);
    return s;
}

bg_image = Image("background.png");
bg = Sprite(bg_image.Scale(W, H));
bg.SetPosition(X0, Y0, -100);

pool_image = scaled("pool.png");
pool = Sprite(pool_image);
pool.SetPosition(cx - pool_image.GetWidth() / 2, cy + 70 * u - pool_image.GetHeight() / 2, 1);

logo_glow = centered(scaled("logo-glow.png"), 18);
logo_cold = centered(scaled("logo-cold.png"), 19);
logo_hot = centered(scaled("logo-hot.png"), 20);

# embers
EMBERS = 60;
spark[0] = scaled("spark-1.png");
spark[1] = scaled("spark-2.png");
spark[2] = scaled("spark-3.png");

fun spawn(e, fresh) {
    local.k = Math.Int(rand() * 3);
    if (k > 2)
        k = 2;
    embers[e].half = spark[k].GetWidth() / 2;
    embers[e].sprite.SetImage(spark[k]);
    embers[e].x = cx + (rand() - 0.5) * 520 * u;
    embers[e].y = cy + (40 + rand() * 140) * u;
    embers[e].vy = -(0.6 + rand() * 1.6) * u;
    embers[e].vx = (rand() - 0.5) * 0.5 * u;
    embers[e].sway = (6 + rand() * 14) * u;
    embers[e].phase = rand() * 6.28;
    embers[e].life = 0;
    embers[e].span = 110 + rand() * 170;
    if (fresh)
        embers[e].life = rand() * embers[e].span;
}

for (e = 0; e < EMBERS; e++) {
    embers[e].sprite = Sprite();
    embers[e].sprite.SetZ(25);
    spawn(e, 1);
}

bar_y = cy + 300 * u;
track_image = scaled("track.png");
track = Sprite(track_image);
track.SetPosition(cx - track_image.GetWidth() / 2, bar_y, 30);
bar_image = scaled("bar.png");
bar = Sprite();
bar.SetZ(31);
bar_pad = 12 * u;
bar_inner = bar_image.GetWidth() - 2 * bar_pad;
progress_shown = -1;
progress = 0;

fun set_progress(p) {
    if (p < 0.005)
        p = 0.005;
    if (Math.Abs(p - progress_shown) < 0.004)
        return;
    progress_shown = p;
    bar.SetImage(bar_image.Scale(bar_inner * p + 2 * bar_pad, bar_image.GetHeight()));
    bar.SetPosition(cx - bar_inner / 2 - bar_pad, bar_y - bar_image.GetHeight() / 2 + 1, 31);
}
set_progress(0);

if (Plymouth.GetMode() != "boot") {
    track.SetOpacity(0);
    bar.SetOpacity(0);
}

prompt_y = bar_y - 20 * u;
msg_y = bar_y + 112 * u;

fun theme_prompt_active(on) {
    if (on) {
        track.SetOpacity(0);
        bar.SetOpacity(0);
    } else if (Plymouth.GetMode() == "boot") {
        track.SetOpacity(1);
        bar.SetOpacity(1);
    }
}

fun progress_callback(duration, p) {
    progress = p;
    set_progress(p);
}
Plymouth.SetBootProgressFunction(progress_callback);

frame = 0;
fun refresh() {
    frame++;
    # the metal warms up over the first seconds, then breathes
    local.warm = Math.Min(1, frame / 150);
    local.breath = 0.5 + 0.5 * Math.Sin(frame * 0.035);
    local.heat = warm * (0.55 + 0.45 * breath);
    if (progress > heat)
        heat = Math.Min(1, (heat + progress) / 2 + 0.1);
    logo_hot.SetOpacity(heat);
    logo_glow.SetOpacity(heat * 0.85);
    pool.SetOpacity(0.3 + heat * 0.7);

    for (e = 0; e < EMBERS; e++) {
        embers[e].life = embers[e].life + 1;
        if (embers[e].life > embers[e].span)
            spawn(e, 0);
        embers[e].x += embers[e].vx;
        embers[e].y += embers[e].vy;
        local.t = embers[e].life / embers[e].span;
        local.sx = embers[e].x + Math.Sin(embers[e].life * 0.04 + embers[e].phase) * embers[e].sway;
        embers[e].sprite.SetPosition(sx - embers[e].half, embers[e].y - embers[e].half, 25);
        embers[e].sprite.SetOpacity(Math.Min(1, t * 5) * Math.Min(1, (1 - t) * 1.6) * (0.4 + 0.6 * warm));
    }
}
Plymouth.SetRefreshFunction(refresh);
'''
