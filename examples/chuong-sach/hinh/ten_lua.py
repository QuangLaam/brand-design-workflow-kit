"""Tên lửa tháo rời (chung chung, không theo hãng nào). Blender chạy nền:
Blender -b -P ten_lua.py -- <out.png> [scale %] [samples] [ghep]"""
import bpy, math, sys
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; PCT = int(A[1]) if len(A) > 1 else 100; SMP = int(A[2]) if len(A) > 2 else 160; GHEP = "ghep" in A   # ghep: các phần khép lại thành tên lửa nguyên
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; pi = math.pi
def srgb(h): return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
def mat(n, col, rough, metal=0., coat=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    return m
SHELL = mat("vo", (.006, .006, .006, 1), .30, 0, .25); PRIME = mat("sonlot", srgb("D6D233"), .5); METAL = mat("kimloai", (.23, .23, .225, 1), .30, 1.); DARK = mat("toi", (.02, .02, .02, 1), .5, .6)
def obj(name, V, F, m, smooth=True, at=(0, 0, 0), rot=0):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); o.location = at; o.rotation_euler[2] = rot; sc.collection.objects.link(o)
    if smooth:
        e = o.modifiers.new("es", "EDGE_SPLIT"); e.split_angle = math.radians(28)
    return o
def lathe(name, prof, m, z=0, a0=0, a1=2 * pi, n=160, at=(0, 0), tilt=0):
    full = abs(a1 - a0 - 2 * pi) < 1e-6; k = n if full else n + 1; V = []; F = []
    for r, h in prof:
        for j in range(k): t = a0 + (a1 - a0) * j / n; V.append((r * math.cos(t), r * math.sin(t), h))
    for i in range(len(prof) - 1):
        for j in range(n): j2 = (j + 1) % k; F.append((i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j))
    o = obj(name, V, F, m, at=(at[0], at[1], z)); o.rotation_euler[1] = tilt; return o
def box(name, c, s, m, rz=0, rx=0):
    x, y, z = (v / 2 for v in s); V = [(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    o = obj(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False, c); o.rotation_euler = (rx, 0, rz); return o
def shell(z, h, r=1., t=.05, grooves=(), stringers=28, rings=2, a0=0, a1=2 * pi):
    p = [(r - t, 0), (r, 0)]                                      # outer skin with fine panel grooves
    for g in grooves: p += [(r, g - .012), (r - .014, g - .006), (r - .014, g + .006), (r, g + .012)]
    lathe("vo", p + [(r, h), (r - t, h)], SHELL, z)
    lathe("trong", [(r - t - .002, h - .004), (r - t - .002, .004)], PRIME, z)
    lathe("mep", [(r - t, h + .003), (r - .006, h + .003)], PRIME, z); lathe("mep2", [(r - .006, -.003), (r - t, -.003)], PRIME, z)
    for k in range(rings):
        y = h * (k + 1) / (rings + 1) if rings > 1 else h - .2
        lathe("khung", [(r - t, y - .02), (r - t - .1, y - .02), (r - t - .1, y + .02), (r - t, y + .02)], PRIME, z)
    for j in range(stringers): a = 2 * pi * j / stringers; q = r - t - .03; box("gan", (q * math.cos(a), q * math.sin(a), z + h / 2), (.06, .028, h - .02), PRIME, a)
def rivets(z, r, n=72, s=.0105):
    V = []; F = []
    for j in range(n):
        a = 2 * pi * j / n; c = Vector((r * math.cos(a), r * math.sin(a), 0)); u = Vector((-math.sin(a), math.cos(a), 0)); w = Vector((0, 0, 1)); nrm = Vector((math.cos(a), math.sin(a), 0)); b = len(V)
        for i in range(8): t = 2 * pi * i / 8; V.append(tuple(c + (u * math.cos(t) + w * math.sin(t)) * s))
        V.append(tuple(c + nrm * s * .8)); F += [(b + i, b + (i + 1) % 8, b + 8) for i in range(8)]
    obj("dinh", V, F, SHELL, at=(0, 0, z))
def dome(z, r, h, m, up=1): lathe("vom", [(r * math.cos(t), up * h * math.sin(t)) for t in (pi / 2 * i / 28 for i in range(29))], m, z)
# --- từ dưới lên
z = 0.
def bell(x, y, k, z0):
    p = [(.17, 1.0), (.13, .86), (.15, .76), (.25, .55), (.34, .30), (.40, 0)]; q = []
    for i in range(len(p) - 1):
        for j in range(8): t = j / 8; q.append(tuple(p[i][n] * (1 - t) + p[i + 1][n] * t for n in (0, 1)))
    q.append(p[-1]); q = [(a * k, b * k) for a, b in q]
    lathe("loa", q, METAL, z0, at=(x, y), n=72); lathe("loa trong", [(a - .02, b) for a, b in q], DARK, z0, at=(x, y), n=72)
    for b in (.08, .2, .32, .44): 
        r = next(a for a, h in reversed(q) if h >= b * k); lathe("gan loa", [(r, b * k - .014), (r + .022, b * k), (r, b * k + .014)], METAL, z0, at=(x, y), n=72)
    lathe("buong", [(.02, 1.42 * k), (.19 * k, 1.40 * k), (.21 * k, 1.05 * k), (.17 * k, 1.0 * k)], METAL, z0, at=(x, y), n=48)
bell(0, 0, 1.18, z)
for i in range(4): a = pi / 4 + i * pi / 2; bell(.60 * math.cos(a), .60 * math.sin(a), .74, z + .42)
shell(z + 1.22, .62, 1.0, .05, (.12, .5), 24, 1); rivets(z + 1.30, 1.); rivets(z + 1.76, 1.)
lathe("san", [(0, 0), (.95, 0)], METAL, z + 1.42)
z += 1.84 + (0 if GHEP else .62)
shell(z, 2.3, 1.0, .05, (.18, 1.15, 2.12), 32, 2); [rivets(z + v, 1.) for v in (.09, .27, 2.03, 2.21)]; GHEP or dome(z + 1.98, .93, .52, PRIME); lathe("nap", [(.0, .05), (.16, .05), (.18, 0)], METAL, z + 2.49)
box("ong", (.72, -.80, z + 1.15), (.13, .13, 1.75), SHELL, .8)
z += 2.3 + (0 if GHEP else .62)
shell(z, .95, 1.0, .05, (.12, .83), 40, 1); rivets(z + .06, 1.); rivets(z + .89, 1.)
for i in range(4):                                                # cánh lưới
    a = i * pi / 2 + .30; e = bpy.data.objects.new("canh", None); e.location = (0, 0, z + .50); e.rotation_euler = (0, 0, a); sc.collection.objects.link(e); L, Hh, D = .74, .62, .12; x0 = 1.05
    P = [box("truc", (1.02, 0, 0), (.16, .15, .15), METAL)] + [box("vien", (x0 + L / 2, 0, s * Hh / 2), (L, D, .035), METAL) for s in (-1, 1)] + [box("vien", (x0 + (L if s > 0 else 0), 0, 0), (.035, D, Hh + .035), METAL) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(-3, 9):                                    # nan chéo, cắt vừa trong khung
            q = []; c0 = k * .148
            for zz in (-Hh / 2, Hh / 2): q.append((c0 + s * (zz + 0) , zz))
            (xa, za), (xb, zb) = q; dx = xb - xa; dz = zb - za; t0, t1 = 0., 1.
            for lo in ((0 - xa) / dx, (L - xa) / dx),: t0 = max(t0, min(lo)); t1 = min(t1, max(lo))
            if t1 - t0 < .03: continue
            xa, za, xb, zb = xa + dx * t0, za + dz * t0, xa + dx * t1, za + dz * t1; ln = math.hypot(xb - xa, zb - za); o = box("nan", (x0 + (xa + xb) / 2, 0, (za + zb) / 2), (ln, D * .9, .016), METAL); o.rotation_euler = (0, -math.atan2(zb - za, xb - xa), 0); P.append(o)
    for o in P: o.parent = e
z += .95 + (0 if GHEP else .56)
shell(z, 1.4, 1.0, .05, (.18, 1.22), 32, 2); [rivets(z + v, 1.) for v in (.09, .27, 1.13, 1.31)]; GHEP or dome(z + 1.15, .93, .46, PRIME); lathe("nap", [(.0, .05), (.16, .05), (.18, 0)], METAL, z + 1.60)
z += 1.4 + (0 if GHEP else .8)
# mũi: hai nửa vỏ mở ra
R = 1.24; pr = [(1.0, 0), (1.0, .10), (R, .62), (R, 1.75)] + [(R * max(0, 1 - u ** 1.85) ** .93, 1.75 + 2.75 * u) for u in (i / 48 for i in range(1, 49))]
for s, dx, tilt in ((-1, 0, 0), (1, 0, 0)) if GHEP else ((-1, -.30, -.05), (1, .30, .05)):
    a0 = pi / 2 if s < 0 else -pi / 2; root = bpy.data.objects.new("mui", None); root.location = (dx, 0, z); root.rotation_euler = (0, tilt, -.42); sc.collection.objects.link(root)
    a, b = a0, a0 + pi; P = [lathe("vo mui", pr, SHELL, 0, a, b, 90), lathe("trong mui", [(max(0, r - .055), h) for r, h in pr], PRIME, 0, a, b, 90)]
    V = []; F = []; n = len(pr)
    for t in (a, b):
        k = len(V)
        for r, h in pr: V += [(r * math.cos(t), r * math.sin(t), h), (max(0, r - .055) * math.cos(t), max(0, r - .055) * math.sin(t), h)]
        F += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(n - 1)]
    P.append(obj("mep mui", V, F, PRIME, False))
    for y in (.62, 1.12, 1.62, 2.12, 2.62, 3.1): 
        r = next(q for q, h in pr if h >= y - .01) - .055; P.append(lathe("khung mui", [(r, y - .022), (r - .085, y - .022), (r - .085, y + .022), (r, y + .022)], PRIME, 0, a, b, 90))
    for j in range(1, 8):
        t = a + pi * j / 8; V = []; F = []; rr = [(q - .055, h) for q, h in pr if q > .42 and h > .05]
        for q, h in rr:
            for d, e in ((-.014, 0), (-.014, .075), (.014, .075), (.014, 0)): V.append(((q - e) * math.cos(t) - d * math.sin(t), (q - e) * math.sin(t) + d * math.cos(t), h))
        for i in range(len(rr) - 1): F += [(4 * i + m, 4 * i + m + 1, 4 * i + m + 5, 4 * i + m + 4) for m in range(3)]
        P.append(obj("gan mui", V, F, PRIME, False))
    for o in P: o.parent = root
TOP = z + 4.5
# --- ánh sáng, máy ảnh
def area(loc, tgt, sx, sy, e):
    l = bpy.data.lights.new("den", "AREA"); l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.energy = e; o = bpy.data.objects.new("den", l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
mid = TOP / 2; area((-9, -7, mid + 2), (0, 0, mid), 2.4, 19, 2600); area((10, -3, mid), (0, 0, mid), 1.1, 19, 1500); area((0, -6, TOP + 12), (0, 0, mid), 8, 6, 1500); area((2, -16, mid), (0, 0, mid), 10, 14, 620)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .13
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = TOP + 1.6; o = bpy.data.objects.new("c", cam); el = math.radians(15); o.location = (0, -40 * math.cos(el), mid + 40 * math.sin(el)); o.rotation_euler = (pi / 2 - el, 0, 0); sc.collection.objects.link(o); sc.camera = o
r = sc.render; r.engine = "CYCLES"; r.resolution_x = 1700; r.resolution_y = 4200; r.resolution_percentage = PCT; r.film_transparent = True; r.image_settings.color_mode = "RGBA"; r.filepath = OUT; sc.view_settings.view_transform = "Standard"
sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
try:
    cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "METAL"; cp.get_devices(); [setattr(d, "use", True) for d in cp.devices]; sc.cycles.device = "GPU"
except Exception as x: print("CPU", x)
bpy.ops.render.render(write_still=True)
