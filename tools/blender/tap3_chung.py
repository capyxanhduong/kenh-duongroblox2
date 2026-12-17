"""Tập 3 "Điểm May Mắn 01": dàn nhân vật dựng mới 100% (Cổng 1, duyệt trước khi dựng Hồi 1). Bản v3: da vàng kem sáng, trang phục hiện đại.

Mọi người dựng bằng goc_pho_ro.goi_nguoi trên rig chunky + nhựa mịn + 24 mặt, rồi chinh_rig_ro.ap_dung_ty_le_ro (đầu x1,10,
chân x0,92). Không dùng đồ Tập 1 (Đội Ghi Nhớ Đường) hay Tập 2 (tap2_chung.TRANG_PHUC); không dùng ao_dan_lang / ao_khoac_mo.
Mẫu áo vẽ 2D hiện đại ở ve_trang_phuc.py: varsity_hien_dai, hoodie_hien_dai, thun_tap_de, ao_thun_the_thao (và gile_co_dien).
ma = tên bảng 24 mặt trong tai-nguyen/mat_ro (chỉ là nét mặt: lông mày, kính, râu).
CẤM thêm nhân vật ngoài danh sách dưới đây khi chưa được chủ sở hữu duyệt.
"""
import chinh_rig_ro


class Nv:
    """Bọc armature cho check_intersect / check_safe_frame (cần .goc, .vis, .cao, .ma)."""

    def __init__(self, arm, cao, ma=None):
        self.goc, self.vis, self.cao, self.ma = arm, True, cao, ma


def _vai(ma, cao, kieu_toc, mau_toc, ao, tay, quan, giay, hoa, bang, pk=(), kieu_giay="giay", la_duong=False, bui_hai_ben=False):
    return dict(ma=ma, cao=cao, kieu_toc=kieu_toc, mau_toc=mau_toc, ao_mau=ao, tay_mau=tay, quan_mau=quan, giay_mau=giay,
                giay_kieu=kieu_giay, phu_kien=tuple(pk), la_duong=la_duong, hoa=hoa, bang_hoa=dict(bang), bui_hai_ben=bui_hai_ben)


TRANG_PHUC = {
    # Dương: tóc đỏ rig là điểm nhấn duy nhất; varsity xanh navy tay trắng, áo trong trắng, jeans tối, sneaker trắng, balo đen xanh
    "duong": _vai("duong", 1.75, "rig", "#D8381E", "#1B365D", "#F8FAFC", "#1E293B", "#FFFFFF", "varsity_hien_dai",
                  dict(trong="#FFFFFF"), pk=(("balo", "#111827"),), la_duong=True),
    # Minh: gile xanh rêu đậm, tay sơ mi trắng, quần than, tóc rig đen, kính gọng mảnh
    "minh": _vai("ky_su", 1.76, "rig", "#1A1C22", "#1E5641", "#F8FAFC", "#272B33", "#1D1E22", "gile_co_dien",
                 dict(trong="#F8FAFC", dai="#23262D"), pk=("kinh_gong",)),
    # Bé Na: hoodie đỏ san hô dây rút trắng, váy jeans xanh tươi, giày trắng, hai búi nâu đậm
    "be_na": _vai("nho_2", 1.18, "rig", "#3B2316", "#F05465", "#F05465", "#2B6CB0", "#FFFFFF", "hoodie_hien_dai",
                  dict(trong="#FFFFFF"), pk=(("vay", "#2B6CB0"),), bui_hai_ben=True),
    # Chú Tư: áo trong trắng + tạp dề nâu cà phê, quần xám xanh, giày nâu đậm, tóc rig muối tiêu sáng
    "chu_tu": _vai("tai_xe", 1.78, "rig", "#94A3B8", "#6F4E37", "#F8FAFC", "#334155", "#3E2723", "thun_tap_de",
                   dict(trong="#F8FAFC")),
    # Ba bạn: hoodie cobalt, áo thể thao trắng vai cam đỏ, hoodie xanh ngọc đậm
    "ban1": _vai("doi_nam", 1.74, "rig", "#2A211C", "#2563EB", "#2563EB", "#1F2937", "#FFFFFF", "hoodie_hien_dai",
                 dict(trong="#FFFFFF")),
    "ban2": _vai("doi_nu", 1.68, "dai", "#3B2316", "#F8FAFC", "#EA580C", "#253047", "#FFFFFF", "ao_thun_the_thao", dict()),
    "ban3": _vai("nho_1", 1.70, "bui", "#3B2316", "#0D9488", "#0D9488", "#1E293B", "#FFFFFF", "hoodie_hien_dai",
                 dict(trong="#FFFFFF")),
}
THU_TU = ("duong", "minh", "be_na", "chu_tu", "ban1", "ban2", "ban3")
TEN_HIEN = {"duong": "DƯƠNG", "minh": "MINH", "be_na": "BÉ NA", "chu_tu": "CHÚ TƯ", "ban1": "BẠN 1", "ban2": "BẠN 2", "ban3": "BẠN 3"}


def _hai_bui(arm, mau):
    """Hai búi tròn hai bên đỉnh đầu (đặt trên tóc rig) cho Bé Na; bám xương dau nên đi theo đầu."""
    import duong_tuy_bien as DT
    for s in (-1, 1):
        DT._k(arm, "dau", (s * 1.28, -0.15, 12.05), (1.30, 1.30, 1.30), mau, kind="cau", rough=0.6)


def nguoi(ten, vi_tri, huong, dong_tac="duong_dung", khung=7, cao=None, **ghi_de):
    """Dựng một nhân vật Tập 3 theo TRANG_PHUC[ten] và trả về Nv(arm, cao, mã_mặt). Đã áp tỷ lệ R6 (chân chạm z = 0 ở dáng hiện tại:
    đổi dáng xong thì gọi chinh_rig_ro.cham_dat(arm))."""
    import goc_pho_ro as pho
    sp = dict(TRANG_PHUC[ten])
    sp.update(ghi_de)
    c = cao or sp["cao"]
    arm = pho.goi_nguoi(vi_tri, huong, dong_tac, khung, 1, c, ten=ten, la_duong=sp["la_duong"], kieu_toc=sp["kieu_toc"],
                        mau_toc=sp["mau_toc"], ao_mau=sp["ao_mau"], tay_mau=sp["tay_mau"], quan_mau=sp["quan_mau"],
                        giay_mau=sp["giay_mau"], giay_kieu=sp["giay_kieu"], phu_kien=list(sp["phu_kien"]),
                        hoa=sp["hoa"], bang_hoa=dict(sp["bang_hoa"]))
    if sp["bui_hai_ben"]:
        _hai_bui(arm, sp["mau_toc"])
    chinh_rig_ro.ap_dung_ty_le_ro(arm)
    return Nv(arm, c, sp["ma"])
