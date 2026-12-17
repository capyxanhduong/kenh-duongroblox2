"""Trich keyframe tham chieu tu video goc (anh luu ngoai git, xem kinh-nghiem/keyframe-net.md).

blender -b --factory-startup --python-exit-code 1 -P tools/tham-chieu/trich_keyframe.py -- <thu_muc_video> [thu_muc_video ...]
Video can co ID YouTube trong ten tep. Danh sach khung: tools/tham-chieu/keyframe_chon.json.
"""
import bpy, sys, os, json, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'kinh-nghiem', 'anh-mau-ro', 'keyframe-net'))
videos = [p for d in sys.argv[sys.argv.index('--') + 1:] for p in glob.glob(os.path.join(d, '*.mp4'))]
chon = json.load(open(os.path.join(HERE, 'keyframe_chon.json'), encoding='utf-8'))


def mo(video):
    sc = bpy.context.scene
    if sc.sequence_editor:
        for s in list(sc.sequence_editor.strips):
            sc.sequence_editor.strips.remove(s)
    else:
        sc.sequence_editor_create()
    sc.sequence_editor.strips.new_movie('v', video, channel=1, frame_start=1)
    r = sc.render
    r.fps, r.resolution_x, r.resolution_y, r.resolution_percentage = 30, 1080, 1920, 100
    r.use_sequencer = True
    r.image_settings.file_format, r.image_settings.quality = 'JPEG', 95
    sc.view_settings.view_transform = 'Standard'  # giu dung mau video goc, khong AgX
    sc.frame_start, sc.frame_end = 1, 100000
    return sc


def doc(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


thieu, xong = [], 0
for vid, f, ten in chon:
    video = next((v for v in videos if vid in os.path.basename(v)), None)
    if not video:
        thieu.append(vid)
        continue
    sc = mo(video)
    os.makedirs(os.path.join(OUT, os.path.dirname(ten)), exist_ok=True)
    khung = []
    for d in (-6, -3, 0, 3, 6):  # lay khung net nhat trong cung canh
        p = os.path.join(OUT, f'_tam{d + 6}.jpg')
        sc.frame_set(f + d)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        g = doc(p)[..., :3].mean(axis=2)
        net = float(np.var(4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]))
        khung.append((net, p, g, d))
    goc = khung[2][2]
    _, p, _, d = max((k for k in khung if np.abs(k[2] - goc).mean() < 0.06), key=lambda k: k[0])
    os.replace(p, os.path.join(OUT, f'{ten}__{vid}_{(f + d) / 30:.1f}s.jpg'))
    xong += 1
for p in glob.glob(os.path.join(OUT, '_tam*.jpg')):
    os.remove(p)

# to ghep moi nhom: mo mot tep BANG-*.jpg thay vi mo tung anh
for thu_muc in sorted([d for d in glob.glob(os.path.join(OUT, '[0-7]*')) if os.path.isdir(d)]):
    fs = sorted(glob.glob(os.path.join(thu_muc, '*.jpg')))
    cot = 8 if len(fs) > 24 else 4
    hang = -(-len(fs) // cot)
    to = np.ones((hang * 640, cot * 360, 4), dtype=np.float32)
    for j, fp in enumerate(fs):
        im = bpy.data.images.load(fp)
        im.scale(360, 640)
        a = np.empty(640 * 360 * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        y, x = (j // cot) * 640, (j % cot) * 360
        to[y:y + 640, x:x + 360] = a.reshape(640, 360, 4)[::-1]
        bpy.data.images.remove(im)
    ra = bpy.data.images.new('s', cot * 360, hang * 640, alpha=True)
    ra.pixels.foreach_set(to[::-1].ravel())
    ra.filepath_raw, ra.file_format = os.path.join(OUT, f'BANG-{os.path.basename(thu_muc)}.jpg'), 'JPEG'
    ra.save()
print('XONG', xong, 'THIEU', sorted(set(thieu)))