"""Chế độ demo tương tác: chọn từng thuật toán, đổi tham số rồi chạy lại.

    python demo.py --menu

Ở menu chính gõ số để chạy, hoặc gõ thẳng `tên=giá trị` để đổi tham số, ví dụ
`pop=20 gens=40 mutation=0`. Gõ `p` để xem toàn bộ tham số đang dùng.
"""

from __future__ import annotations

from demo_algorithms import demo_brute_force, demo_greedy, demo_hill_climbing
from demo_ui import BOLD, DIM, GREEN, ORANGE, RESET, header
from ga.algorithm import GAConfig
from ga.baselines import dp_exact
from ga.problem import KnapsackInstance, make_instance

KINDS = ("uncorrelated", "weakly_correlated", "strongly_correlated")
DATA_KEYS = ("instance", "n", "dseed", "kind")

PRESETS = {
    "kp_small": (20, 1, "strongly_correlated"),
    "kp_main": (100, 7, "strongly_correlated"),
    "kp_easy": (100, 7, "uncorrelated"),
    "kp_large": (500, 13, "strongly_correlated"),
}

# tên: (kiểu, tập giá trị cho phép hoặc khoảng [min, max], mô tả)
PARAMS = {
    "instance": (str, tuple(PRESETS), "bộ dữ liệu có sẵn"),
    "n": (int, (2, 2000), "số món đồ"),
    "kind": (str, KINDS, "lớp dữ liệu"),
    "dseed": (int, (0, 10**6), "seed sinh dữ liệu"),
    "pop": (int, (2, 5000), "GA: số cá thể"),
    "gens": (int, (1, 5000), "GA: số thế hệ"),
    "seed": (int, (0, 10**6), "seed ngẫu nhiên của GA và leo đồi"),
    "mutation": (float, (0.0, 50.0), "GA: bội số của tỉ lệ đột biến chuẩn 1/n"),
    "elitism": (int, (0, 100), "GA: số cá thể tinh hoa"),
    "selection": (str, ("tournament", "roulette", "rank"), "GA: cách chọn lọc"),
    "crossover": (str, ("one_point", "two_point", "uniform"), "GA: cách lai ghép"),
    "budget": (int, (0, 10**7), "leo đồi: ngân sách fitness, 0 là bằng GA"),
    "bf_n": (int, (4, 22), "vét cạn: số món tối đa được duyệt"),
    "slow": (int, (0, 1), "1 là chạy chậm cho dễ quay video"),
}


def default_state(instance: str = "kp_main") -> dict:
    n, dseed, kind = PRESETS[instance]
    return dict(instance=instance, n=n, dseed=dseed, kind=kind, pop=60, gens=150,
                seed=7, mutation=1.0, elitism=2, selection="tournament",
                crossover="one_point", budget=0, bf_n=18, slow=0)


def _set_one(state: dict, key: str, raw: str) -> str | None:
    """Đổi một tham số, trả về thông báo lỗi hoặc None nếu ổn."""
    if key not in PARAMS:
        return f"không có tham số '{key}', gõ p để xem danh sách"
    kind, allowed, _ = PARAMS[key]
    try:
        value = kind(raw)
    except ValueError:
        return f"{key} cần kiểu {kind.__name__}, nhận '{raw}'"
    if kind is str:
        if value not in allowed:
            return f"{key} phải là một trong {', '.join(allowed)}"
    elif not allowed[0] <= value <= allowed[1]:
        return f"{key} phải nằm trong [{allowed[0]}, {allowed[1]}]"
    if key == "instance":
        state.update({k: v for k, v in default_state(value).items() if k in DATA_KEYS})
        return None
    state[key] = value
    if key in DATA_KEYS:
        state["instance"] = "tuỳ chỉnh"
    return None


def apply_settings(state: dict, text: str) -> list[str]:
    """Đọc chuỗi `a=1 b=2`, đổi state, trả về danh sách lỗi (rỗng là ổn)."""
    errors = []
    for token in text.split():
        key, sep, raw = token.partition("=")
        err = _set_one(state, key, raw) if sep and raw else f"'{token}' cần dạng tên=giá trị"
        if err:
            errors.append(err)
    if state["elitism"] >= state["pop"]:
        state["elitism"] = state["pop"] - 1
        errors.append(f"elitism phải nhỏ hơn pop, đã đưa về {state['elitism']}")
    return errors


def build_instance(state: dict) -> KnapsackInstance:
    return make_instance(state["n"], seed=state["dseed"], kind=state["kind"],
                         name=state["instance"])


def build_config(state: dict) -> GAConfig:
    return GAConfig(
        pop_size=state["pop"], generations=state["gens"], selection=state["selection"],
        crossover=state["crossover"], mutation_scale=state["mutation"],
        elitism=state["elitism"], seed=state["seed"], label="demo",
    )


def show_state(state: dict) -> None:
    header("THAM SỐ ĐANG DÙNG")
    for key, (_, allowed, note) in PARAMS.items():
        hint = f" ({'/'.join(allowed)})" if isinstance(allowed[0], str) else ""
        print(f"  {BOLD}{key:<10}{RESET} = {GREEN}{state[key]!s:<20}{RESET}"
              f"{DIM}{note}{hint}{RESET}")
    print(f"\n  {DIM}Đổi bằng cách gõ, ví dụ: pop=20 gens=40 mutation=0{RESET}")


MENU = f"""
  {BOLD}MENU DEMO{RESET}
   1  Giải thuật tiến hoá (GA)
   2  Vét cạn
   3  Leo đồi
   4  Tham lam
   5  So sánh các thuật toán (GA, vét cạn nếu n <= 20, leo đồi, tham lam, QHĐ)
   6  Kịch bản đầy đủ 5 cảnh
   p  Xem tham số     r  Đặt lại mặc định     q  Thoát
  {DIM}Hoặc gõ thẳng tên=giá trị để đổi tham số, ví dụ: pop=20 mutation=0{RESET}"""


def run_menu(scripted_demo) -> int:
    """`scripted_demo(state)` chạy kịch bản 5 cảnh, do demo.py truyền vào."""
    from demo import scene_compare, scene_evolution, scene_solution

    state = default_state()
    while True:
        inst = build_instance(state)
        cfg = build_config(state)
        budget = state["budget"] or cfg.pop_size * (cfg.generations + 1)
        slow = 0.18 if state["slow"] else 0.0
        print(MENU)
        print(f"  {DIM}Bài: {inst.name}, n = {inst.n}, {inst.kind}, sức chứa "
              f"{inst.capacity}{RESET}")
        try:
            choice = input("\n  Chọn > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if choice in ("q", "quit", "exit"):
            return 0
        if choice == "p":
            show_state(state)
        elif choice == "r":
            state = default_state()
            print(f"  {GREEN}Đã đặt lại tham số mặc định.{RESET}")
        elif "=" in choice:
            for err in apply_settings(state, choice):
                print(f"  {ORANGE}{err}{RESET}")
        elif choice in ("1", "2", "3", "4", "5", "6"):
            dp = dp_exact(inst)
            if choice == "1":
                res = scene_evolution(inst, cfg, dp.value, slow, False)
                scene_solution(inst, res, False)
            elif choice == "2":
                demo_brute_force(inst, dp.value, state["bf_n"], state["kind"], state["dseed"])
            elif choice == "3":
                demo_hill_climbing(inst, dp.value, budget, state["seed"], slow)
            elif choice == "4":
                demo_greedy(inst, dp.value)
            elif choice == "5":
                res = scene_evolution(inst, cfg, dp.value, slow, False)
                scene_compare(inst, res, dp, budget, state["seed"], False)
            else:
                scripted_demo(state)
        elif choice:
            print(f"  {ORANGE}Không hiểu '{choice}'.{RESET}")
