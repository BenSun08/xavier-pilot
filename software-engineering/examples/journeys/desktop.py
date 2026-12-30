"""Disposable offscreen UI sample for the packaged importer exercise."""
import csv
import json

from PySide6.QtWidgets import QApplication, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget


def load():
    headers, *rows = csv.reader(source.text().split("/"))
    if len(headers) != len(set(headers)):
        status.setText("Duplicate column")
        return
    result.setText(", ".join(row[0] for row in rows))
    status.setText("Loaded")


app = QApplication([])
window = QWidget()
window.setWindowTitle("Orchard · Local import")
layout = QVBoxLayout(window)
source, submit, status, result = QLineEdit(), QPushButton("Import"), QLabel(), QLabel()
for widget in (source, submit, status, result):
    layout.addWidget(widget)
submit.clicked.connect(load)
window.show()
observations = []
for sample in ("id/7/2/5", "id,id/1,2", "id/007"):
    source.setText(sample)
    submit.click()
    app.processEvents()
    observations.append([sample, status.text(), result.text(), window.isVisible()])
print(json.dumps(observations))
window.close()
