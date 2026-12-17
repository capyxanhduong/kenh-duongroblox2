"""Kẻ lưới đo lên ảnh: vạch mảnh mỗi 20 px (xám), đậm mỗi 100 px (đỏ), vạch 500 px (xanh). Cắt vùng x0,y0,x1,y1.
blender -b -P luoi.py -- ảnh_vào ảnh_ra x0 y0 x1 y1"""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
im = bpy.data.images.load(a[0]); W, H = im.size
p = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(H, W, 4)[::-1].copy()  # hàng 0 = trên cùng
x0, y0, x1, y1 = map(int, a[2:6])
for v in range(0, max(W, H), 20):
    mau = (0.2, 0.4, 1) if v % 500 == 0 else (1, 0, 0) if v % 100 == 0 else (0.6, 0.6, 0.6)
    k = 0.85 if v % 100 == 0 else 0.35
    if v < H: p[v, :, :3] = p[v, :, :3] * (1 - k) + np.array(mau) * k
    if v < W: p[:, v, :3] = p[:, v, :3] * (1 - k) + np.array(mau) * k
c = p[y0:y1, x0:x1][::-1].copy()
o = bpy.data.images.new("o", x1 - x0, y1 - y0, alpha=True); o.pixels.foreach_set(c.ravel())
o.filepath_raw = a[1]; o.file_format = "JPEG"; o.save(); print("XONG", a[1])
