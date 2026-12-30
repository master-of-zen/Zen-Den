import os, sys

if sys.argv[1] == "6":
    from PyQt6.QtWidgets import *
    from PyQt6.QtCore import *
    from PyQt6.QtGui import *
else:
    from PyQt5.QtWidgets import *
    from PyQt5.QtCore import *
    from PyQt5.QtGui import *
app = QApplication(["SpiritThemeTest"])
font = QFont("Iosevka Charon", 13)
app.setFont(font)
win = QMainWindow()
win.setWindowTitle("Spirit")
mb = win.menuBar()
mb.addMenu("File")
m = mb.addMenu("View")
mb.addMenu("Tools")
mb.addMenu("Help")
m.addAction("Show thumbnails").setCheckable(True)
m.actions()[0].setChecked(True)
m.addAction("Fit to window").setShortcut("Ctrl+0")
m.addSeparator()
m.addMenu("Sort by").addAction("Name")
m.addAction("Reset view").setEnabled(False)
t = win.addToolBar("Library")
t.setMovable(False)
t.addAction("Browse")
act = t.addAction("Pictures")
act.setCheckable(True)
act.setChecked(True)
t.addAction("Favorites")
t.addSeparator()
t.addAction("Import")
t.addAction("Export")
t.addAction("Share").setEnabled(False)
w = QWidget()
win.setCentralWidget(w)
v = QVBoxLayout(w)
v.setContentsMargins(18, 14, 18, 16)
v.setSpacing(14)
top = QHBoxLayout()
v.addLayout(top)
heading = QLabel("Desktop wallpaper")
f = QFont(font)
f.setBold(True)
f.setPointSize(16)
heading.setFont(f)
top.addWidget(heading)
top.addStretch()
search = QLineEdit()
search.setPlaceholderText("Search pictures")
search.setMaximumWidth(220)
top.addWidget(search)
row = QHBoxLayout()
v.addLayout(row)
row.setSpacing(18)
listview = QListWidget()
listview.setFixedWidth(200)
listview.setIconSize(QSize(66, 40))
listview.setSpacing(3)
for a in ["Day", "Dusk", "Night"]:
    it = QListWidgetItem(
        QIcon(os.path.join(os.environ.get("SCENES", "."), a.lower() + ".webp")), a
    )
    it.setSizeHint(QSize(165, 48))
    listview.addItem(it)
listview.setCurrentRow(0)
row.addWidget(listview)
tabs = QTabWidget()
tab = QWidget()
tabs.addTab(tab, "Picture")
tabs.addTab(QWidget(), "Slideshow")
row.addWidget(tabs, 1)
form = QFormLayout(tab)
form.setContentsMargins(16, 14, 16, 16)
form.setVerticalSpacing(13)
form.setHorizontalSpacing(14)
pos = QComboBox()
pos.addItems(["Fill screen", "Fit to screen", "Centered"])
form.addRow("Position", pos)
slider = QSlider(Qt.Orientation.Horizontal)
slider.setValue(64)
form.addRow("Brightness", slider)
spin = QSpinBox()
spin.setValue(15)
spin.setSuffix(" min")
form.addRow("Interval", spin)
check = QCheckBox("Grayscale")
check2 = QCheckBox("Auto dim")
check2.setChecked(True)
tog = QHBoxLayout()
tog.addWidget(check)
tog.addWidget(check2)
form.addRow(tog)
r = QRadioButton("All screens")
r.setChecked(True)
r2 = QRadioButton("Current")
tog2 = QHBoxLayout()
tog2.addWidget(r)
tog2.addWidget(r2)
form.addRow(tog2)
p = QProgressBar()
p.setValue(76)
v.addWidget(p)
buttons = QHBoxLayout()
v.addLayout(buttons)
for label in ["Preview", "Restore", "Reset", "Apply"]:
    b = QPushButton(label)
    b.setMinimumWidth(98)
    buttons.addWidget(b)
    if label == "Restore":
        b.setEnabled(False)
        buttons.addStretch()
    if label == "Apply":
        b.setDefault(True)
win.resize(700, 445)
win.show()
win.activateWindow()
win.setFocus()
print(
    app.style().objectName(),
    app.palette().color(QPalette.ColorRole.Window).name(),
    app.font().family(),
    flush=True,
)
assert "kvantum" in app.style().objectName().lower()


def capture():
    win.grab().save("qt" + sys.argv[1] + ".png")
    if os.getenv("NESTED"):
        open("snap.ready", "w").close()
        QTimer.singleShot(4500, app.quit)
    else:
        QTimer.singleShot(200, opener)


def opener():
    mb.setActiveAction(m.menuAction())
    m.popup(mb.mapToGlobal(mb.actionGeometry(m.menuAction()).bottomLeft()))
    m.setActiveAction(m.actions()[1])
    QTimer.singleShot(450, opened)


def opened():
    m.grab().save("menu" + sys.argv[1] + ".png")
    app.quit()


QTimer.singleShot(650, capture)
app.exec()
