"""关于对话框：应用名 / 版本 / 作者 / Github 更新链接。

版本号由 ``libs.version.get_version`` 从 pyproject.toml 读取；作者与
Github 链接固定。"检查更新"用 QLabel 富文本超链接，``setOpenExternalLinks``
使其自动调用系统默认浏览器打开 releases 页面。
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QVBoxLayout

from libs import i18n

# releases 页面（"检查更新"跳转目标）
_GITHUB_RELEASES = "https://github.com/Enigma-Soul/night-watcher/releases"


class AboutDialog(QDialog):
    """关于 NightWatcher。"""

    def __init__(self, version: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(i18n.t("about.title"))
        self.setFixedSize(300, 220)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        name = QLabel("<h3>NightWatcher</h3>")
        name.setAlignment(Qt.AlignCenter)
        layout.addWidget(name)

        ver = QLabel(i18n.t("about.version", version=version))
        ver.setAlignment(Qt.AlignCenter)
        layout.addWidget(ver)

        author = QLabel(i18n.t("about.author", author="Enigma_Soul"))
        author.setAlignment(Qt.AlignCenter)
        layout.addWidget(author)

        # setOpenExternalLinks 使 <a> 自动用默认浏览器打开
        link = QLabel(f'<a href="{_GITHUB_RELEASES}">{i18n.t("about.check_update")}</a>')
        link.setAlignment(Qt.AlignCenter)
        link.setOpenExternalLinks(True)
        link.setTextInteractionFlags(Qt.TextBrowserInteraction)
        layout.addWidget(link)

        btns = QDialogButtonBox(QDialogButtonBox.Ok)
        btns.accepted.connect(self.accept)
        layout.addWidget(btns)
