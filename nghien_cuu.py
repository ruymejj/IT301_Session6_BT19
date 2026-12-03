"""So sánh list lồng nhau và list phẳng cho bãi 200 x 50 (bộ nhớ và thời gian đọc ô)."""

import platform
import sys
import timeit

ROWS, COLS = 200, 50
N = 1_000_000
R, C = 123, 37  # ô được đọc thử

# Hai cách lưu cùng một bãi.
nested = [[None] * COLS for _ in range(ROWS)]
flat = [None] * (ROWS * COLS)

# Bộ nhớ của "khung" list (không tính đối tượng xe, vì cả hai đều trỏ tới cùng None).
mem_nested = sys.getsizeof(nested) + sum(sys.getsizeof(row) for row in nested)
mem_flat = sys.getsizeof(flat)

# Đọc một ô N lần. Biến được truyền qua globals để đo đúng thao tác đọc.
env = {"nested": nested, "flat": flat, "r": R, "c": C, "cols": COLS}
t_nested = min(timeit.repeat("nested[r][c]", globals=env, number=N, repeat=5))
t_flat_index = min(timeit.repeat("flat[r * cols + c]", globals=env, number=N, repeat=5))
env["i"] = R * COLS + C
t_flat_pre = min(timeit.repeat("flat[i]", globals=env, number=N, repeat=5))

print(f"Python {platform.python_version()} | {platform.machine()} | {platform.system()} {platform.release()}")
print(f"Bãi {ROWS} x {COLS} = {ROWS * COLS} ô, đọc ô ({R}, {C}) {N:,} lần, lấy min của 5 lần đo")
print()
print(f"{'Cách lưu':<28}{'Bộ nhớ (byte)':>15}{'Thời gian (s)':>16}")
print(f"{'Lồng nhau  lot[r][c]':<28}{mem_nested:>15,}{t_nested:>16.4f}")
print(f"{'Phẳng      flat[r*cols+c]':<28}{mem_flat:>15,}{t_flat_index:>16.4f}")
print(f"{'Phẳng      flat[i] (có sẵn i)':<28}{mem_flat:>15,}{t_flat_pre:>16.4f}")
print()
print(f"Lồng nhau tốn thêm {mem_nested - mem_flat:,} byte "
      f"({(mem_nested / mem_flat - 1) * 100:.1f}%) = {ROWS} header list hàng "
      f"({ROWS} x {sys.getsizeof([])} B) + {ROWS} con trỏ của list ngoài ({ROWS} x 8 B).")
