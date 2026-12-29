"""Tính cước taxi Vinasun theo bậc quãng đường: tra bậc bằng bisect, cước lũy tiến theo từng bậc."""
import re
from bisect import bisect_left

LIMITS = [10, 100, 300]  # ngưỡng bậc theo đơn vị 0,1 km: đến 1 km, đến 10 km, đến 30 km, trên 30 km
RATES = {"4": [12000, 15800, 13600, 11000], "7": [13000, 17600, 15000, 12400]}  # đồng/km mỗi bậc
NAMES = {"4": "xe 4 chỗ", "7": "xe 7 chỗ"}


def money(value):
    """Có sẵn. 188200 -> "188.200đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def show_km(tenths):
    """Có sẵn. 125 -> "12.5 km"."""
    return "%d.%d km" % (tenths // 10, tenths % 10)


def check_car(text):
    """Loại xe "4" hoặc "7"; trả chuỗi đã bỏ khoảng trắng."""
    car = text.strip()
    if car not in RATES:
        raise ValueError("Loại xe phải là 4 hoặc 7")
    return car


def parse_km(text):
    """Đọc quãng đường "12.5" (tối đa một chữ số thập phân, 0.1 đến 999.9); trả số nguyên theo đơn vị 0,1 km."""
    error = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
    text = text.strip()
    # 1 đến 4 chữ số, có thể thêm dấu chấm và đúng 1 chữ số
    if not re.fullmatch(r"[0-9]{1,4}(\.[0-9])?", text):
        raise ValueError(error)

    if "." in text:
        tenths = int(text.replace(".", ""))
    else:
        tenths = int(text) * 10

    if tenths < 1 or tenths > 9999:
        raise ValueError(error)
    return tenths


def tier_of(tenths):
    """Bậc (0 đến 3) của quãng đường; ngưỡng thuộc bậc dưới ("đến 10 km" gồm 10 km). Dùng bisect, không if."""
    return bisect_left(LIMITS, tenths)


def fare(car, tenths):
    """Cước lũy tiến (đồng): mỗi bậc tính phần quãng đường nằm trong bậc đó nhân đơn giá của bậc."""
    lows = [0] + LIMITS
    highs = LIMITS + [tenths]
    total = 0
    for k in range(tier_of(tenths) + 1):
        length = min(tenths, highs[k]) - lows[k]  # phần quãng đường nằm trong bậc k
        total += length * RATES[car][k]
    return total // 10  # đổi từ đơn vị 0,1 km về km


def many_trips(car, text):
    """Đọc "12.5; 0.8; 31" (bỏ phần rỗng); trả list (quãng đường, bậc, cước). Sai một chuyến thì báo "Chuyến thứ <k>: <lỗi>"."""
    parts = [part for part in text.split(";") if part.strip() != ""]
    if not parts:
        raise ValueError("Chưa nhập chuyến nào")

    trips = []
    for k, part in enumerate(parts, start=1):
        try:
            tenths = parse_km(part)
        except ValueError as error:
            raise ValueError(f"Chuyến thứ {k}: {error}")
        trips.append((tenths, tier_of(tenths), fare(car, tenths)))
    return trips