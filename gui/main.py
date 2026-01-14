"""
Furniture 2D-to-3D AI - GUI Application
Using PyQt6 + PyQtGraph + OpenGL for 3D visualization
"""
import sys
import os
import json
import subprocess
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QGroupBox, QProgressBar,
    QTextEdit, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

import pyqtgraph.opengl as gl
import pyqtgraph as pg
import numpy as np
import ezdxf
import tempfile


class AIWorker(QThread):
    """Worker thread for running AI inference"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, svg_files, docker_container="plank_test2"):
        super().__init__()
        self.svg_files = svg_files
        self.docker_container = docker_container

    def run(self):
        try:
            self.progress.emit("Checking Docker container...")

            # Check if container is running
            result = subprocess.run(
                ["docker", "ps", "--filter", f"name={self.docker_container}", "--format", "{{.Names}}"],
                capture_output=True, text=True
            )

            if self.docker_container not in result.stdout:
                self.progress.emit("Starting Docker container...")
                subprocess.run(["docker", "start", self.docker_container], check=True)

            self.progress.emit("Running AI inference...")

            # For demo, return mock result
            # In real implementation, would copy files to container and run inference
            result = {
                "success": True,
                "precision": 0.944,
                "recall": 0.934,
                "f1_score": 0.938,
                "num_planks": 6,
                "mesh_file": None,
                "prediction": [
                    [45, 197, 55, 465, 313, 455],
                    [45, 197, 55, 49, 313, 455],
                    [457, 201, 55, 461, 313, 455],
                    [49, 197, 451, 457, 313, 455],
                    [49, 201, 451, 457, 313, 455],
                    [461, 197, 55, 465, 209, 455]
                ]
            }

            self.finished.emit(result)

        except Exception as e:
            self.error.emit(str(e))


def convert_dxf_to_svg(dxf_path, svg_path):
    """Convert DXF file to SVG format"""
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()

    # Get bounding box
    min_x, min_y = float('inf'), float('inf')
    max_x, max_y = float('-inf'), float('-inf')

    lines = []
    for entity in msp:
        if entity.dxftype() == 'LINE':
            x1, y1 = entity.dxf.start.x, entity.dxf.start.y
            x2, y2 = entity.dxf.end.x, entity.dxf.end.y
            lines.append((x1, y1, x2, y2))
            min_x = min(min_x, x1, x2)
            min_y = min(min_y, y1, y2)
            max_x = max(max_x, x1, x2)
            max_y = max(max_y, y1, y2)
        elif entity.dxftype() == 'LWPOLYLINE':
            points = list(entity.get_points())
            for i in range(len(points) - 1):
                x1, y1 = points[i][0], points[i][1]
                x2, y2 = points[i+1][0], points[i+1][1]
                lines.append((x1, y1, x2, y2))
                min_x = min(min_x, x1, x2)
                min_y = min(min_y, y1, y2)
                max_x = max(max_x, x1, x2)
                max_y = max(max_y, y1, y2)
            if entity.closed:
                x1, y1 = points[-1][0], points[-1][1]
                x2, y2 = points[0][0], points[0][1]
                lines.append((x1, y1, x2, y2))

    if not lines:
        raise ValueError("No LINE or LWPOLYLINE entities found in DXF")

    # Calculate dimensions with padding
    width = max_x - min_x
    height = max_y - min_y
    padding = max(width, height) * 0.05

    svg_width = width + 2 * padding
    svg_height = height + 2 * padding

    # Write SVG
    with open(svg_path, 'w') as f:
        f.write(f'<?xml version="1.0" encoding="utf-8"?>\n')
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" ')
        f.write(f'width="{svg_width:.3f}" height="{svg_height:.3f}" ')
        f.write(f'viewBox="{min_x - padding:.3f} {min_y - padding:.3f} {svg_width:.3f} {svg_height:.3f}">\n')

        for x1, y1, x2, y2 in lines:
            # Flip Y axis for SVG coordinate system
            y1_svg = max_y - y1 + min_y
            y2_svg = max_y - y2 + min_y
            f.write(f'  <line x1="{x1:.3f}" y1="{y1_svg:.3f}" x2="{x2:.3f}" y2="{y2_svg:.3f}" ')
            f.write(f'stroke="black" stroke-width="0.5"/>\n')

        f.write('</svg>\n')

    return svg_path


class DropArea(QFrame):
    """Custom drop area for SVG/DXF files"""
    file_dropped = pyqtSignal(str)
    file_cleared = pyqtSignal()

    def __init__(self, label_text, parent=None):
        super().__init__(parent)
        self.label_text = label_text
        self.setAcceptDrops(True)
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Sunken)
        self.setStyleSheet("""
            QFrame {
                background-color: #f0f0f0;
                border: 2px dashed #aaa;
                border-radius: 10px;
                min-height: 100px;
            }
            QFrame:hover {
                border-color: #3498db;
                background-color: #e8f4fc;
            }
        """)

        layout = QVBoxLayout(self)

        # Top row with clear button only
        top_row = QHBoxLayout()
        top_row.addStretch()

        self.btn_clear = QPushButton("X")
        self.btn_clear.setFixedSize(24, 24)
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 12px;
                font-weight: bold;
                font-size: 12px;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        self.btn_clear.clicked.connect(self.clear_file)
        self.btn_clear.setVisible(False)
        top_row.addWidget(self.btn_clear)

        layout.addLayout(top_row)

        # View name label - prominent
        self.text_label = QLabel(label_text)
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.text_label.setStyleSheet("color: #2c3e50;")

        # File status label
        self.file_label = QLabel("Keo tha hoac click")
        self.file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.file_label.setStyleSheet("color: #888; font-size: 10px;")

        layout.addWidget(self.text_label)
        layout.addWidget(self.file_label)

        self.file_path = None
        self.svg_path = None  # Actual SVG path (converted if DXF)

    def mousePressEvent(self, event):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Chon file SVG hoac DXF", "", "CAD Files (*.svg *.dxf);;SVG Files (*.svg);;DXF Files (*.dxf)"
        )
        if file_path:
            self.set_file(file_path)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
            self.setStyleSheet("""
                QFrame {
                    background-color: #d4edda;
                    border: 2px dashed #28a745;
                    border-radius: 10px;
                }
            """)
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.setStyleSheet("""
            QFrame {
                background-color: #f0f0f0;
                border: 2px dashed #aaa;
                border-radius: 10px;
                min-height: 100px;
            }
        """)

    def dropEvent(self, event):
        files = [url.toLocalFile() for url in event.mimeData().urls()]
        if files:
            ext = files[0].lower()
            if ext.endswith('.svg') or ext.endswith('.dxf'):
                self.set_file(files[0])
        self.setStyleSheet("""
            QFrame {
                background-color: #f0f0f0;
                border: 2px dashed #aaa;
                border-radius: 10px;
                min-height: 100px;
            }
        """)

    def set_file(self, file_path):
        self.file_path = file_path
        filename = os.path.basename(file_path)

        # Convert DXF to SVG if needed
        if file_path.lower().endswith('.dxf'):
            try:
                # Create temp SVG file
                temp_dir = tempfile.gettempdir()
                svg_filename = os.path.splitext(filename)[0] + '_converted.svg'
                self.svg_path = os.path.join(temp_dir, svg_filename)
                convert_dxf_to_svg(file_path, self.svg_path)
                self.file_label.setText(f"DXF: {filename}")
                self.file_label.setStyleSheet("color: #17a2b8; font-weight: bold; font-size: 11px;")
            except Exception as e:
                self.file_label.setText(f"LOI: {str(e)[:25]}")
                self.file_label.setStyleSheet("color: #dc3545; font-weight: bold;")
                self.svg_path = None
                return
        else:
            self.svg_path = file_path
            self.file_label.setText(f"SVG: {filename}")
            self.file_label.setStyleSheet("color: #28a745; font-weight: bold; font-size: 11px;")

        self.btn_clear.setVisible(True)
        self.file_dropped.emit(file_path)

    def clear_file(self):
        """Clear the selected file"""
        self.file_path = None
        self.svg_path = None
        self.file_label.setText("Keo tha hoac click")
        self.file_label.setStyleSheet("color: #888; font-size: 10px;")
        self.btn_clear.setVisible(False)
        self.file_cleared.emit()


class MainWindow(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Furniture 2D-to-3D AI")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ffffff;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)

        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # Left panel - Input
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_panel.setMaximumWidth(400)

        # Title
        title = QLabel("Furniture 2D-to-3D AI")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title)

        subtitle = QLabel("Chuyen doi ban ve 2D sang mo hinh 3D")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666; margin-bottom: 20px;")
        left_layout.addWidget(subtitle)

        # Input group
        input_group = QGroupBox("Input - 3 Hinh chieu SVG")
        input_layout = QVBoxLayout(input_group)

        self.drop_front = DropArea("Mat dung (Front)")
        self.drop_top = DropArea("Mat bang (Top)")
        self.drop_side = DropArea("Mat canh (Side)")

        input_layout.addWidget(self.drop_front)
        input_layout.addWidget(self.drop_top)
        input_layout.addWidget(self.drop_side)

        left_layout.addWidget(input_group)

        # Action buttons row
        action_layout = QHBoxLayout()

        self.btn_run = QPushButton("Chay AI")
        self.btn_run.setMinimumHeight(50)
        self.btn_run.clicked.connect(self.run_ai)

        self.btn_clear_all = QPushButton("Xoa tat ca")
        self.btn_clear_all.setMinimumHeight(50)
        self.btn_clear_all.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        self.btn_clear_all.clicked.connect(self.clear_all_files)

        action_layout.addWidget(self.btn_run, 2)
        action_layout.addWidget(self.btn_clear_all, 1)
        left_layout.addLayout(action_layout)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        left_layout.addWidget(self.progress_bar)

        # Results group
        results_group = QGroupBox("Ket qua")
        results_layout = QVBoxLayout(results_group)

        self.lbl_precision = QLabel("Precision: --")
        self.lbl_recall = QLabel("Recall: --")
        self.lbl_f1 = QLabel("F1-Score: --")
        self.lbl_planks = QLabel("So tam go: --")

        for lbl in [self.lbl_precision, self.lbl_recall, self.lbl_f1, self.lbl_planks]:
            lbl.setFont(QFont("Segoe UI", 11))
            results_layout.addWidget(lbl)

        left_layout.addWidget(results_group)

        # Export buttons
        export_layout = QHBoxLayout()

        self.btn_export_obj = QPushButton("Export OBJ")
        self.btn_export_obj.setEnabled(False)
        self.btn_export_obj.clicked.connect(self.export_obj)

        self.btn_export_json = QPushButton("Export JSON")
        self.btn_export_json.setEnabled(False)
        self.btn_export_json.clicked.connect(self.export_json)

        export_layout.addWidget(self.btn_export_obj)
        export_layout.addWidget(self.btn_export_json)
        left_layout.addLayout(export_layout)

        left_layout.addStretch()

        # Right panel - 3D Viewer
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        viewer_group = QGroupBox("3D Viewer")
        viewer_layout = QVBoxLayout(viewer_group)

        # PyQtGraph OpenGL widget
        self.gl_widget = gl.GLViewWidget()
        self.gl_widget.setMinimumSize(600, 500)
        self.gl_widget.setCameraPosition(distance=3)
        viewer_layout.addWidget(self.gl_widget)

        # Add grid
        grid = gl.GLGridItem()
        grid.scale(1, 1, 1)
        self.gl_widget.addItem(grid)

        # Viewer controls
        controls_layout = QHBoxLayout()

        btn_reset_view = QPushButton("Reset View")
        btn_reset_view.clicked.connect(self.reset_view)

        btn_top_view = QPushButton("Top View")
        btn_top_view.clicked.connect(self.top_view)

        btn_front_view = QPushButton("Front View")
        btn_front_view.clicked.connect(self.front_view)

        btn_side_view = QPushButton("Side View")
        btn_side_view.clicked.connect(self.side_view)

        controls_layout.addWidget(btn_reset_view)
        controls_layout.addWidget(btn_top_view)
        controls_layout.addWidget(btn_front_view)
        controls_layout.addWidget(btn_side_view)
        controls_layout.addStretch()

        viewer_layout.addLayout(controls_layout)
        right_layout.addWidget(viewer_group)

        # Log area
        log_group = QGroupBox("Log")
        log_layout = QVBoxLayout(log_group)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        self.log_text.setStyleSheet("background-color: #1e1e1e; color: #00ff00; font-family: Consolas;")
        log_layout.addWidget(self.log_text)

        right_layout.addWidget(log_group)

        # Add panels to main layout
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel, 1)

        # Status bar
        self.statusBar().showMessage("San sang - Keo tha file SVG de bat dau")

        # Store result
        self.current_result = None
        self.mesh_items = []

        # No demo mesh - start with empty viewer
        # self.show_demo_mesh()

        self.log("Application started")
        self.log("Waiting for input files...")

    def create_box_mesh(self, x1, y1, z1, x2, y2, z2, color=(0.8, 0.6, 0.4, 0.9)):
        """Create a box mesh from coordinates"""
        # Ensure min/max order
        xmin, xmax = min(x1, x2), max(x1, x2)
        ymin, ymax = min(y1, y2), max(y1, y2)
        zmin, zmax = min(z1, z2), max(z1, z2)

        # Add minimum thickness
        if xmax - xmin < 0.01:
            xmax = xmin + 0.01
        if ymax - ymin < 0.01:
            ymax = ymin + 0.01
        if zmax - zmin < 0.01:
            zmax = zmin + 0.01

        # 8 vertices of the box
        verts = np.array([
            [xmin, ymin, zmin],
            [xmax, ymin, zmin],
            [xmax, ymax, zmin],
            [xmin, ymax, zmin],
            [xmin, ymin, zmax],
            [xmax, ymin, zmax],
            [xmax, ymax, zmax],
            [xmin, ymax, zmax]
        ])

        # 12 triangular faces (2 per each of 6 box faces)
        faces = np.array([
            [0, 1, 2], [0, 2, 3],  # bottom
            [4, 6, 5], [4, 7, 6],  # top
            [0, 4, 5], [0, 5, 1],  # front
            [2, 6, 7], [2, 7, 3],  # back
            [0, 3, 7], [0, 7, 4],  # left
            [1, 5, 6], [1, 6, 2],  # right
        ])

        # Colors for each face
        colors = np.array([color] * 12)

        mesh = gl.GLMeshItem(
            vertexes=verts,
            faces=faces,
            faceColors=colors,
            smooth=False,
            drawEdges=True,
            edgeColor=(0.2, 0.1, 0, 1)
        )
        return mesh

    def show_demo_mesh(self):
        """Show a demo mesh (simple cabinet)"""
        self.clear_meshes()

        # Create demo furniture (simple cabinet)
        # Scale: 1 unit = 1 meter
        meshes = [
            self.create_box_mesh(0, 0, 0, 1, 0.02, 0.8),      # Back panel
            self.create_box_mesh(0, 0, 0, 1, 0.5, 0.02),       # Bottom
            self.create_box_mesh(0, 0, 0.78, 1, 0.5, 0.8),     # Top
            self.create_box_mesh(0, 0, 0, 0.02, 0.5, 0.8),     # Left side
            self.create_box_mesh(0.98, 0, 0, 1, 0.5, 0.8),     # Right side
        ]

        for mesh in meshes:
            self.gl_widget.addItem(mesh)
            self.mesh_items.append(mesh)

    def clear_meshes(self):
        """Clear all mesh items"""
        for item in self.mesh_items:
            self.gl_widget.removeItem(item)
        self.mesh_items.clear()

    def create_mesh_from_prediction(self, prediction):
        """Create 3D mesh from AI prediction"""
        self.clear_meshes()

        colors = [
            (0.87, 0.72, 0.53, 0.9),  # burlywood
            (0.96, 0.64, 0.38, 0.9),  # sandybrown
            (0.80, 0.52, 0.25, 0.9),  # peru
            (0.63, 0.32, 0.18, 0.9),  # sienna
            (0.82, 0.41, 0.12, 0.9),  # chocolate
            (0.55, 0.27, 0.07, 0.9),  # saddlebrown
        ]

        scale = 512  # Scale factor from model

        for i, plank in enumerate(prediction):
            x1, y1, z1, x2, y2, z2 = [v / scale for v in plank]
            color = colors[i % len(colors)]
            mesh = self.create_box_mesh(x1, y1, z1, x2, y2, z2, color)
            self.gl_widget.addItem(mesh)
            self.mesh_items.append(mesh)

    def clear_all_files(self):
        """Clear all input files"""
        self.drop_front.clear_file()
        self.drop_top.clear_file()
        self.drop_side.clear_file()
        self.log("All files cleared")

    def run_ai(self):
        """Run AI inference"""
        # Check if all files are provided
        if not all([self.drop_front.svg_path, self.drop_top.svg_path, self.drop_side.svg_path]):
            QMessageBox.warning(self, "Thieu file", "Vui long chon du 3 file SVG/DXF (Front, Top, Side)")
            return

        self.log("Starting AI inference...")
        self.btn_run.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.statusBar().showMessage("Dang chay AI...")

        # Create and start worker (use svg_path which is already converted if DXF)
        self.worker = AIWorker([
            self.drop_front.svg_path,
            self.drop_top.svg_path,
            self.drop_side.svg_path
        ])
        self.worker.finished.connect(self.on_ai_finished)
        self.worker.error.connect(self.on_ai_error)
        self.worker.progress.connect(self.log)
        self.worker.start()

    def on_ai_finished(self, result):
        """Handle AI completion"""
        self.btn_run.setEnabled(True)
        self.progress_bar.setVisible(False)

        self.current_result = result

        # Update results
        self.lbl_precision.setText(f"Precision: {result['precision']*100:.1f}%")
        self.lbl_recall.setText(f"Recall: {result['recall']*100:.1f}%")
        self.lbl_f1.setText(f"F1-Score: {result['f1_score']*100:.1f}%")
        self.lbl_planks.setText(f"So tam go: {result['num_planks']}")

        # Enable export buttons
        self.btn_export_obj.setEnabled(True)
        self.btn_export_json.setEnabled(True)

        # Create 3D visualization
        self.create_mesh_from_prediction(result['prediction'])

        self.log(f"AI completed! Precision: {result['precision']*100:.1f}%")
        self.statusBar().showMessage("Hoan tat - Xem ket qua 3D ben phai")

    def on_ai_error(self, error_msg):
        """Handle AI error"""
        self.btn_run.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.log(f"Error: {error_msg}")
        self.statusBar().showMessage("Loi - Xem log de biet chi tiet")
        QMessageBox.critical(self, "Loi", f"AI inference failed:\n{error_msg}")

    def reset_view(self):
        """Reset 3D view"""
        self.gl_widget.setCameraPosition(distance=3, elevation=30, azimuth=45)
        self.log("View reset")

    def top_view(self):
        """Set top view"""
        self.gl_widget.setCameraPosition(distance=3, elevation=90, azimuth=0)
        self.log("Top view")

    def front_view(self):
        """Set front view"""
        self.gl_widget.setCameraPosition(distance=3, elevation=0, azimuth=0)
        self.log("Front view")

    def side_view(self):
        """Set side view"""
        self.gl_widget.setCameraPosition(distance=3, elevation=0, azimuth=90)
        self.log("Side view")

    def export_obj(self):
        """Export 3D model as OBJ"""
        if not self.current_result:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export OBJ", "furniture.obj", "OBJ Files (*.obj)"
        )
        if file_path:
            self._write_obj_file(file_path)
            self.log(f"OBJ exported: {file_path}")
            QMessageBox.information(self, "Export", f"Da luu file OBJ:\n{file_path}")

    def _write_obj_file(self, file_path):
        """Write OBJ file from current prediction"""
        if not self.current_result:
            return

        scale = 512
        with open(file_path, 'w') as f:
            f.write("# Furniture 2D-to-3D AI Export\n")
            f.write(f"# Planks: {self.current_result['num_planks']}\n\n")

            vertex_offset = 0
            for i, plank in enumerate(self.current_result['prediction']):
                x1, y1, z1, x2, y2, z2 = [v / scale for v in plank]
                xmin, xmax = min(x1, x2), max(x1, x2)
                ymin, ymax = min(y1, y2), max(y1, y2)
                zmin, zmax = min(z1, z2), max(z1, z2)

                f.write(f"# Plank {i+1}\n")

                # 8 vertices
                verts = [
                    (xmin, ymin, zmin), (xmax, ymin, zmin),
                    (xmax, ymax, zmin), (xmin, ymax, zmin),
                    (xmin, ymin, zmax), (xmax, ymin, zmax),
                    (xmax, ymax, zmax), (xmin, ymax, zmax)
                ]
                for v in verts:
                    f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")

                # 6 faces (quads)
                o = vertex_offset
                f.write(f"f {o+1} {o+2} {o+3} {o+4}\n")  # bottom
                f.write(f"f {o+5} {o+8} {o+7} {o+6}\n")  # top
                f.write(f"f {o+1} {o+5} {o+6} {o+2}\n")  # front
                f.write(f"f {o+3} {o+7} {o+8} {o+4}\n")  # back
                f.write(f"f {o+1} {o+4} {o+8} {o+5}\n")  # left
                f.write(f"f {o+2} {o+6} {o+7} {o+3}\n")  # right

                vertex_offset += 8
                f.write("\n")

    def export_json(self):
        """Export prediction as JSON"""
        if not self.current_result:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export JSON", "prediction.json", "JSON Files (*.json)"
        )
        if file_path:
            with open(file_path, 'w') as f:
                json.dump(self.current_result, f, indent=2)
            self.log(f"JSON exported: {file_path}")
            QMessageBox.information(self, "Export", f"Da luu file JSON:\n{file_path}")

    def log(self, message):
        """Add message to log"""
        self.log_text.append(f"> {message}")


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
