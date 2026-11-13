"""Các màn demo riêng cho ba thuật toán đối chứng: vét cạn, leo đồi, tham lam.

Mỗi hàm in diễn biến theo kiểu kể chuyện, rồi kết bằng một dòng tóm tắt có
độ lệch so với nghiệm tối ưu của quy hoạch động.
"""

from __future__ import annotations

import sys
import time

from demo_ui import BLUE, BOLD, DIM, GREEN, ORANGE, RESET, bar, header, rule
from ga.baselines import (
    BaselineResult, brute_force, dp_exact, gap_percent, greedy_ratio, hill_climbing,
)
from ga.problem import KnapsackInstance, make_instance

MAX_CLIMB_LINES = 12


def summary(label: str, value: int, optimum: int, runtime: float, evals: int) -> None:
    gap = gap_percent(value, optimum)
    colour = GREEN if gap == 0 else ORANGE
    rule()
    print(f"  {label}: giá trị {BOLD}{value}{RESET}, tối ưu {optimum}, "
          f"lệch {colour}{gap:.2f}%{RESET}")
    print(f"  Thời gian {runtime:.3f} giây, gọi hàm đánh giá {evals} lần.")


def demo_greedy(inst: KnapsackInstance, optimum: int) -> BaselineResult:
    header("THAM LAM THEO MẬT ĐỘ GIÁ TRỊ / TRỌNG LƯỢNG")
    print("  Xếp các món theo mật độ giảm dần, món nào còn vừa túi thì lấy luôn,")
    print("  không bao giờ xét lại. Chỉ một lượt duyệt nên rất nhanh.")
    print()
    res = greedy_ratio(inst)
    order = sorted(range(inst.n), key=inst.ratio, reverse=True)
    print(f"  {'Hạng':>5}{'Món':>6}{'Giá trị':>9}{'Trọng lượng':>13}"
          f"{'Mật độ':>9}{'Tổng TL':>9}  Quyết định")
    rule()
    weight = 0
    for rank, i in enumerate(order[:12], start=1):
        if res.genes[i]:
            weight += inst.weights[i]
            action = f"{GREEN}lấy{RESET}"
        else:
            action = f"{ORANGE}bỏ (quá tải){RESET}"
        print(f"  {rank:>5}{i:>6}{inst.values[i]:>9}{inst.weights[i]:>13}"
              f"{inst.ratio(i):>9.3f}{weight:>9}  {action}")
    if inst.n > 12:
        print(f"  {DIM}... còn {inst.n - 12} món nữa{RESET}")
    print()
    print(f"  Túi đầy {BOLD}{res.weight}/{inst.capacity}{RESET} "
          f"({100 * res.weight / inst.capacity:.1f}%), mang {sum(res.genes)} món.")
    summary("Tham lam", res.value, optimum, res.runtime, res.evaluations)
    if gap_percent(res.value, optimum) > 0:
        print(f"  {DIM}Không xét lại quyết định cũ nên có thể bỏ lỡ tổ hợp tốt hơn.{RESET}")
    return res


def demo_hill_climbing(
    inst: KnapsackInstance, optimum: int, budget: int, seed: int, slow: float
) -> BaselineResult:
    header("LEO ĐỒI LẬT BIT")
    print("  Bắt đầu từ một lời giải ngẫu nhiên, lật từng bit, nhận ngay hàng xóm tốt hơn.")
    print("  Hết hàng xóm tốt hơn nghĩa là kẹt ở cực trị địa phương, khi đó khởi động lại.")
    print(f"  Ngân sách {BOLD}{budget}{RESET} lần gọi fitness, seed = {seed}.")
    print()
    print(f"  {'Lần leo':>8}{'Kẹt ở':>9}{'Tốt nhất':>10}{'Đã dùng ngân sách':>20}")
    rule()
    climbs = {"n": 0}

    def on_climb(k: int, local: int, best: int, used: int) -> None:
        climbs["n"] = k
        if k > MAX_CLIMB_LINES:
            return
        mark = f" {GREEN}◄ kỷ lục mới{RESET}" if local == best else ""
        print(f"  {k:>8}{local:>9}{best:>10}{100 * used / budget:>19.0f}%"
              f"  {bar(used / budget, 16)}{mark}")
        if slow:
            time.sleep(slow)

    res = hill_climbing(inst, budget, seed, on_climb=on_climb)
    if climbs["n"] > MAX_CLIMB_LINES:
        print(f"  {DIM}... còn {climbs['n'] - MAX_CLIMB_LINES} lần leo nữa, không in hết{RESET}")
    summary(f"Leo đồi ({climbs['n']} lần khởi động)", res.value, optimum,
            res.runtime, res.evaluations)
    print(f"  {DIM}Mỗi lần leo chỉ nhìn được hàng xóm cách một bit, nên không vượt "
          f"nổi đỉnh đồi gần nhất.{RESET}")
    return res


def demo_brute_force(
    inst: KnapsackInstance, optimum: int, max_n: int, kind: str, data_seed: int
) -> BaselineResult:
    header("VÉT CẠN 2^n")
    target = inst
    if inst.n > max_n:
        target = make_instance(max_n, seed=data_seed, kind=kind, name=f"{inst.name}-{max_n}")
        optimum = dp_exact(target).value
        print(f"  Bài đang chọn có n = {inst.n}, vét cạn không kham nổi.")
        print(f"  {ORANGE}Dùng bản thu nhỏ n = {max_n} cùng lớp dữ liệu để minh hoạ.{RESET}")
    print(f"  Thử lần lượt cả {BOLD}2^{target.n} = {2 ** target.n:,}{RESET} tổ hợp, "
          f"giữ tổ hợp tốt nhất vừa túi.")
    print()
    print(f"  {BLUE}Thêm một món, thời gian tăng gấp đôi:{RESET}")
    print(f"  {'n':>4}{'Số tổ hợp':>14}{'Thời gian':>12}")
    for n in range(10, target.n - 1, 2):
        sub = make_instance(n, seed=data_seed, kind=kind)
        print(f"  {n:>4}{2 ** n:>14,}{brute_force(sub).runtime:>11.3f}s")
    print()

    live = sys.stdout.isatty()    # ghi đè một dòng chỉ hợp với terminal thật

    def on_progress(done: int, best: int) -> None:
        if not live:
            return
        pct = done / 2 ** target.n
        print(f"\r  Đang duyệt {bar(pct, 28)} {100 * pct:5.1f}%  tốt nhất {best}   ",
              end="", flush=True)

    res = brute_force(target, on_progress=on_progress)
    print(f"{chr(13) if live else ''}  Duyệt xong {bar(1.0, 28)} 100.0%  tốt nhất {res.value}")
    summary(f"Vét cạn n = {target.n}", res.value, optimum, res.runtime, res.evaluations)
    years = 2 ** 100 * res.runtime / 2 ** target.n / 3.15e7
    print(f"  {DIM}Với tốc độ này, n = 100 cần khoảng {years:.1e} năm.{RESET}")
    return res
