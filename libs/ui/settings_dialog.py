"""设置对话框：gui 设置 + 数据源选择 + 当前 adapter 配置编辑。

发 ``settings_changed(dict)``，结构 ``{"gui": {...}, "adapter": {id: {...}}}``，
App 收到后写回 Config 并按需刷新。警报线/最大值按当前 unit 输入，保存时
统一转回 mg/dL 内部存储（修正旧代码 unit 语义反转 bug）。所有可见文案走 i18n，
语言切换在保存后由 App 重渲染生效。
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLineEdit,
    QVBoxLayout,
)

from libs import i18n
from libs.theme import scan_themes

_MGDL_PER_MMOLL = 18.018
_TIME_OPTIONS = [1, 6, 12, 24]

# 各 adapter 需在设置里编辑的配置键（key 含 token/secret 时密码模式）
_ADAPTER_FIELDS = {
    "sisensing": ["ss_token", "ss_region", "timeout", "retries", "refresh_interval"],
    "nightscout": ["ns_url", "api_secret", "count"],
}

# 整型字段：保存时转 int，避免 config 存成字符串（adapter 的 int() 兜底之外再加一道）
_INT_FIELDS = {"timeout", "retries", "count", "refresh_interval"}


class SettingsDialog(QDialog):
    settings_changed = Signal(dict)

    def __init__(
        self, gui: dict, adapter_configs: dict, adapter_sources: list[tuple[str, str]], parent=None
    ):
        super().__init__(parent)
        self.setWindowTitle(i18n.t("settings.title"))
        self.setFixedSize(440, 560)
        self._gui = dict(gui)
        self._adapter_configs = {k: dict(v) for k, v in adapter_configs.items()}
        self._sources = adapter_sources
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        is_mmol = self._gui.get("unit", "mmol/L") == "mmol/L"
        self._low_edit = QLineEdit(self._fmt(self._gui.get("low_line", 72), is_mmol))
        self._high_edit = QLineEdit(self._fmt(self._gui.get("high_line", 180), is_mmol))
        self._max_edit = QLineEdit(self._fmt(self._gui.get("max", 270), is_mmol))

        self._theme_combo = QComboBox()
        available = scan_themes()
        self._theme_combo.addItems(available)
        current = self._gui.get("theme", "default")
        if current in available:
            self._theme_combo.setCurrentText(current)
        elif "default" in available:
            self._theme_combo.setCurrentText("default")

        self._unit_combo = QComboBox()
        self._unit_combo.addItems(["mmol/L", "mg/dL"])
        self._unit_combo.setCurrentText(self._gui.get("unit", "mmol/L"))

        self._time_combo = QComboBox()
        self._time_combo.addItems(
            [
                i18n.t("settings.time_1h"),
                i18n.t("settings.time_6h"),
                i18n.t("settings.time_12h"),
                i18n.t("settings.time_24h"),
            ]
        )
        hours = int(self._gui.get("time_range", 6))
        self._time_combo.setCurrentIndex(
            _TIME_OPTIONS.index(hours) if hours in _TIME_OPTIONS else 1
        )

        self._lang_combo = QComboBox()
        # 语言名用其自身文字（i18n 惯例）；"auto" 标签随当前 UI 语言变化，故在此解析
        for label, value in (
            (i18n.t("settings.lang_auto"), "auto"),
            ("简体中文", "zh-cn"),
            ("English", "en"),
        ):
            self._lang_combo.addItem(label, value)
        cur_lang = self._gui.get("language", "auto")
        for i in range(self._lang_combo.count()):
            if self._lang_combo.itemData(i) == cur_lang:
                self._lang_combo.setCurrentIndex(i)
                break

        self._source_combo = QComboBox()
        for aid, name in self._sources:
            self._source_combo.addItem(name, aid)
        active = self._gui.get("active_adapter", "")
        for i in range(self._source_combo.count()):
            if self._source_combo.itemData(i) == active:
                self._source_combo.setCurrentIndex(i)
                break

        form.addRow(i18n.t("settings.low_alert"), self._low_edit)
        form.addRow(i18n.t("settings.high_alert"), self._high_edit)
        form.addRow(i18n.t("settings.max_value"), self._max_edit)
        form.addRow(i18n.t("settings.theme"), self._theme_combo)
        form.addRow(i18n.t("settings.unit"), self._unit_combo)
        form.addRow(i18n.t("settings.time_range"), self._time_combo)
        form.addRow(i18n.t("settings.language"), self._lang_combo)
        form.addRow(i18n.t("settings.data_source"), self._source_combo)
        layout.addLayout(form)

        self._adapter_refs: dict[str, dict[str, QLineEdit]] = {}
        for aid, name in self._sources:
            box = QGroupBox(f"{name} ({aid})")
            bform = QFormLayout(box)
            refs: dict[str, QLineEdit] = {}
            for key in _ADAPTER_FIELDS.get(aid, []):
                le = QLineEdit(str(self._adapter_configs.get(aid, {}).get(key, "")))
                if "token" in key or "secret" in key:
                    le.setEchoMode(QLineEdit.Password)
                bform.addRow(f"{key}:", le)
                refs[key] = le
            self._adapter_refs[aid] = refs
            layout.addWidget(box)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self._apply)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    @staticmethod
    def _fmt(mgdl: float, is_mmol: bool) -> str:
        return f"{mgdl / _MGDL_PER_MMOLL:.1f}" if is_mmol else f"{int(mgdl)}"

    def _apply(self):
        is_mmol = self._unit_combo.currentText() == "mmol/L"
        try:
            low = float(self._low_edit.text())
            high = float(self._high_edit.text())
            mx = float(self._max_edit.text())
            if is_mmol:
                low, high, mx = low * _MGDL_PER_MMOLL, high * _MGDL_PER_MMOLL, mx * _MGDL_PER_MMOLL
        except ValueError:
            return  # 输入非法，不关闭
        gui = {
            "low_line": low,
            "high_line": high,
            "max": mx,
            "theme": self._theme_combo.currentText(),
            "unit": self._unit_combo.currentText(),
            "time_range": _TIME_OPTIONS[self._time_combo.currentIndex()],
            "language": self._lang_combo.currentData(),
            "active_adapter": self._source_combo.currentData(),
        }
        adapter = {}
        for aid, refs in self._adapter_refs.items():
            cfg = {}
            for k, le in refs.items():
                if k in _INT_FIELDS:
                    s = le.text().strip()
                    if s == "":
                        continue  # 留空则不覆盖，沿用 config 现值
                    try:
                        cfg[k] = int(s)
                    except ValueError:
                        return  # 非整数，不关闭（与 low/high/max 校验一致）
                else:
                    cfg[k] = le.text()
            adapter[aid] = cfg
        self.settings_changed.emit({"gui": gui, "adapter": adapter})
        self.accept()
