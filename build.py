"""Tạo toàn bộ web: python build.py  (kết quả nằm trong thư mục dist/)"""
import json, os, shutil
from datetime import date
# ===== CẤU HÌNH: sửa 4 dòng này =====
SITE = os.getenv("SITE", "https://ten-mien-cua-ban.com")   # địa chỉ web, không có dấu / cuối
BASE = os.getenv("BASE", "/")                              # "/" nếu dùng tên miền riêng, "/ten-repo/" nếu dùng github.io/ten-repo
EMAIL = os.getenv("EMAIL", "email@cua-ban.com")
ADS = os.getenv("ADS_CLIENT", "")                          # ví dụ ca-pub-xxxxxxxx, để trống nếu chưa có
# =====================================
NAME = "Tiện Ích Việt"
TOOLS = {
 "tinh-luong-gross-net": ("luong", "Tính lương Gross sang Net", "Tính lương thực nhận sau bảo hiểm và thuế TNCN theo biểu thuế 5 bậc mới.",
   "Nhập lương Gross và số người phụ thuộc, công cụ trừ bảo hiểm bắt buộc và thuế thu nhập cá nhân để ra lương Net mỗi tháng.",
   [("Cách tính lương Net từ Gross?", "Lương Net = Gross − bảo hiểm (BHXH 8%, BHYT 1,5%, BHTN 1%) − thuế TNCN. Thuế tính trên thu nhập sau khi trừ bảo hiểm và giảm trừ gia cảnh."),
    ("Giảm trừ gia cảnh hiện nay là bao nhiêu?", "15,5 triệu đồng/tháng cho bản thân và 6,2 triệu đồng/tháng cho mỗi người phụ thuộc đã đăng ký."),
    ("Biểu thuế TNCN gồm mấy bậc?", "5 bậc: 5%, 10%, 20%, 30%, 35% với các mốc thu nhập tính thuế 10, 30, 60 và 100 triệu đồng/tháng.")]),
 "tinh-tien-tang-ca": ("tangca", "Tính tiền tăng ca", "Tính lương làm thêm giờ ngày thường, ngày nghỉ và ngày lễ Tết.",
   "Nhập lương tháng, số ngày công chuẩn và số giờ làm thêm để biết tiền tăng ca.",
   [("Hệ số lương tăng ca là bao nhiêu?", "Tối thiểu 150% ngày thường, 200% ngày nghỉ hằng tuần, 300% ngày lễ Tết chưa kể lương ngày lễ được hưởng."),
    ("Làm đêm có được thêm không?", "Có. Làm việc ban đêm được trả thêm so với ban ngày. Công cụ này chỉ tính giờ làm thêm ban ngày.")]),
 "tinh-tien-dien": ("dien", "Tính tiền điện", "Tính tiền điện sinh hoạt theo biểu giá 5 bậc áp dụng từ 1/11/2026.",
   "Nhập số kWh dùng trong tháng để xem chi tiết từng bậc và tổng tiền kèm VAT.",
   [("Giá điện sinh hoạt có mấy bậc?", "5 bậc: 1.901, 2.289, 2.894, 3.456 và 3.844 đồng/kWh (chưa VAT) cho các mức 0–100, 101–200, 201–400, 401–700 và trên 700 kWh."),
    ("Nhiều hộ dùng chung công tơ thì sao?", "Mỗi hộ thêm được nhân định mức từng bậc. Hãy nhập số hộ để công cụ tính giúp.")]),
 "lich-nghi-le-2027": ("le", "Lịch nghỉ lễ Tết 2027", "Lịch nghỉ lễ, Tết 2027 kèm số ngày còn lại.",
   "Danh sách các kỳ nghỉ lễ chính thức năm 2027 và đếm ngược đến từng dịp.",
   [("Tết Nguyên đán 2027 nghỉ mấy ngày?", "Khối công chức nghỉ 7 ngày, từ 4 đến 10/2/2027."),
    ("Lịch này áp dụng cho ai?", "Lịch theo khối cơ quan nhà nước. Doanh nghiệp có thể sắp xếp ngày nghỉ khác theo quy định.")]),
 "tinh-khoan-vay": ("vay", "Tính khoản vay", "Tính tiền trả hàng tháng và tổng lãi khi vay ngân hàng.",
   "Chọn trả theo dư nợ giảm dần hoặc trả đều hàng tháng để so sánh tổng lãi.",
   [("Dư nợ giảm dần khác trả đều thế nào?", "Dư nợ giảm dần: gốc cố định, lãi giảm dần nên tháng đầu trả nhiều nhất. Trả đều: mỗi tháng một số tiền bằng nhau."),
    ("Kết quả có gồm phí không?", "Không. Công cụ chưa tính phí trả nợ sớm, bảo hiểm khoản vay hay lãi suất thả nổi.")]),
 "tinh-chi-phi-mua-oto": ("xe", "Tính chi phí lăn bánh ô tô", "Ước tính giá lăn bánh ô tô gồm lệ phí trước bạ, biển số, đường bộ, đăng kiểm.",
   "Nhập giá xe và sửa các khoản phí theo địa phương để biết tổng tiền cần chuẩn bị.",
   [("Giá lăn bánh gồm những gì?", "Giá xe, lệ phí trước bạ, phí biển số, phí đường bộ, đăng kiểm và bảo hiểm bắt buộc. Có thể thêm bảo hiểm vật chất, phụ kiện."),
    ("Vì sao mỗi nơi một giá?", "Lệ phí trước bạ và phí biển số khác nhau theo địa phương. Hãy sửa số liệu theo nơi bạn đăng ký.")]),
 "lich-am-duong": ("amlich", "Xem lịch âm hôm nay", "Đổi ngày dương sang ngày âm, can chi, theo múi giờ Việt Nam.",
   "Chọn ngày dương để biết ngày tháng năm âm lịch và can chi.",
   [("Lịch âm tính theo múi giờ nào?", "Múi giờ UTC+7 của Việt Nam, nên có thể khác lịch Trung Quốc vài năm."),
    ("Tháng nhuận hiển thị thế nào?", "Tháng nhuận được ghi kèm chữ nhuận bên cạnh số tháng.")])}
PAGES = {"gioi-thieu": ("Giới thiệu", f"{NAME} là bộ công cụ tính toán miễn phí cho người Việt: lương, thuế, điện, vay, lịch. Mọi phép tính chạy ngay trên trình duyệt của bạn, dữ liệu không gửi đi đâu."),
 "lien-he": ("Liên hệ", f"Góp ý, báo sai số liệu hoặc hợp tác quảng cáo: {EMAIL}"),
 "rieng-tu": ("Chính sách riêng tư", "Chúng tôi không thu thập dữ liệu bạn nhập vào công cụ. Trang có thể dùng cookie của Google AdSense và thống kê truy cập để hiển thị quảng cáo và cải thiện dịch vụ. Bạn có thể tắt quảng cáo cá nhân hoá tại adssettings.google.com."),
 "dieu-khoan": ("Điều khoản sử dụng", "Kết quả chỉ để tham khảo, không thay thế tư vấn thuế, pháp lý hay tài chính. Số liệu có thể thay đổi theo quy định mới. Chúng tôi không chịu trách nhiệm cho quyết định dựa trên kết quả này.")}
def head(title, desc, path, extra=""):
    ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS}" crossorigin="anonymous"></script>' if ADS else ""
    return f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | {NAME}</title><meta name="description" content="{desc}"><link rel="canonical" href="{SITE}{BASE}{path}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta name="theme-color" content="#c4161c">
<link rel="stylesheet" href="{BASE}assets/style.css">{extra}{ads}</head>'''
def top():
    nav = "".join(f'<a href="{BASE}{s}/">{t[1]}</a>' for s, t in TOOLS.items())
    return f'<header><a class="logo" href="{BASE}">★ {NAME}</a><nav>{nav}</nav></header>'
def foot():
    links = "".join(f'<a href="{BASE}{s}/">{t[0]}</a>' for s, t in PAGES.items())
    return f'<footer><nav>{links}</nav><small>© {date.today().year} {NAME}. Kết quả chỉ để tham khảo.</small></footer>'
def write(path, html):
    os.makedirs(f"dist/{path}", exist_ok=True)
    open(f"dist/{path}index.html", "w", encoding="utf-8").write(html)
shutil.rmtree("dist", ignore_errors=True); shutil.copytree("assets", "dist/assets")
urls = [""]
write("", head(f"{NAME}: lương Net, tiền điện, lịch âm, khoản vay", "Công cụ miễn phí cho người Việt: tính lương Gross Net, tăng ca, tiền điện, vay ngân hàng, chi phí mua xe, lịch nghỉ lễ, lịch âm.", "")
  + f'<body>{top()}<main><h1>Công cụ tính toán miễn phí cho người Việt</h1><div class="cards">'
  + "".join(f'<a href="{BASE}{s}/"><b>{t[1]}</b><small>{t[2]}</small></a>' for s, t in TOOLS.items()) + f'</div></main>{foot()}</body></html>')
for slug, (key, h1, desc, intro, faq) in TOOLS.items():
    urls.append(slug + "/")
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}, ensure_ascii=False)
    write(slug + "/", head(h1, desc, slug + "/", f'<script type="application/ld+json">{ld}</script>')
      + f'<body data-tool="{key}">{top()}<main><h1>{h1}</h1><p>{intro}</p><div class="g"><form class="c" id="form" onsubmit="return false"></form><div id="out" aria-live="polite"></div></div><p><small id="note"></small></p><div class="ad" id="ad-1"></div>'
      + '<article><h2>Câu hỏi thường gặp</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
      + f'</article></main>{foot()}<script src="{BASE}assets/app.js"></script></body></html>')
for slug, (h1, text) in PAGES.items():
    urls.append(slug + "/")
    write(slug + "/", head(h1, text[:150], slug + "/") + f"<body>{top()}<main><h1>{h1}</h1><p>{text}</p></main>{foot()}</body></html>")
open("dist/404.html", "w", encoding="utf-8").write(head("Không tìm thấy trang", "Trang không tồn tại", "") + f'<body>{top()}<main><h1>Không tìm thấy trang</h1><p><a href="{BASE}">Về trang chủ</a></p></main>{foot()}</body></html>')
open("dist/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{BASE}{u}</loc></url>" for u in urls) + "</urlset>")
open("dist/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}{BASE}sitemap.xml\n")
if os.getenv("CNAME"): open("dist/CNAME", "w").write(os.getenv("CNAME"))
print("Xong:", len(urls) + 1, "trang trong thư mục dist/")
