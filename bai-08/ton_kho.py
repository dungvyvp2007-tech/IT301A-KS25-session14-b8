"""Sổ tồn kho theo mã SKU của Coolmate, hai giải pháp cùng giao diện."""
import re
import timeit

_SKU_RE = re.compile(r"^[A-Z0-9-]{3,15}$")
_LINE_RE = re.compile(r"^\s*([A-Za-z0-9-]+)\s*[xX]\s*(\d+)\s*$")


def _normalize_sku(sku):
    """Chuẩn hóa SKU về chữ in hoa."""
    return sku.strip().upper()


def _hash_slot(sku, capacity):
    """Hàm băm FNV-1a 32-bit tự cài (không dùng dict/set hay hash ngẫu nhiên)."""
    h = 2166136261
    for ch in sku:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return h % capacity


class StockV1:
    """Giải pháp 1. Lỗi: "Không có mã <SKU>", "Không đủ hàng <SKU> (còn <k>)"."""

    def __init__(self):
        self._rows = []                        # list các cặp [sku, số lượng]

    def _find_row(self, sku):
        for row in self._rows:
            if row[0] == sku:
                return row
        return None

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        code = _normalize_sku(sku)
        row = self._find_row(code)
        if row is None:
            self._rows.append([code, qty])
            return qty
        row[1] += qty
        return row[1]

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        code = _normalize_sku(sku)
        row = self._find_row(code)
        if row is None:
            raise ValueError(f"Không có mã {code}")
        if row[1] < qty:
            raise ValueError(f"Không đủ hàng {code} (còn {row[1]})")
        row[1] -= qty
        return row[1]

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        code = _normalize_sku(sku)
        row = self._find_row(code)
        if row is None:
            raise ValueError(f"Không có mã {code}")
        return row[1]

    def size(self):
        """Số mã SKU khác nhau."""
        return len(self._rows)

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        return [(row[0], row[1]) for row in self._rows]


class StockV2:
    """Giải pháp 2: bảng băm chaining tự cài (không dùng dict, set), giữ hệ số tải không quá 0,75."""

    def __init__(self):
        self._capacity = 8
        self._buckets = [[] for _ in range(8)]
        self._size = 0

    def _rehash(self):
        new_capacity = self._capacity * 2
        new_buckets = [[] for _ in range(new_capacity)]
        for bucket in self._buckets:
            for sku, amount in bucket:
                slot = _hash_slot(sku, new_capacity)
                new_buckets[slot].append([sku, amount])
        self._capacity = new_capacity
        self._buckets = new_buckets

    def _find_entry(self, sku):
        slot = _hash_slot(sku, self._capacity)
        for entry in self._buckets[slot]:
            if entry[0] == sku:
                return entry
        return None

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        code = _normalize_sku(sku)
        entry = self._find_entry(code)
        if entry is not None:
            entry[1] += qty
            return entry[1]

        # Kiểm tra hệ số tải trước khi chèn mục mới (không vượt quá 0.75)
        if (self._size + 1) / self._capacity > 0.75:
            self._rehash()

        slot = _hash_slot(code, self._capacity)
        self._buckets[slot].append([code, qty])
        self._size += 1
        return qty

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        code = _normalize_sku(sku)
        entry = self._find_entry(code)
        if entry is None:
            raise ValueError(f"Không có mã {code}")
        if entry[1] < qty:
            raise ValueError(f"Không đủ hàng {code} (còn {entry[1]})")
        entry[1] -= qty
        return entry[1]

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        code = _normalize_sku(sku)
        entry = self._find_entry(code)
        if entry is None:
            raise ValueError(f"Không có mã {code}")
        return entry[1]

    def size(self):
        """Số mã SKU khác nhau."""
        return self._size

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        result = []
        for bucket in self._buckets:
            for sku, amount in bucket:
                result.append((sku, amount))
        return result


class Store:
    """Có sẵn. Kho: sổ tồn đang dùng."""

    def __init__(self, stock):
        self.stock = stock


def make_store(cls=StockV1):
    """Có sẵn. Kho mẫu: 6 mã."""
    stock = cls()
    for sku, qty in (("AT-BASIC-M", 120), ("AT-BASIC-L", 80), ("QJ-SHORT-M", 45), ("TAT-COTTON", 300), ("AK-GIO-XL", 12), ("QL-JOG-L", 0)):
        stock.add(sku, qty)
    return Store(stock)


def parse(text):
    """(SKU in hoa, số lượng) từ "SKU xSỐ"; SKU 3 đến 15 ký tự chữ, số, gạch ngang; số lượng 1 đến 10000."""
    raw = text.strip()
    match = _LINE_RE.match(text)
    if not match:
        raise ValueError(f"Dòng hàng sai dạng: {raw}")

    sku = match.group(1).upper()
    qty = int(match.group(2))
    if not _SKU_RE.match(sku) or not (1 <= qty <= 10000):
        raise ValueError(f"Dòng hàng sai dạng: {raw}")
    return sku, qty


def switch(store, cls):
    """Đổi giải pháp, giữ nguyên mọi mã và tồn."""
    new_stock = cls()
    for sku, amount in store.stock.pairs():
        new_stock.add(sku, amount)
    store.stock = new_stock
    return store


def workload(cls, n):
    """Có sẵn. Nhập n mã, rồi n lần xuất kho và n lần tra."""
    s = cls()
    for i in range(n):
        s.add("SKU%06d" % i, 5)
    for i in range(n):
        s.take("SKU%06d" % ((i * 7919) % n), 1)
        s.qty("SKU%06d" % ((i * 104729) % n))


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    rows = []
    for n in sizes:
        ms1 = timeit.timeit(lambda n=n: workload(StockV1, n), number=1) * 1000.0
        ms2 = timeit.timeit(lambda n=n: workload(StockV2, n), number=1) * 1000.0
        rows.append((n, ms1, ms2))
    return rows
