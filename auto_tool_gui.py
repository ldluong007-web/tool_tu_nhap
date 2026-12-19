"""Floating desktop GUI for scrolling active Chrome and typing Vietnamese column/grouped data."""

import random
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

from win_input import (
    find_chrome_hwnd,
    focus_chrome_center,
    scroll_wheel_down,
    scroll_wheel_up,
    type_vietnamese_text,
)

SEPARATOR_OPTIONS = {
    "Xuống dòng (Enter)": "\n",
    "2 lần Enter": "\n\n",
    "Khoảng trắng": " ",
    "Dấu phẩy (, )": ", ",
}


class AutoWebToolApp:
    """Tkinter GUI combining Chrome auto-scroll and 1-column/grouped Vietnamese auto-typing."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Auto Web Tool - Cuộn & Viết Tiếng Việt")
        self.root.geometry("620x740")
        self.root.attributes("-topmost", True)

        self.scroll_stop_event = threading.Event()
        self.type_stop_event = threading.Event()
        self.column_items: list[str] = []
        self.item_groups: dict[int, str] = {}
        self.next_group_num = 1

        self._build_ui()

    def _build_ui(self) -> None:
        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Topbar ---
        top_bar = ttk.Frame(main_frame)
        top_bar.pack(fill=tk.X, pady=(0, 8))
        self.topmost_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            top_bar,
            text="Luôn hiện cửa sổ này trên cùng",
            variable=self.topmost_var,
            command=lambda: self.root.attributes("-topmost", self.topmost_var.get()),
        ).pack(side=tk.LEFT)

        # --- Section 1: Chrome Auto Scroll ---
        scroll_group = ttk.LabelFrame(main_frame, text="1. Tự động cuộn trang Google Chrome đang mở", padding=10)
        scroll_group.pack(fill=tk.X, pady=(0, 10))

        row1 = ttk.Frame(scroll_group)
        row1.pack(fill=tk.X)
        ttk.Label(row1, text="Tổng thời gian (phút):").pack(side=tk.LEFT)
        self.total_minutes_var = tk.StringVar(value="10")
        ttk.Entry(row1, textvariable=self.total_minutes_var, width=6).pack(side=tk.LEFT, padx=(4, 14))

        ttk.Label(row1, text="Chu kỳ cuộn (giây):").pack(side=tk.LEFT)
        self.interval_sec_var = tk.StringVar(value="60")
        ttk.Entry(row1, textvariable=self.interval_sec_var, width=6).pack(side=tk.LEFT, padx=(4, 14))

        self.btn_start_scroll = ttk.Button(row1, text="Bắt đầu cuộn", command=self.start_scroll)
        self.btn_start_scroll.pack(side=tk.LEFT, padx=(0, 6))
        self.btn_stop_scroll = ttk.Button(row1, text="Dừng", command=self.stop_scroll, state=tk.DISABLED)
        self.btn_stop_scroll.pack(side=tk.LEFT)

        # --- Section 2: Paste & Convert to 1-Column Data ---
        input_group = ttk.LabelFrame(
            main_frame,
            text="2. Chuyển dữ liệu phải nhập vào (mỗi dòng = 1 mục dữ liệu)",
            padding=10,
        )
        input_group.pack(fill=tk.X, pady=(0, 10))

        self.raw_text = tk.Text(input_group, height=4, font=("Segoe UI", 10), wrap=tk.WORD)
        self.raw_text.pack(fill=tk.X)
        self.raw_text.insert(
            "1.0",
            "Tôi đã đọc kỹ nội dung chương này và hiểu rõ kiến thức trọng tâm.\n"
            "Phần giải thích giúp tôi nắm được cách JavaScript hoạt động trong trình duyệt.\n"
            "Tôi sẵn sàng áp dụng kiến thức vào phần tiếp theo.",
        )

        btn_row = ttk.Frame(input_group)
        btn_row.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(btn_row, text="Chuyển vào cột dữ liệu", command=self.load_column_data).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(btn_row, text="Xóa trắng", command=self.clear_all_data).pack(side=tk.LEFT)

        # --- Section 3: 1-Column Display Table with Grouping ---
        table_group = ttk.LabelFrame(
            main_frame,
            text="3. Cột dữ liệu & Nhóm nội dung (giữ Ctrl/Shift để chọn nhiều dòng)",
            padding=10,
        )
        table_group.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        group_btn_row = ttk.Frame(table_group)
        group_btn_row.pack(fill=tk.X, pady=(0, 6))
        ttk.Button(group_btn_row, text="Nhóm các dòng đang chọn", command=self.group_selected_rows).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        ttk.Button(group_btn_row, text="Bỏ nhóm", command=self.ungroup_selected_rows).pack(side=tk.LEFT, padx=(0, 12))

        ttk.Label(group_btn_row, text="Ngăn cách:").pack(side=tk.LEFT)
        self.sep_var = tk.StringVar(value="Xuống dòng (Enter)")
        ttk.Combobox(
            group_btn_row,
            textvariable=self.sep_var,
            values=list(SEPARATOR_OPTIONS.keys()),
            state="readonly",
            width=18,
        ).pack(side=tk.LEFT, padx=(4, 0))

        tree_frame = ttk.Frame(table_group)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("stt", "group", "content")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=7, selectmode="extended")
        self.tree.heading("stt", text="STT")
        self.tree.heading("group", text="Nhóm")
        self.tree.heading("content", text="Nội dung cột dữ liệu")
        self.tree.column("stt", width=45, anchor=tk.CENTER, stretch=False)
        self.tree.column("group", width=75, anchor=tk.CENTER, stretch=False)
        self.tree.column("content", width=440, anchor=tk.W)

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --- Section 4: Type into Editable Box ---
        type_group = ttk.LabelFrame(
            main_frame,
            text="4. Tự động viết tiếng Việt (chỉ viết vào ô bạn đặt con trỏ)",
            padding=10,
        )
        type_group.pack(fill=tk.X)

        speed_row = ttk.Frame(type_group)
        speed_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(speed_row, text="Độ trễ phím (ms):").pack(side=tk.LEFT)
        self.delay_min_var = tk.StringVar(value="30")
        self.delay_max_var = tk.StringVar(value="70")
        ttk.Entry(speed_row, textvariable=self.delay_min_var, width=5).pack(side=tk.LEFT, padx=(4, 4))
        ttk.Label(speed_row, text="-").pack(side=tk.LEFT)
        ttk.Entry(speed_row, textvariable=self.delay_max_var, width=5).pack(side=tk.LEFT, padx=(4, 12))

        ttk.Label(speed_row, text="Nghỉ giữa mục (s):").pack(side=tk.LEFT)
        self.item_pause_var = tk.StringVar(value="0.5")
        ttk.Entry(speed_row, textvariable=self.item_pause_var, width=5).pack(side=tk.LEFT, padx=(4, 10))

        self.auto_advance_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(speed_row, text="Tự chuyển dòng", variable=self.auto_advance_var).pack(side=tk.LEFT)

        action_row = ttk.Frame(type_group)
        action_row.pack(fill=tk.X)
        self.btn_type_single = ttk.Button(
            action_row,
            text="Viết 1 dòng đang chọn (3s)",
            command=lambda: self.start_typing(mode="single"),
        )
        self.btn_type_single.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_type_group = ttk.Button(
            action_row,
            text="Viết liên tục nhóm / các dòng đã chọn (3s)",
            command=lambda: self.start_typing(mode="group"),
        )
        self.btn_type_group.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_stop_type = ttk.Button(action_row, text="Dừng viết", command=self.stop_typing, state=tk.DISABLED)
        self.btn_stop_type.pack(side=tk.LEFT)

        # --- Status Bar ---
        self.status_var = tk.StringVar(value="Sẵn sàng. Hãy nạp dữ liệu và chọn dòng hoặc nhóm cần viết.")
        ttk.Label(main_frame, textvariable=self.status_var, foreground="#1e40af", wraplength=580).pack(
            fill=tk.X, pady=(8, 0)
        )

        self.load_column_data()

    def set_status(self, message: str) -> None:
        self.root.after(0, lambda: self.status_var.set(message))

    def _refresh_tree(self, select_indices: list[int] | None = None) -> None:
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        for idx, item in enumerate(self.column_items):
            group_label = self.item_groups.get(idx, "")
            preview = item.replace("\n", " ")
            self.tree.insert("", tk.END, iid=str(idx), values=(idx + 1, group_label, preview))

        if select_indices:
            valid = [str(i) for i in select_indices if 0 <= i < len(self.column_items)]
            if valid:
                self.tree.selection_set(valid)
                self.tree.focus(valid[0])
                self.tree.see(valid[0])

    def load_column_data(self) -> None:
        raw = self.raw_text.get("1.0", tk.END).strip()
        if "---" in raw:
            items = [part.strip() for part in raw.split("---") if part.strip()]
        else:
            items = [line.strip() for line in raw.splitlines() if line.strip()]

        self.column_items = items
        self.item_groups.clear()
        self.next_group_num = 1
        self._refresh_tree(select_indices=[0] if items else None)

        if items:
            self.set_status(f"Đã nạp {len(items)} dòng vào cột dữ liệu.")
        else:
            self.set_status("Chưa có dữ liệu. Hãy dán nội dung vào ô phía trên.")

    def clear_all_data(self) -> None:
        self.raw_text.delete("1.0", tk.END)
        self.load_column_data()

    def group_selected_rows(self) -> None:
        selected = [int(i) for i in self.tree.selection()]
        if len(selected) < 2:
            messagebox.showinfo("Chọn nhiều dòng", "Hãy giữ Ctrl hoặc Shift để chọn ít nhất 2 dòng cần nhóm lại.")
            return

        group_name = f"Nhóm {self.next_group_num}"
        self.next_group_num += 1
        for idx in sorted(selected):
            self.item_groups[idx] = group_name

        self._refresh_tree(select_indices=sorted(selected))
        self.set_status(f"Đã gộp {len(selected)} dòng vào {group_name}.")

    def ungroup_selected_rows(self) -> None:
        selected = [int(i) for i in self.tree.selection()]
        if not selected:
            return
        for idx in selected:
            self.item_groups.pop(idx, None)
        self._refresh_tree(select_indices=selected)
        self.set_status("Đã bỏ nhóm cho các dòng đang chọn.")

    # --- Scroll handlers ---
    def start_scroll(self) -> None:
        try:
            total_sec = float(self.total_minutes_var.get()) * 60.0
            interval_sec = float(self.interval_sec_var.get())
        except ValueError:
            messagebox.showerror("Lỗi nhập liệu", "Thời gian và chu kỳ cuộn phải là số.")
            return

        hwnd = find_chrome_hwnd("Google Chrome")
        if not hwnd:
            messagebox.showwarning("Không thấy Chrome", "Không tìm thấy cửa sổ Google Chrome nào đang mở.")
            return

        self.scroll_stop_event.clear()
        self.btn_start_scroll.config(state=tk.DISABLED)
        self.btn_stop_scroll.config(state=tk.NORMAL)

        threading.Thread(target=self._scroll_worker, args=(hwnd, total_sec, interval_sec), daemon=True).start()

    def stop_scroll(self) -> None:
        self.scroll_stop_event.set()
        self.set_status("Đang dừng cuộn...")

    def _scroll_worker(self, hwnd: int, total_sec: float, interval_sec: float) -> None:
        try:
            focus_chrome_center(hwnd)
            scroll_wheel_up(15)
            end_time = time.monotonic() + total_sec
            step = 0
            while not self.scroll_stop_event.is_set():
                remaining = end_time - time.monotonic()
                if remaining <= 0:
                    break
                scroll_wheel_down(random.randint(3, 5))
                step += 1
                self.set_status(f"Đang cuộn Chrome: lần {step} (còn lại ~{int(remaining)} giây).")
                sleep_left = min(interval_sec, max(0.0, end_time - time.monotonic()))
                if self.scroll_stop_event.wait(timeout=sleep_left):
                    break

            if not self.scroll_stop_event.is_set():
                scroll_wheel_down(8)
                self.set_status(f"Hoàn tất cuộn Chrome ({step} lần cuộn).")
            else:
                self.set_status("Đã dừng cuộn Chrome.")
        finally:
            self.root.after(0, lambda: self.btn_start_scroll.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.btn_stop_scroll.config(state=tk.DISABLED))

    # --- Typing handlers ---
    def _resolve_indices_for_typing(self, mode: str) -> list[int]:
        selected = sorted(int(i) for i in self.tree.selection())
        if not selected:
            return []

        if mode == "single":
            return [selected[0]]

        # Group mode: if multiple rows selected, type them in order;
        # if 1 row selected and it belongs to a group, expand to all rows in that group.
        if len(selected) > 1:
            return selected

        group_name = self.item_groups.get(selected[0])
        if group_name:
            return [idx for idx in range(len(self.column_items)) if self.item_groups.get(idx) == group_name]
        return selected

    def start_typing(self, mode: str) -> None:
        indices = self._resolve_indices_for_typing(mode)
        if not indices:
            messagebox.showinfo("Chưa chọn dòng", "Hãy chọn ít nhất 1 dòng hoặc 1 nhóm trong bảng để viết.")
            return

        try:
            d_min = int(self.delay_min_var.get())
            d_max = int(self.delay_max_var.get())
            item_pause = float(self.item_pause_var.get())
        except ValueError:
            messagebox.showerror("Lỗi nhập liệu", "Độ trễ phím và thời gian nghỉ giữa mục phải là số.")
            return

        separator = SEPARATOR_OPTIONS.get(self.sep_var.get(), "\n")
        self.type_stop_event.clear()
        self.btn_type_single.config(state=tk.DISABLED)
        self.btn_type_group.config(state=tk.DISABLED)
        self.btn_stop_type.config(state=tk.NORMAL)

        threading.Thread(
            target=self._type_worker,
            args=(indices, separator, d_min, d_max, item_pause),
            daemon=True,
        ).start()

    def stop_typing(self) -> None:
        self.type_stop_event.set()
        self.set_status("Đang dừng viết...")

    def _type_worker(
        self,
        indices: list[int],
        separator: str,
        d_min: int,
        d_max: int,
        item_pause: float,
    ) -> None:
        try:
            for sec in (3, 2, 1):
                if self.type_stop_event.is_set():
                    self.set_status("Đã hủy thao tác viết.")
                    return
                self.set_status(f"Còn {sec}s: Hãy bấm chuột vào ô ĐƯỢC PHÉP VIẾT trên Chrome...")
                time.sleep(1)

            total = len(indices)
            for pos, idx in enumerate(indices):
                if self.type_stop_event.is_set():
                    self.set_status("Đã dừng viết giữa chừng.")
                    return

                text_to_type = self.column_items[idx]
                self.set_status(f"Đang viết mục {pos + 1}/{total} (dòng #{idx + 1})...")
                completed = type_vietnamese_text(
                    text=text_to_type,
                    delay_ms_min=d_min,
                    delay_ms_max=d_max,
                    stop_event=self.type_stop_event,
                )
                if not completed:
                    self.set_status("Đã dừng viết giữa chừng.")
                    return

                if pos < total - 1:
                    if separator:
                        type_vietnamese_text(
                            text=separator,
                            delay_ms_min=d_min,
                            delay_ms_max=d_max,
                            stop_event=self.type_stop_event,
                        )
                    if item_pause > 0 and self.type_stop_event.wait(timeout=item_pause):
                        self.set_status("Đã dừng viết giữa chừng.")
                        return

            self.set_status(f"Đã viết xong liên tục {total} mục vào ô đã chỉ định!")
            last_idx = indices[-1]
            if self.auto_advance_var.get() and last_idx + 1 < len(self.column_items):
                self.root.after(0, lambda: self._select_row(str(last_idx + 1)))
        finally:
            self.root.after(0, lambda: self.btn_type_single.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.btn_type_group.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.btn_stop_type.config(state=tk.DISABLED))

    def _select_row(self, row_id: str) -> None:
        self.tree.selection_set(row_id)
        self.tree.focus(row_id)
        self.tree.see(row_id)


def main() -> None:
    root = tk.Tk()
    AutoWebToolApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
