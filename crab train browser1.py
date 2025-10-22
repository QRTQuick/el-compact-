# super_browser.py
# -----------------------------------------------------
# SuperPython Browser v1.0
# Lightweight, Modern, and Fun Browser
# Features:
# - Tabbed browsing
# - Address bar with Back/Forward/Reload
# - Status bar showing page load
# - Splash screen using Pygame
# -----------------------------------------------------

import sys
import threading
import time
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLineEdit, QPushButton, QLabel, QToolBar, QStatusBar
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, QUrl
import pygame

# ---------------- Splash Screen ----------------
def show_splash():
    pygame.init()
    screen = pygame.display.set_mode((600, 300))
    pygame.display.set_caption("SuperPython Browser")
    font = pygame.font.SysFont("Consolas", 36)
    text = font.render("🚀 SuperPython Browser Loading...", True, (0, 255, 255))
    screen.fill((10, 10, 20))
    screen.blit(text, (50, 120))
    pygame.display.flip()
    time.sleep(2)
    pygame.quit()

# Run splash in a separate thread
splash_thread = threading.Thread(target=show_splash)
splash_thread.start()
splash_thread.join()

# ---------------- Browser Main Window ----------------
class BrowserTab(QWidget):
    def __init__(self, url="https://www.google.com"):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl(url))
        self.layout.addWidget(self.browser)

class SuperBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🌐 SuperPython Browser")
        self.resize(1100, 700)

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

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)

        self.toolbar.addWidget(self.back_btn)
        self.toolbar.addWidget(self.forward_btn)
        self.toolbar.addWidget(self.reload_btn)
        self.toolbar.addWidget(self.url_bar)

        # ---------------- Tabs ----------------
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_url_bar)
        self.main_layout.addWidget(self.tabs)

        # Open initial tab
        self.add_new_tab("https://www.google.com", "New Tab")

        # ---------------- Status Bar ----------------
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status_label = QLabel("Ready")
        self.status.addWidget(self.status_label)

    # ---------------- Tab Management ----------------
    def add_new_tab(self, url="https://www.google.com", label="New Tab"):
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

# ---------------- Run App ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    browser = SuperBrowser()
    browser.show()
    sys.exit(app.exec())