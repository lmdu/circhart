import random

from PySide6.QtGui import *
from PySide6.QtCore import *
from PySide6.QtWidgets import *

from config import *
from backend import *

__all__ = [
	'CirchartDataTreeModel',
	'CirchartPlotTreeModel',
	'CirchartDataTableModel',
	'CirchartKaryotypeDelegate',
	'CirchartKaryotypeTableModel',
	'CirchartCircosColorModel',
	'CirchartCustomColorModel',
	'CirchartDataFilterModel',
	'CirchartDataFilterDelegate',
	'CirchartColumnFilterModel',
	'CirchartColumnFilterDelegate',
]

class CirchartBaseTableModel(QAbstractTableModel):
	row_count = Signal(int)
	col_count = Signal(int)
	sel_count = Signal(int)
	_headers = []
	_fields = []
	_table = None

	def __init__(self, parent=None, checkable=False, sortable=False):
		super().__init__(parent)
		self.checkable = checkable
		self.sortable = sortable

		self.displays = []
		self.selected = []

		self.total_count = 0
		self.read_count = 0
		self.read_size = 200

		self.cache_data = {}

		self.order_by = None
		self.order_asc = True
		self.filters = {}

	def rowCount(self, parent=QModelIndex()):
		if parent.isValid():
			return 0

		return len(self.displays)

	def columnCount(self, parent=QModelIndex()):
		if parent.isValid():
			return 0

		return len(self._headers)

	def data(self, index, role=Qt.DisplayRole):
		if not index.isValid():
			return None

		row = index.row()
		col = index.column()

		if role == Qt.DisplayRole:
			return self.get_value(row, col)

		elif role == Qt.CheckStateRole:
			if col == 0 and self.checkable:
				if self.displays[row] in self.selected:
					return Qt.Checked

				else:
					return Qt.Unchecked

	def setData(self, index, value, role):
		if not index.isValid():
			return False

		row = index.row()
		col = index.column()

		if role == Qt.CheckStateRole and col == 0:
			rowid = self.displays[row]

			if Qt.CheckState(value) == Qt.Checked:
				if rowid not in self.selected:
					self.selected.append(rowid)

			else:
				if rowid in self.selected:
					self.selected.remove(rowid)

			self.dataChanged.emit(index, index)
			self.sel_count.emit(len(self.selected))

			return True

		return False

	def flags(self, index):
		flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable

		if index.column() == 0:
			flags |= Qt.ItemIsUserCheckable

		return flags

	def sort(self, column, order):
		if self._table is None:
			return

		if self._fields:
			self.order_by = self._fields[column]

		else:
			fields = SqlBase.get_fields(self._table)
			self.order_by = fields[column]

		if order == Qt.SortOrder.DescendingOrder:
			self.order_asc = False

		elif order == Qt.AscendingOrder:
			self.order_asc = True

		else:
			self.order_by = None

		self.update_model()

	def headerData(self, section, orientation, role=Qt.DisplayRole):
		if orientation == Qt.Horizontal and role == Qt.DisplayRole:
			return self._headers[section]

	def canFetchMore(self, parent):
		if parent.isValid():
			return False

		if self.read_count < self.total_count:
			return True

		return False

	def fetchMore(self, parent):
		if parent.isValid():
			return

		ids = SqlBase.get_column(self.read_sql)
		fetch_count = len(ids)
		fetch_end = self.read_count+fetch_count-1
		self.beginInsertRows(QModelIndex(), self.read_count, fetch_end)
		self.displays.extend(ids)
		self.read_count += fetch_count
		self.endInsertRows()

	def set_headers(self, headers):
		self._headers = headers

	def set_fields(self, fields):
		self._fields = fields

	def set_table(self, table):
		self._table = table
		self.order_by = None
		self.order_asc = True

	def set_filter(self, **filters):
		pass

	@property
	def count_sql(self):
		return SqlQuery(self._table)\
			.select('COUNT(1)')\
			.first()

	@property
	def delete_sql(self):
		return SqlQuery(self._table)\
			.delete()\
			.where('id=?')

	@property
	def read_sql(self):
		remain_count = self.total_count - self.read_count
		fetch_count = min(self.read_size, remain_count)
		sql = SqlQuery(self._table)\
			.select('id')\
			.limit(fetch_count)\
			.offset(self.read_count)

		if self.order_by:
			sql = sql.orderby(self.order_by, asc=self.order_asc)

		return sql

	@property
	def get_sql(self):
		return SqlQuery(self._table)\
			.select(*self._fields)\
			.where('id=?')\
			.first()

	def update_cache(self, row):
		row_id = self.displays[row]
		self.cache_data ={row: SqlBase.get_row(self.get_sql, row_id)}

	def update_count(self):
		self.row_count.emit(self.total_count)
		self.col_count.emit(len(self._headers))

	def get_value(self, row, col):
		if row not in self.cache_data:
			self.update_cache(row)

		if self.cache_data[row]:
			return self.cache_data[row][col]

	def get_id(self, index):
		return self.displays[index.row()]

	def get_table(self):
		return self._table

	def select_all(self):
		sql = SqlQuery(self._table)\
			.select('id')

		self.beginResetModel()
		self.selected = SqlBase.get_column(sql)
		self.endResetModel()

	def deselect_all(self):
		self.beginResetModel()
		self.selected = []
		self.endResetModel()

	def update_select(self, selected):
		self.beginResetModel()
		self.selected = selected
		self.endResetModel()

	def remove_row(self, index, parent=QModelIndex()):
		row = index.row()
		self.beginRemoveRows(parent, row, row)
		SqlBase.delete_row(self.delete_sql, self.displays[row])
		self.displays.pop(row)
		self.total_count -= 1
		self.read_count -= 1
		self.endRemoveRows()
		self.update_count()

	def update_model(self):
		self.beginResetModel()
		self.read_count = 0
		self.selected = []
		self.total_count = SqlBase.get_one(self.count_sql) or 0
		self.displays = SqlBase.get_column(self.read_sql)
		self.read_count = len(self.displays)
		self.cache_data = {}
		self.endResetModel()
		self.update_count()

	def reset_model(self):
		self.beginResetModel()
		self.cache_data = {}
		self.read_count = 0
		self.displays = []
		self.selected = []
		self.total_count = 0
		self.order_by = None
		self.order_asc = True
		self.endResetModel()
		self.update_count()

	def clear_model(self):
		sql = SqlQuery(self._table).delete()
		SqlBase.query(sql)
		self.reset()

	def update_row_by_dataid(self, data_id):
		if data_id in self.displays:
			row_id = self.displays.index(data_id)
			self.update_cache(row_id)

	def get_selected_rows(self):
		if not self.selected:
			return

		select_count = len(self.selected)
		extract_once = 100

		if select_count == self.total_count:
			sql = SqlQuery(self._table).select()

			rows = []

			for row in SqlBase.query(sql):
				rows.append(row)

				if len(rows) == extract_once:
					yield rows

			if rows:
				yield rows

		else:
			for i in range(0, select_count, extract_once):
				ids = self.selected[i:i+extract_once]

				sql = SqlQuery(self._table)\
					.select()\
					.where('id IN ({})'.format(','.join(['?']*len(ids))))

				yield SqlBase.get_rows(sql, *ids)

class CirchartDataTableModel(CirchartBaseTableModel):
	def change_table(self, table):
		self.set_table(table)
		fields = [field.capitalize() for field in SqlBase.get_fields(table)]
		self.set_headers(fields)

class CirchartKaryotypeDelegate(QStyledItemDelegate):
	def __init__(self, parent=None):
		super().__init__(parent)

	def createEditor(self, parent, option, index):
		col = index.column()

		if col == 3:
			return QLineEdit(parent)

		elif col == 7:
			return QColorDialog(parent)

	def setEditorData(self, editor, index):
		col = index.column()

		if col == 7:
			value = index.data(Qt.BackgroundRole)
			editor.setCurrentColor(value)

		elif col == 3:
			value = index.data(Qt.DisplayRole)
			editor.setText(value)

	def setModelData(self, editor, model, index):
		col = index.column()

		if col == 7:
			value = editor.currentColor()

			if value.isValid():
				model.setData(index, value, Qt.EditRole)

		elif col == 3:
			value = editor.text()
			model.setData(index, value, Qt.EditRole)

	def updateEditorGeometry(self, editor, option, index):
		if index.column() == 3:
			editor.setGeometry(option.rect)


class CirchartKaryotypeTableModel(CirchartDataTableModel):
	def data(self, index, role=Qt.DisplayRole):
		if not index.isValid():
			return None

		row = index.row()
		col = index.column()

		if role == Qt.DisplayRole:
			if col == 7:
				return None

			return self.get_value(row, col)

		elif role == Qt.CheckStateRole:
			if col == 0 and self.checkable:
				if self.displays[row] in self.selected:
					return Qt.Checked

				else:
					return Qt.Unchecked

		elif role == Qt.BackgroundRole:
			if col == 7:
				c = self.get_value(row, col)

				if c.count(',') == 2:
					r, g, b = c.split(',')
					c = QColor(int(r), int(g), int(b))
					return c

				elif c.count(',') == 3:
					r, g, b, a = c.split(',')
					c = QColor(int(r), int(g), int(b))
					c.setAlphaF(float(a))
					return c

	def flags(self, index):
		flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable

		if index.column() in [3, 7]:
			flags |= Qt.ItemIsEditable

		return flags

	def setData(self, index, value, role):
		if role == Qt.EditRole:
			col = index.column()

			if col == 3:
				self.update_name(index, value)

			elif col == 7:
				self.update_color(index, value)

			self.dataChanged.emit(index, index)
			return True

		return False

	def update_name(self, index, name):
		kid = self.get_id(index)
		sql = SqlQuery(self._table)\
			.update('chrid')\
			.where('id=?')

		SqlBase.update_row(sql, name, kid)

	def update_color(self, index, color):
		kid = self.get_id(index)
		r, g, b, _ = color.toTuple()
		color = "{},{},{}".format(r, g, b)
		sql = SqlQuery(self._table)\
			.update('color')\
			.where('id=?')

		SqlBase.update_row(sql, color, kid)

	def update_single_color(self, color):
		r, g, b, _ = color.toTuple()
		color = "{},{},{}".format(r, g, b)
		sql = SqlQuery(self._table)\
			.update('color')
		SqlBase.update_row(sql, color)

		sindex = self.createIndex(0, 7)
		eindex = self.createIndex(self.total_count-1, 7)
		self.dataChanged.emit(sindex, eindex)

	def update_random_color(self):
		colors = []

		for i in range(self.total_count):
			r = random.randint(0, 255)
			g = random.randint(0, 255)
			b = random.randint(0, 255)
			colors.append('{},{},{}'.format(r, g, b))

		sql = SqlQuery(self._table)\
			.update('color')\
			.where('rowid=?')

		for i, c in enumerate(colors, 1):
			SqlBase.update_row(sql, c, i)

		sindex = self.createIndex(0, 7)
		eindex = self.createIndex(self.total_count-1, 7)
		self.dataChanged.emit(sindex, eindex)

	def update_default_color(self):
		#get chr colors from circos
		color_file = CIRCOS_PATH / 'etc' / 'colors.ucsc.conf'

		circos_colors = {}
		with open(str(color_file)) as fh:
			for line in fh:
				if line.startswith('chr'):
					cols = line.strip().split('=')
					if ',' in cols[1]:
						circos_colors[cols[0].strip().lower()] = cols[1].strip()

		sql = SqlQuery(self._table)\
			.update('color')\
			.where('rowid=?')

		for i in range(self.total_count):
			name = self.createIndex(i, 3).data(Qt.DisplayRole)
			label = self.createIndex(i, 4).data(Qt.DisplayRole)

			if label.lower() in circos_colors:
				color = circos_colors[label.lower()]

			elif name.lower() in circos_colors:
				color = circos_colors[name.lower()]

			else:
				temp = 'chr{}'.format(i+1)

				if temp in circos_colors:
					color = circos_colors[temp]
				else:
					color = circos_colors['chrun']

			SqlBase.update_row(sql, color, i+1)

		sindex = self.createIndex(0, 7)
		eindex = self.createIndex(self.total_count-1, 7)
		self.dataChanged.emit(sindex, eindex)

class CirchartDataTreeModel(CirchartBaseTableModel):
	_table = 'data'
	_fields = ['name', 'type']
	_headers = ['Name', 'Type']

	def rename_data(self, index, data_name):
		data_id = self.get_id(index)
		SqlControl.rename_data(data_id, data_name)
		uindex = index.siblingAtColumn(0)
		self.dataChanged.emit(uindex, index)

	def data(self, index, role=Qt.DisplayRole):
		if not index.isValid():
			return None

		row = index.row()
		col = index.column()

		if role == Qt.DisplayRole:
			return self.get_value(row, col)

		elif role == Qt.CheckStateRole:
			if col == 0 and self.checkable:
				if self.displays[row] in self.selected:
					return Qt.Checked

				else:
					return Qt.Unchecked

		elif role == Qt.DecorationRole:
			if col == 0:
				dt = self.get_value(row, 1)

				if dt.endswith(('data', 'karyotype')):
					return QIcon(':/icons/pdata.svg')

				else:
					return QIcon(':/icons/file.svg')

class CirchartPlotTreeModel(CirchartBaseTableModel):
	_table = 'plot'
	_fields = ['name', 'type']
	_headers = ['Name', 'Type']

	def rename_plot(self, index, plot_name):
		plot_id = self.get_id(index)
		SqlControl.rename_plot(plot_id, plot_name)
		uindex = index.siblingAtColumn(0)
		self.dataChanged.emit(uindex, index)

	def data(self, index, role=Qt.DisplayRole):
		if not index.isValid():
			return None

		row = index.row()
		col = index.column()

		if role == Qt.DisplayRole:
			return self.get_value(row, col)

		elif role == Qt.CheckStateRole:
			if col == 0 and self.checkable:
				if self.displays[row] in self.selected:
					return Qt.Checked

				else:
					return Qt.Unchecked

		elif role == Qt.DecorationRole:
			if col == 0:
				pt = self.get_value(row, 1)
				return QIcon(':/icons/{}.svg'.format(pt))

class CirchartCustomColorModel(CirchartBaseTableModel):
	_table = 'color'
	_fields = ['name', 'color']
	_headers = ['Name', 'Color']

	def data(self, index, role=Qt.DisplayRole):
		if not index.isValid():
			return None

		row = index.row()
		col = index.column()

		if role == Qt.DisplayRole:
			return self.get_value(row, col)

		elif role == Qt.BackgroundRole:
			if col == 1:
				r, g, b = self.get_value(row, col).split(',')
				return QColor(int(r), int(g), int(b))
	
class CirchartCircosColorModel(QAbstractTableModel):
	def __init__(self, parent=None):
		super().__init__(parent)
		self._colors = []
		self._lens = []
		self._rows = 0
		self._cols = 16

	def rowCount(self, parent):
		return self._rows

	def columnCount(self, parent):
		return self._cols

	def flags(self, index):
		row = index.row()
		col = index.column()

		if col == 0:
			return Qt.ItemIsEnabled

		elif col > 0 and col < self._lens[row]:
			return Qt.ItemIsEnabled | Qt.ItemIsSelectable

		return Qt.NoItemFlags

	def data(self, index, role=Qt.DisplayRole):
		if not index.isValid():
			return

		row = index.row()
		col = index.column()

		if col == 0 and role == Qt.DisplayRole:
			return self._colors[row][col]

		elif role == Qt.BackgroundRole:
			if col > 0 and col < self._lens[row]:
				return self._colors[row][col]

	def set_data(self, colors, lens):
		self.beginInsertRows(QModelIndex(), 0, len(colors)-1)
		self._colors = colors
		self._rows = len(colors)
		#self._cols = 16
		self._lens = lens
		self.endInsertRows()

	def get_color(self, index):
		row = index.row()
		col = index.column()
		return self._colors[row][col]

class CirchartDataFilterModel(QAbstractTableModel):
	_headers = ['And/Or', 'Field', 'Condition', 'Value']

	def __init__(self, parent=None):
		super().__init__(parent)

		self._filters = []

	def rowCount(self, parent=QModelIndex()):
		return len(self._filters)

	def columnCount(self, parent=QModelIndex()):
		return len(self._headers)

	def data(self, index, role=Qt.DisplayRole):
		if not index.isValid():
			return None

		if role == Qt.DisplayRole:
			col = index.column()
			row = index.row()
			return self._filters[row][col]

	def setData(self, index, value, role=Qt.ItemDataRole):
		if role == Qt.EditRole:
			col = index.column()
			row = index.row()

			self._filters[row][col] = value
			self.dataChanged.emit(index, index)
			return True

		return False

	def headerData(self, section, orientation, role=Qt.DisplayRole):
		if role != Qt.DisplayRole:
			return None

		if orientation == Qt.Horizontal:
			return self._headers[section]

	def flags(self, index):
		if index.row() == 0 and index.column() == 0:
			return Qt.NoItemFlags

		flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemNeverHasChildren | Qt.ItemIsEditable

		return flags

	def add_filter(self):
		row_num = len(self._filters)
		self.beginInsertRows(QModelIndex(), row_num, row_num)
		if row_num:
			self._filters.append(['And', 'id', '>', 0])
		else:
			self._filters.append(['', 'id', '>', 0])
		self.endInsertRows()

	def delete_filter(self):
		row_num = len(self._filters)

		if row_num == 0:
			return

		row_num -= 1

		self.beginRemoveRows(QModelIndex(), row_num, row_num)
		self._filters.pop()
		self.endRemoveRows()

	def clear_filters(self):
		self.beginResetModel()
		self._filters = []
		self.endResetModel()

	def get_filters(self):
		fs = []

		for f in self._filters:
			if f[2] == 'equals':
				f[2] = '='

			elif f[2] == 'contains':
				f[2] = 'like'
				f[3] = "'%{}%'".format(f[3])

			elif f[2] == 'startswith':
				f[2] = 'like'
				f[3] = "'{}%'".format(f[3])

			elif f[2] == 'endswith':
				f[2] = 'like'
				f[3] = "'%{}'".format(f[3])

			else:
				f[3] = str(f[3])

			fs.append(' '.join(f))

		return ' '.join(fs)

class CirchartColumnFilterModel(CirchartDataFilterModel):
	_headers = ['And/Or', 'Column', 'Type', 'Condition', 'Value']

	def add_filter(self):
		row_num = len(self._filters)
		self.beginInsertRows(QModelIndex(), row_num, row_num)
		if row_num:
			self._filters.append(['And', 1, 'text', 'equals', ''])
		else:
			self._filters.append(['', 1, 'text', 'equals', ''])
		self.endInsertRows()

	def get_filters(self):
		fs = []
		fv = []

		for f in self._filters:
			findex = f[1] - 1
			flogic = f[0].lower()

			if f[2] == 'text':
				vindex = len(fv)

				match f[3]:
					case 'equals':
						fs.append("{} fcols[{}] == fvals[{}]".format(flogic, findex, vindex))

					case 'contains':
						fs.append("{} fvals[{}] in fcols[{}]".format(flogic, vindex, findex))

					case 'in':
						fs.append("{} fcols[{}] in fvals[{}]".format(flogic, findex, vindex))

					case 'startswith':
						fs.append("{} fcols[{}].startswith(fvals[{}])".format(flogic, findex, vindex))

					case 'endswith':
						fs.append("{} fcols[{}].endswith(fvals[{}])".format(flogic, findex, vindex))

				if f[3] == 'in':
					f[4]= {v.strip() for v in f[4].strip().split(',')}

				fv.append(f[4])

			else:
				if f[3] == '=':
					f[3] = '=='

				fs.append("{} float(fcols[{}]) {} {}".format(flogic, findex, f[3], f[4]))

		fs = ' '.join(fs)

		return fs, fv


class CirchartDataFilterDelegate(QStyledItemDelegate):
	def __init__(self, parent=None, table=None):
		super().__init__(parent)

		self._logics = ["And", "Or"]

		table = table.split('_')[0]
		fs, ft = SqlControl.get_field_types(table)
		self._fields = ['id']
		self._fields.extend(fs[:-1])
		self._ftypes = [int]
		self._ftypes.extend(ft[:-1])

	def paint(self, painter, option, index):
		QStyledItemDelegate.paint(self, painter, option, index)

	def createEditor(self, parent, option, index):
		col = index.column()
		row = index.row()
		val = index.data()
		new_index = index.siblingAtColumn(1)
		fname = new_index.data()
		idx = self._fields.index(fname)

		if col < 3:
			editor = QComboBox(parent)

			if col == 0 and index.row() > 0:
				editor.addItems(self._logics)

			elif col == 1:
				editor.addItems(self._fields)

			elif col == 2:
				if self._ftypes[idx] in [int, float]:
					editor.addItems(['>', '>=', '<', '<=', '=', '!='])

				else:
					editor.addItems(['equals', 'contains', 'startswith', 'endswith'])

		else:
			if self._ftypes[idx] == float:
				editor = QDoubleSpinBox(parent)
				editor.setRange(-10000, 10000)

			elif self._ftypes[idx] == int:
				editor = QSpinBox(parent)
				editor.setRange(0, 1000000000)

			else:
				editor = QStyledItemDelegate.createEditor(self, parent, option, index)

		return editor

	def setEditorData(self, editor, index):
		col = index.column()
		row = index.row()
		val = index.data()

		new_index = index.siblingAtColumn(1)
		fname = new_index.data()
		idx = self._fields.index(fname)

		if col == 0 and row > 0:
			idx = editor.findText(val)
			editor.setCurrentIndex(idx)

		elif col == 1 or col == 2:
			idx = editor.findText(val)
			editor.setCurrentIndex(idx)

		elif col == 3 and self._ftypes[idx] in [float, int]:
			editor.setValue(val)

		else:
			QStyledItemDelegate.setEditorData(self, editor, index)

	def setModelData(self, editor, model, index):
		QStyledItemDelegate.setModelData(self, editor, model, index)

class CirchartColumnFilterDelegate(QStyledItemDelegate):
	def __init__(self, parent=None):
		super().__init__(parent)

	def paint(self, painter, option, index):
		QStyledItemDelegate.paint(self, painter, option, index)

	def createEditor(self, parent, option, index):
		col = index.column()
		row = index.row()
		val = index.data()

		editor = QStyledItemDelegate.createEditor(self, parent, option, index)
		
		if col == 0:
			editor = QComboBox(parent)
			editor.addItems(['And', 'Or'])

		elif col == 1:
			editor = QSpinBox(parent)
			editor.setRange(1, 10000)

		elif col == 2:
			editor = QComboBox(parent)
			editor.addItems(['text', 'number'])

		elif col == 3:
			editor = QComboBox(parent)
			ftype = index.siblingAtColumn(2).data()

			if ftype == 'text':
				editor.addItems(['equals', 'contains', 'startswith', 'endswith', 'in'])

			else:
				editor.addItems(['=', '>', '>=', '<', '<=', '!='])

		elif col == 4:
			ftype = index.siblingAtColumn(2).data()
			fcond = index.siblingAtColumn(3).data()

			if ftype == 'number':
				editor = QDoubleSpinBox(parent)
				editor.setRange(-100000000, 100000000)
				editor.setDecimals(5)

			elif fcond == 'in':
				editor = QPlainTextEdit(parent)

		return editor

	def setEditorData(self, editor, index):
		col = index.column()
		row = index.row()
		val = index.data()

		if col in [0, 2, 3]:
			idx = editor.findText(val)
			editor.setCurrentIndex(idx)

		elif col == 1:
			editor.setValue(val)

		else:
			if isinstance(editor, QPlainTextEdit):
				editor.setPlainText(val)

			elif isinstance(editor, QDoubleSpinBox):
				if isinstance(val, float):
					editor.setValue(val)

			else:
				editor.setText(str(val))

	def setModelData(self, editor, model, index):
		QStyledItemDelegate.setModelData(self, editor, model, index)

