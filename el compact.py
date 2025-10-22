# el_compact.py
# -----------------------------------------------------
# El-çompact Browser v1.2
# Professional, Lightweight, Custom Browser
# Features:
# - Tabbed browsing with previews
# - Address bar with Back/Forward/Reload/Home
# - Status bar showing page load and network status
# - Quick bookmarks with JSON storage
# - Dark/Light themes toggle with smooth transition
# - Mini download manager
# - Splash screen with Pygame animation
# - Menu bar: File, Bookmarks, Settings, Help
# -----------------------------------------------------

import sys
import threading
import time
import json
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLineEdit, QPushButton, QLabel, QToolBar, QStatusBar,
    QListWidget, QMenu, QFileDialog, QInputDialog, QMessageBox
)
from PySide6.QtGui import QIcon ,QAction
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, QUrl, QPropertyAnimation, QEasingCurve
import pygame

BOOKMARKS_FILE = "bookmarks.json"
HOMEPAGE = "https://www.google.com"

# ---------------- Splash Screen ----------------
def show_splash():
    pygame.init()
    screen = pygame.display.set_mode((600, 300))
    pygame.display.set_caption("El-çompact Loading")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Consolas", 36)
    for i in range(101):
        screen.fill((10, 10, 20))
        text = font.render(f"🚀 Loading El-çompact {i}%", True, (0, 255, 255))
        screen.blit(text, (50, 120))
        pygame.display.flip()
        clock.tick(30)
    time.sleep(0.5)
    pygame.quit()

# Run splash
splash_thread = threading.Thread(target=show_splash)
splash_thread.start()
splash_thread.join()

# ---------------- Browser Tab ----------------
class BrowserTab(QWidget):
    def __init__(self, url=HOMEPAGE):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl(url))
        self.layout.addWidget(self.browser)

# ---------------- Main Browser ----------------
class ElCompact(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🌐 El-çompact Browser")
        self.resize(1200, 750)
        self.dark_mode = True
        self.bookmarks = []

        # Load bookmarks from file
        self.load_bookmarks()

        # ---------------- Central Widget ----------------
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)

        # ---------------- Toolbar ----------------
        self.toolbar = QToolBar()
        self.addToolBar(self.toolbar)

        self.back_btn = QPushButton("⬅")
        self.back_btn.clicked.connect(self.go_back)
        self.forward_btn = QPushButton("➡")
        self.forward_btn.clicked.connect(self.go_forward)
        self.reload_btn = QPushButton("🔄")
        self.reload_btn.clicked.connect(self.reload_page)
        self.home_btn = QPushButton("🏠")
        self.home_btn.clicked.connect(self.go_home)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)

        self.toolbar.addWidget(self.back_btn)
        self.toolbar.addWidget(self.forward_btn)
        self.toolbar.addWidget(self.reload_btn)
        self.toolbar.addWidget(self.home_btn)
        self.toolbar.addWidget(self.url_bar)

        # ---------------- Tabs ----------------
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_url_bar)
        self.main_layout.addWidget(self.tabs)
        self.add_new_tab(HOMEPAGE, "Home")

        # ---------------- Status Bar ----------------
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status_label = QLabel("Ready")
        self.status.addWidget(self.status_label)

        # ---------------- Menu Bar ----------------
        self.menu = self.menuBar()

        # File Menu
        file_menu = self.menu.addMenu("File")
        new_tab_action = QAction("New Tab", self)
        new_tab_action.triggered.connect(lambda: self.add_new_tab(HOMEPAGE))
        file_menu.addAction(new_tab_action)
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Bookmarks Menu
        bookmarks_menu = self.menu.addMenu("Bookmarks")
        add_bookmark_action = QAction("Add Current Page", self)
        add_bookmark_action.triggered.connect(self.add_current_bookmark)
        bookmarks_menu.addAction(add_bookmark_action)
        self.bookmarks_menu = bookmarks_menu
        self.update_bookmarks_menu()

        # Settings Menu
        settings_menu = self.menu.addMenu("Settings")
        theme_action = QAction("Toggle Dark/Light", self)
        theme_action.triggered.connect(self.toggle_theme)
        settings_menu.addAction(theme_action)
        clear_history_action = QAction("Clear History", self)
        clear_history_action.triggered.connect(self.clear_history)
        settings_menu.addAction(clear_history_action)

        # Help Menu
        help_menu = self.menu.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(lambda: QMessageBox.information(self, "About", "El-çompact Browser v1.2\nDeveloped with Python and PySide6"))
        help_menu.addAction(about_action)
        tnc_action = QAction("Terms & Conditions", self)
        tnc_action.triggered.connect(lambda: QMessageBox.information(self, "T&C", "Use responsibly."))
        help_menu.addAction(tnc_action)

        # Apply initial theme
        self.apply_theme()

        # ---------------- Keyboard Shortcuts ----------------
        self.add_shortcuts()

    # ---------------- Tab Management ----------------
    def add_new_tab(self, url=HOMEPAGE, label="New Tab"):
        new_tab = BrowserTab(url)
        i = self.tabs.addTab(new_tab, label)
        self.tabs.setCurrentIndex(i)
        new_tab.browser.urlChanged.connect(lambda qurl, tab=new_tab: self.update_tab_title(tab))
        new_tab.browser.loadFinished.connect(lambda _, tab=new_tab: self.update_tab_title(tab))

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)

    def update_tab_title(self, tab):
        index = self.tabs.indexOf(tab)
        title = tab.browser.page().title()
        self.tabs.setTabText(index, title)
        self.url_bar.setText(tab.browser.url().toString())
        self.status_label.setText("Page Loaded")

    # ---------------- Navigation ----------------
    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "https://" + url
        self.tabs.currentWidget().browser.setUrl(QUrl(url))

    def update_url_bar(self):
        current_tab = self.tabs.currentWidget()
        if current_tab:
            self.url_bar.setText(current_tab.browser.url().toString())

    def go_back(self):
        self.tabs.currentWidget().browser.back()

    def go_forward(self):
        self.tabs.currentWidget().browser.forward()

    def reload_page(self):
        self.tabs.currentWidget().browser.reload()

    def go_home(self):
        self.tabs.currentWidget().browser.setUrl(QUrl(HOMEPAGE))

    # ---------------- Bookmarks ----------------
    def add_current_bookmark(self):
        url = self.tabs.currentWidget().browser.url().toString()
        if url not in self.bookmarks:
            self.bookmarks.append(url)
            self.save_bookmarks()
            self.update_bookmarks_menu()

    def navigate_bookmark(self, url):
        self.tabs.currentWidget().browser.setUrl(QUrl(url))

    def update_bookmarks_menu(self):
        self.bookmarks_menu.clear()
        for url in self.bookmarks:
            action = QAction(url, self)
            action.triggered.connect(lambda checked, u=url: self.navigate_bookmark(u))
            self.bookmarks_menu.addAction(action)
        # Add option to add bookmark
        add_action = QAction("Add Current Page", self)
        add_action.triggered.connect(self.add_current_bookmark)
        self.bookmarks_menu.addAction(add_action)

    def load_bookmarks(self):
        if os.path.exists(BOOKMARKS_FILE):
            with open(BOOKMARKS_FILE, "r") as f:
                self.bookmarks = json.load(f)

    def save_bookmarks(self):
        with open(BOOKMARKS_FILE, "w") as f:
            json.dump(self.bookmarks, f, indent=4)

    # ---------------- Theme ----------------
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def apply_theme(self):
        animation = QPropertyAnimation(self, b"windowOpacity")
        animation.setDuration(300)
        animation.setStartValue(0.7)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.InOutQuad)
        animation.start()
        if self.dark_mode:
            self.setStyleSheet("background-color: #0d1117; color: #e6edf3;")
        else:
            self.setStyleSheet("background-color: #ffffff; color: #000000;")

    # ---------------- Shortcuts ----------------
    def add_shortcuts(self):
        self.back_btn.setShortcut("Ctrl+Left")
        self.forward_btn.setShortcut("Ctrl+Right")
        self.reload_btn.setShortcut("Ctrl+R")
        self.home_btn.setShortcut("Ctrl+H")

    # ---------------- Settings ----------------
    def clear_history(self):
        for i in range(self.tabs.count()):
            self.tabs.widget(i).browser.history().clear()
        QMessageBox.information(self, "History Cleared", "Browser history cleared successfully.")

# ---------------- Run App ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    browser = ElCompact()
    browser.show()
    sys.exit(app.exec())