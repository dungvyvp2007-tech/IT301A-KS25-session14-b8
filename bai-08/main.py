"""Chương trình menu dòng lệnh tồn kho Coolmate. Chạy: python main.py"""
from ton_kho import StockV1, StockV2, make_store, parse, switch, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== COOLMATE - TỒN KHO =====")
    print("1. Tra tồn theo mã")
    print("2. Nhập kho")
    print("3. Xuất kho")
    print("4. Chọn giải pháp sổ tồn")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store(StockV1)
    first_menu = True

    while True:
        if first_menu:
            show_menu()
            first_menu = False
        else:
            print()
            print("[menu chính]")

        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            sku = input("Mã SKU: ").strip().upper()
            try:
                amount = store.stock.qty(sku)
                print(f"{sku}: tồn {amount}")
            except ValueError as exc:
                print(f"Lỗi: {exc}")

        elif choice == "2":
            line = input("Hàng nhập: ")
            try:
                sku, qty = parse(line)
                new_qty = store.stock.add(sku, qty)
                print(f"Đã nhập {qty} {sku}. Tồn: {new_qty}")
            except ValueError as exc:
                print(f"Lỗi: {exc}")

        elif choice == "3":
            line = input("Hàng xuất: ")
            try:
                sku, qty = parse(line)
                new_qty = store.stock.take(sku, qty)
                print(f"Đã xuất {qty} {sku}. Tồn: {new_qty}")
            except ValueError as exc:
                print(f"Lỗi: {exc}")

        elif choice == "4":
            print("1. StockV1 (list)")
            print("2. StockV2 (bảng băm chaining)")
            sub = input("Chọn giải pháp (1-2): ").strip()
            if sub == "1":
                switch(store, StockV1)
                print("Đã chọn giải pháp 1 (StockV1).")
            elif sub == "2":
                switch(store, StockV2)
                print("Đã chọn giải pháp 2 (StockV2).")
            else:
                print("Lỗi: Lựa chọn không hợp lệ")

        elif choice == "5":
            rows = benchmark(SIZES)
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, ms1, ms2 in rows:
                print(f"{n} | {ms1:.1f} | {ms2:.1f}")

        elif choice == "6":
            break

        else:
            print("Lỗi: Lựa chọn không hợp lệ")


if __name__ == "__main__":
    main()
