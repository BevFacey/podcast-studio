"""Takes panel for managing recorded takes."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem, 
    QLabel, QHBoxLayout, QPushButton
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIcon, QFont

class TakeItemWidget(QWidget):
    """Custom widget for a single take item in the list."""

    delete_requested = Signal(int)  # Emitted with the original take number
    trim_requested = Signal(int)    # Emitted with the original take number

    def __init__(self, take_index, take_number, duration, parent=None):
        super().__init__(parent)
        self.take_index = take_index
        self.take_number = take_number
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Take number label
        self.num_label = QLabel(f"{take_number:02d}")
        font = QFont()
        font.setBold(True)
        self.num_label.setFont(font)
        self.num_label.setFixedWidth(25)
        
        # Duration label
        mins = int(duration // 60)
        secs = int(duration % 60)
        self.dur_label = QLabel(f"{mins}:{secs:02d}")
        self.dur_label.setStyleSheet("color: #b0b0c0; font-size: 11px;")
        
        # Trim button
        self.trim_btn = QPushButton("✂️")
        self.trim_btn.setObjectName("trimButton")
        self.trim_btn.setToolTip("Trim Silence at Start")
        self.trim_btn.clicked.connect(self._on_trim)
        
        # Delete button
        self.del_btn = QPushButton("🗑")
        self.del_btn.setObjectName("deleteButton")
        self.del_btn.setToolTip("Delete Take")
        self.del_btn.clicked.connect(self._on_delete)
        
        layout.addWidget(self.num_label)
        layout.addWidget(self.dur_label)
        layout.addStretch()
        layout.addWidget(self.trim_btn)
        layout.addWidget(self.del_btn)
        
    def _on_delete(self):
        self.delete_requested.emit(self.take_index)

    def _on_trim(self):
        self.trim_requested.emit(self.take_index)


class TakesPanel(QWidget):
    """Panel containing the list of takes."""

    take_selected = Signal(int)       # Emitted with index of selected take
    takes_reordered = Signal(list)    # Emitted with new order of indices
    take_deleted = Signal(int)        # Emitted with index to delete
    trim_requested = Signal(int)      # Emitted with index to trim

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(200)
        self.setMaximumWidth(300)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        header = QLabel("Recorded Takes")
        header.setObjectName("headerLabel")
        header.setAlignment(Qt.AlignCenter)
        
        self.list_widget = QListWidget()
        self.list_widget.setDragDropMode(QListWidget.InternalMove)
        self.list_widget.setSelectionMode(QListWidget.SingleSelection)
        self.list_widget.itemSelectionChanged.connect(self._on_selection_changed)
        
        # To handle drop events for reordering
        self.list_widget.model().rowsMoved.connect(self._on_rows_moved)
        
        layout.addWidget(header)
        layout.addWidget(self.list_widget)
        
        # Store internal mapping
        self._takes = []  # List of dicts from session manager

    def update_takes(self, takes_list):
        """Update the list widget with the current takes."""
        self._takes = takes_list
        self.list_widget.clear()
        
        for i, take in enumerate(takes_list):
            # Try to extract the original take number from the filename
            # filename format: take-XX.wav
            try:
                take_num = int(take["filename"].split("-")[1].split(".")[0])
            except (IndexError, ValueError):
                take_num = i + 1
                
            item = QListWidgetItem(self.list_widget)
            item.setData(Qt.UserRole, i)  # Store original index
            
            widget = TakeItemWidget(i, take_num, take.get("duration", 0.0))
            widget.delete_requested.connect(self._on_take_deleted)
            widget.trim_requested.connect(self.trim_requested.emit)
            
            # Add padding to size hint to account for QSS item padding and margins
            hint = widget.sizeHint()
            hint.setHeight(hint.height() + 16)
            item.setSizeHint(hint)
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, widget)

    def select_take(self, index):
        """Programmatically select a take by index."""
        if 0 <= index < self.list_widget.count():
            item = self.list_widget.item(index)
            self.list_widget.setCurrentItem(item)

    def clear_selection(self):
        self.list_widget.clearSelection()

    def _on_selection_changed(self):
        items = self.list_widget.selectedItems()
        if items:
            index = items[0].data(Qt.UserRole)
            self.take_selected.emit(index)

    def _on_take_deleted(self, index):
        self.take_deleted.emit(index)

    def _on_rows_moved(self, sourceParent, sourceStart, sourceEnd, destinationParent, destinationRow):
        """Handle drag and drop reordering."""
        # Rebuild the order based on visual positions
        new_order = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            original_index = item.data(Qt.UserRole)
            new_order.append(original_index)
            
        # Re-assign UserRole data to match new sequence so subsequent drops work
        for i in range(self.list_widget.count()):
            self.list_widget.item(i).setData(Qt.UserRole, i)
            
        self.takes_reordered.emit(new_order)
