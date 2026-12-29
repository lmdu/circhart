from pathlib import Path

from PySide6.QtGui import *
from PySide6.QtCore import *
from PySide6.QtWidgets import *

from utils import *
from config import *
from widgets import *
from backend import *

__all__ = [
	'CirchartCircosDependencyDialog',
	'CirchartKaryotypePrepareDialog',
	'CirchartBandPrepareDialog',
	'CirchartGCContentPrepareDialog',
	'CirchartGCSkewPrepareDialog',
	'CirchartDensityPrepareDialog',
	'CirchartTextPrepareDialog',
	'CirchartCreateCircosPlotDialog',
	'CirchartCreateSnailPlotDialog',
	'CirchartCircosColorSelectDialog',
	'CirchartLociPrepareDialog',
	'CirchartLinkPrepareDialog',
	'CirchartStackPrepareDialog',
	'CirchartCustomColorDialog',
	'CirchartReplaceChridDialog',
	'CirchartExtractDataDialog',
	'CirchartThanksDialog',
]

class CirchartBaseDialog(QDialog):
	_title = ""
	_wsize = QSize(400, 100)

	def __init__(self, parent=None, **kwargs):
		super().__init__(parent)
		self.kwargs = kwargs

		self.setWindowTitle(self._title)

		#self.main_layout = QVBoxLayout()
		self.main_layout = QFormLayout(self)
		self.main_layout.setRowWrapPolicy(QFormLayout.DontWrapRows)
		self.main_layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
		self.main_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
		self.main_layout.setLabelAlignment(Qt.AlignLeft)
		#self.setLayout(self.main_layout)

		self._create_widgets()
		self._init_layouts()
		self._init_widgets()
		self._create_buttons()

	def sizeHint(self):
		return self._wsize

	def _create_widgets(self):
		pass

	def _create_buttons(self):
		self.btn_box = QDialogButtonBox(
			QDialogButtonBox.StandardButton.Cancel |
			QDialogButtonBox.StandardButton.Ok
		)
		self.btn_box.accepted.connect(self._valid_form)
		self.btn_box.rejected.connect(self.reject)
		self.main_layout.addRow(self.btn_box)

	def _init_widgets(self):
		pass

	def _init_layouts(self):
		pass

	def _valid_form(self):
		self.accept()

class CirchartThanksDialog(CirchartBaseDialog):
	_title = "Acknowledgements"
	_wsize = QSize(500, 400)

	def _create_widgets(self):
		header = (
			"We used the following tools and packages "
			"to develop Circhart. We are grateful to the "
			"authors and maintainers of these tools and "
			"libraries that made this application possible."
		)

		self.header_label = QLabel(header, self)
		self.header_label.setWordWrap(True)
		self.thanks_info = QTextBrowser(self)
		self.thanks_info.setOpenLinks(True)
		self.thanks_info.setOpenExternalLinks(True)

	def _create_buttons(self):
		self.btn_box = QDialogButtonBox(
			QDialogButtonBox.StandardButton.Ok
		)
		self.btn_box.accepted.connect(self.accept)
		self.main_layout.addRow(self.btn_box)

	def _init_layouts(self):
		self.main_layout.addRow(self.header_label)
		self.main_layout.addRow(self.thanks_info)

	def set_message(self, text):
		self.thanks_info.setHtml(text)

	@classmethod
	def thank(cls, parent, text):
		dlg = cls(parent)
		dlg.set_message(text)
		dlg.exec()

class CirchartCustomColorDialog(CirchartBaseDialog):
	_title = "Show Custom Colors"
	_wsize = QSize(550, 400)

	def _create_widgets(self):
		self.table = CirchartCustomColorTable(self)
		self.input = QTextEdit(self)
		self.input.setPlaceholderText("Format: colorname = r,g,b one color per line")
		self.del_btn = QPushButton("Clear Colors", self)
		self.del_btn.clicked.connect(self._on_clear_colors)

		self.add_btn = QPushButton("Add Colors", self)
		self.add_btn.clicked.connect(self._on_add_colors)

	def _create_buttons(self):
		self.btn_box = QDialogButtonBox(
			QDialogButtonBox.StandardButton.Ok
		)
		self.btn_box.accepted.connect(self.accept)
		self.main_layout.addRow(self.btn_box)

	def _init_layouts(self):
		sub_layout = QHBoxLayout()
		self.main_layout.addRow(sub_layout)

		left_layout = QVBoxLayout()
		left_layout.addWidget(QLabel("Custom color list:", self))
		left_layout.addWidget(self.table)
		left_layout.addWidget(self.del_btn)

		right_layout = QVBoxLayout()
		right_layout.addWidget(QLabel("Input colors:", self))
		right_layout.addWidget(self.input)
		right_layout.addWidget(self.add_btn)
		
		sub_layout.addLayout(left_layout)
		sub_layout.addLayout(right_layout)

	def _on_clear_colors(self):
		SqlControl.clear_custom_colors()
		self.table._model.update_model()

	def _on_add_colors(self):
		lines = self.input.toPlainText().strip()
		count = 0

		if not lines:
			return

		colors = []
		for line in lines.split('\n'):
			count += 1

			cols = line.strip().split('=')

			try:
				name = cols[0].strip()
				color = cols[1].strip().replace(' ', '')
			except:
				return QMessageBox.critical(self, 'Error', "Error in line {}".format(count))

			if not all(v.isdigit() for v in color.split(',')):
				return QMessageBox.critical(self, 'Error', "Error in line {}".format(count))

			colors.append((name, color))

		if colors:
			SqlControl.add_custom_colors(colors)
			self.table._model.update_model()
			self.input.clear()

class CirchartCircosDependencyDialog(CirchartBaseDialog):
	_title = "Circos Perl Dependencies"
	_wsize = QSize(400, 350)
	
	def _create_widgets(self):
		self.spinner = CirchartSpinnerWidget(self)
		self.updator = QPushButton("Refresh", self)
		self.tree = CirchartEmptyTreeWidget(self)
		self.tree.setHeaderLabels(['Module', 'Version', 'Status'])
		self.tree.setIconSize(QSize(12, 12))
		self.tree.setRootIsDecorated(False)
		self.tree.header().setStretchLastSection(False)
		self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
		self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
		self.tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

	def _create_buttons(self):
		self.btn_box = QDialogButtonBox(
			QDialogButtonBox.StandardButton.Ok
		)
		self.btn_box.accepted.connect(self.accept)
		self.main_layout.addWidget(self.btn_box)

	def _init_layouts(self):
		top_layout = QHBoxLayout()
		top_layout.addWidget(self.spinner)
		top_layout.addWidget(CirchartSpacerWidget(self))
		top_layout.addWidget(self.updator)
		self.main_layout.addRow(top_layout)
		self.main_layout.addRow(self.tree)

	def _init_widgets(self):
		self.process = QProcess(self)
		self.process.setProgram(str(CIRCOS_COMMAND))
		self.process.setArguments(["-modules"])
		self.updator.clicked.connect(self.process.start)
		self.process.started.connect(self.spinner.start)
		self.process.errorOccurred.connect(self.on_error_occurred)
		self.process.errorOccurred.connect(self.spinner.stop)
		self.process.readyReadStandardError.connect(self.on_monitor_stderr)
		self.process.finished.connect(self.on_update_finished)
		self.process.finished.connect(self.spinner.stop)
		self.process.start()

	def on_error_occurred(self):
		error = self.process.errorString()
		QMessageBox.critical(self, "Error", error)

	def on_monitor_stderr(self):
		data = self.process.readAllStandardError()
		QMessageBox.critical(self, 'Error', data.data().decode())

	def on_update_finished(self, code, status):
		if status == QProcess.ExitStatus.NormalExit:
			output = self.process.readAllStandardOutput()
			result = output.data().decode()
			
			items = []

			self.tree.clear()
			for line in result.strip().split('\n'):
				cols = line.strip().split()

				if cols and cols[0] == 'ok':
					item = QTreeWidgetItem([cols[2], cols[1], cols[0]])
					item.setIcon(0, QIcon(':/icons/ok.svg'))
					self.tree.addTopLevelItem(item)

				elif cols and cols[0] == 'missing':
					item = QTreeWidgetItem([cols[1], '', cols[0]])
					item.setIcon(0, QIcon(':/icons/no.svg'))
					self.tree.addTopLevelItem(item)

class CirchartKaryotypePrepareDialog(CirchartBaseDialog):
	_title = "Prepare Karyotype Data"
	_wsize = QSize(500, 400)

	def _create_widgets(self):
		self.name_input = QLineEdit(self)
		self.select = QComboBox(self)
		self.select.currentIndexChanged.connect(self.change_genome)
		self.table = CirchartCheckTableWidget(self)
		self.table.setSortingEnabled(True)
		self.prefix_input = QLineEdit(self)
		self.custom_chrid = QCheckBox("Custom chrid", self)
		self.custom_chrid.toggled.connect(lambda x: self.main_layout.setRowVisible(self.prefix_input, x))
		
	def _init_layouts(self):
		self.main_layout.addRow("Data name:", self.name_input)
		self.main_layout.addRow("Select genome:", self.select)
		self.main_layout.addRow(QLabel("Select chromosomes:", self))
		self.main_layout.addRow(self.table)
		self.main_layout.addRow(self.custom_chrid)
		self.main_layout.addRow("Chrid prefix:", self.prefix_input)
		self.main_layout.setRowVisible(self.prefix_input, False)

	def _init_widgets(self):
		self.genome_ids = []
		genome_names = []

		for g in SqlControl.get_datas_by_type('genome'):
			self.genome_ids.append(g.id)
			genome_names.append(g.name)

		if genome_names:
			self.select.addItems(genome_names)

	def _valid_form(self):
		kn = self.name_input.text().strip()
		if not kn:
			return QMessageBox.critical(self, 'Error', "No karyotype data name input")

		selected = self.table.is_selected()
		if not selected:
			return QMessageBox.critical(self, "Error", "No chromosome selected")

		
		px = self.prefix_input.text().strip()
		if not px and self.custom_chrid.isChecked():
			return QMessageBox.critical(self, "Error", "No chrid prefix input")

		self.accept()

	def change_genome(self, index):
		self.table.change_table('genome', self.genome_ids[index])

	@classmethod
	def prepare(cls, parent=None):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			custom_chrid = dlg.custom_chrid.isChecked()
			prefix = dlg.prefix_input.text().strip()

			#get chr colors from circos
			color_file = CIRCOS_PATH / 'etc' / 'colors.ucsc.conf'

			circos_colors = {}
			with open(str(color_file)) as fh:
				for line in fh:
					if line.startswith('chr'):
						cols = line.strip().split('=')
						if ',' in cols[1]:
							circos_colors[cols[0].strip()] = cols[1].strip()

			items = []
			num = 0
			for rows in dlg.table.get_selected():
				for row in rows:
					label = row[1]
					lenght = row[2]
					num += 1

					if custom_chrid:
						if label.lower().startswith('chr'):
							code = label[3:]

						else:
							code = label

						if code.isdigit():
							chrid = '{}{}'.format(prefix, int(code))

						elif code in ['x', 'X', 'y', 'Y', 'z', 'Z', 'w', 'W']:
							chrid = '{}{}'.format(prefix, code)

						else:
							chrid = '{}{}'.format(prefix, num)

					else:
						chrid = label

					if label.lower() in circos_colors:
						color = circos_colors[label.lower()]

					else:
						temp_label = "chr{}".format(label).lower()

						if temp_label in circos_colors:
							color = circos_colors[temp_label]

						else:
							temp_label = "chr{}".format(num)
							color = circos_colors.get(temp_label, circos_colors['chrUn'])

					items.append(('chr', '-', chrid, label, 0, lenght, color))

			kname = dlg.name_input.text().strip()
			index = SqlControl.add_data(kname, 'karyotype', '')
			SqlControl.create_index_table('karyotype', index)
			SqlControl.add_index_data('karyotype', index, items)
			parent.data_tree.update_tree()

class CirchartBandPrepareDialog(CirchartBaseDialog):
	_title = "Prepare Band Data"

	def _create_widgets(self):
		self.select_karyotype = QComboBox(self)
		self.select_bands = QComboBox(self)
		self.name_input = QLineEdit(self)

	def _init_layouts(self):
		self.main_layout.addRow("Data name:", self.name_input)
		self.main_layout.addRow("Select karyotype:", self.select_karyotype)
		self.main_layout.addRow("Select bands", self.select_bands)

	def _init_widgets(self):
		ks = SqlControl.get_datas_by_type('karyotype')

		for k in ks:
			self.select_karyotype.addItem(k.name, k.id)

		bs = SqlControl.get_datas_by_type('bands')

		for b in bs:
			self.select_bands.addItem(b.name, b.id)

	def _valid_form(self):
		dn = self.name_input.text().strip()
		if not dn:
			return QMessageBox.critical(self, 'Error', "No band data name input")

		kt = self.select_karyotype.currentData()
		if not kt:
			return QMessageBox.critical(self, 'Error', "No karyotype data selected")

		bd = self.select_bands.currentData()
		if not bd:
			return QMessageBox.critical(self, 'Error', "No band data selected")

		self.accept()

	@classmethod
	def prepare(cls, parent=None):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			return {
				'dataname': dlg.name_input.text().strip(),
				'karyotype': dlg.select_karyotype.currentData(),
				'bands': dlg.select_bands.currentData()
			}

class CirchartGCContentPrepareDialog(CirchartBaseDialog):
	_title = "Prepare GC Content Data"
	_wsize = QSize(400, 100)

	def _create_widgets(self):
		self.dataname_input = QLineEdit(self)
		self.select_genome = QComboBox(self)
		self.select_karyotype = QComboBox(self)
		self.window_size = CirchartGenomeWindowSize(self)

	def _init_layouts(self):
		self.main_layout.addRow("Data name:", self.dataname_input)
		self.main_layout.addRow("Select genome:", self.select_genome)
		self.main_layout.addRow("Select karyotype:", self.select_karyotype)
		self.main_layout.addRow(self.window_size)

	def _init_widgets(self):
		gs = SqlControl.get_datas_by_type('genome')
		for g in gs:
			self.select_genome.addItem(g.name, g.id)

		ks = SqlControl.get_datas_by_type('karyotype')
		for k in ks:
			self.select_karyotype.addItem(k.name, k.id)

	def _valid_form(self):
		dn = self.dataname_input.text().strip()
		if not dn:
			return QMessageBox.critical(self, 'Error', 'No GC data name input')

		gi = self.select_genome.currentData()
		if not gi:
			return QMessageBox.critical(self, 'Error', 'No genome selected')

		ki = self.select_karyotype.currentData()
		if not ki:
			return QMessageBox.critical(self, 'Error', "No karyotype selected")

		#valid window size
		wsize = self.window_size.get_values()
		csize = SqlControl.get_karyotype_size(ki)
		count = calc_window_count(csize, wsize['window'], wsize['step'])

		if count > 25000:
			return QMessageBox.critical(self, 'Error', "The number of generated windows must not exceed 25000")

		self.accept()

	@classmethod
	def prepare(cls, parent=None):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			genome = dlg.select_genome.currentData()
			karyotype = dlg.select_karyotype.currentData()
			window_size = dlg.window_size.get_values()
			data_name = dlg.dataname_input.text()

			if genome and karyotype:
				params = {
					'dataname': data_name,
					'genome': genome,
					'karyotype': karyotype,
				}

				params.update(window_size)
				return params

class CirchartGCSkewPrepareDialog(CirchartGCContentPrepareDialog):
	_title = "Prepare GC Skew Data"

class CirchartDensityPrepareDialog(CirchartBaseDialog):
	_title = "Prepare Density Data"
	_wsize = QSize(450, 100)

	def _create_widgets(self):
		self.features = {}
		self.attributes = {}

		self.dataname_input = QLineEdit(self)
		self.select_datatype = QComboBox(self)
		self.select_annotation = QComboBox(self)
		self.select_karyotype = QComboBox(self)
		self.select_feature = QComboBox(self)
		self.select_feature.setEditable(True)
		self.filter_check = QCheckBox("Filter records by attribute values", self)
		self.filter_check.toggled.connect(self._on_filter_checked)
		self.filter_match = CirchartAttributeFilters(self)
		self.window_size = CirchartGenomeWindowSize(self)

		self.select_annotation.currentIndexChanged.connect(self._on_annotation_changed)
		self.select_datatype.currentIndexChanged.connect(self._on_datatype_changed)

	def _init_widgets(self):
		formats = [
			('Genome annotation (gtf or gff)', 'gxf'),
			('Genome variations (vcf)', 'vcf'),
			('Genome regions (bed)', 'bed')
		]

		ks = SqlControl.get_datas_by_type('karyotype')
		for k in ks:
			self.select_karyotype.addItem(k.name, k.id)

		for desc, fmt in formats:
			self.select_datatype.addItem(desc, fmt)

	def _init_layouts(self):
		self.main_layout.addRow("Data name:", self.dataname_input)
		self.main_layout.addRow("Select karyotype:", self.select_karyotype)
		self.main_layout.addRow("Source data type:", self.select_datatype)
		self.main_layout.addRow("Select source data:", self.select_annotation)
		self.main_layout.addRow("Select feature:", self.select_feature)
		self.main_layout.addRow(self.filter_check)
		self.main_layout.addRow(self.filter_match)
		self.main_layout.addRow(self.window_size)

		self.main_layout.setRowVisible(self.filter_match, False)

	def _on_filter_checked(self, flag):
		self.main_layout.setRowVisible(self.filter_match, flag)
		self.adjustSize()

	def _on_datatype_changed(self, index):
		if index == 0:
			self.main_layout.setRowVisible(self.select_feature, True)
			self.main_layout.setRowVisible(self.filter_check, True)
		else:
			self.main_layout.setRowVisible(self.select_feature, False)
			self.main_layout.setRowVisible(self.filter_check, False)
			self.filter_check.setCheckState(Qt.Unchecked)
		
		self.adjustSize()

		data_types = ['annotation', 'variants', 'regions']

		ds = SqlControl.get_datas_by_type(data_types[index])
		self.select_annotation.clear()
		for d in ds:
			self.select_annotation.addItem(d.name, d.id)

	def _on_annotation_changed(self, index):
		if self.select_datatype.currentIndex() == 0:
			if not self.features:
				ans = SqlControl.get_datas_by_type('annotation')

				for a in ans:
					meta = str_to_dict(a.meta)
					self.features[a.id] = meta['features']
					self.attributes[a.id] = meta['attributes']

			annot_id = self.select_annotation.currentData()
			self.select_feature.clear()
			self.select_feature.addItems(self.features[annot_id])
			self.filter_match.set_attrs(self.attributes[annot_id])

	def _valid_form(self):
		dn = self.dataname_input.text().strip()
		if not dn:
			return QMessageBox.critical(self, 'Error', "No data name input")

		ki = self.select_karyotype.currentData()
		if not ki:
			return QMessageBox.critical(self, 'Error', "No karyotype selected")

		#valid window size
		wsize = self.window_size.get_values()
		csize = SqlControl.get_karyotype_size(ki)
		count = calc_window_count(csize, wsize['window'], wsize['step'])

		if count > 25000:
			return QMessageBox.critical(self, 'Error', "The number of generated windows must not exceed 25000")

		di = self.select_annotation.currentData()
		if not di:
			return QMessageBox.critical(self, 'Error', "No source data selected")

		if self.select_datatype.currentIndex() == 0:
			fi = self.select_feature.currentText().strip()

			if not fi:
				return QMessageBox.critical(self, 'Error', "No feature selected or input")

			if self.filter_check.isChecked():
				fs = self.filter_match.get_filters()

				if not fs or not any(fs.values()):
					return QMessageBox.critical(self, 'Error', "No filter input")

		self.accept()

	@classmethod
	def prepare(cls, parent=None):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			annotation_id = dlg.select_annotation.currentData()
			karyotype_id = dlg.select_karyotype.currentData()
			window_size = dlg.window_size.get_values()
			feature = dlg.select_feature.currentText().strip()
			attrcheck = dlg.filter_check.isChecked()
			attrfilter = dlg.filter_match.get_filters()
			dataname = dlg.dataname_input.text().strip()
			datatype = dlg.select_datatype.currentData()

			params = {
				'annotation': annotation_id,
				'karyotype': karyotype_id,
				'feature': feature,
				'attrcheck': attrcheck,
				'attrfilter': attrfilter,
				'dataname': dataname,
				'datatype': datatype
			}

			params.update(window_size)
			return params

class CirchartTextPrepareDialog(CirchartBaseDialog):
	_title = "Prepare Text Data"
	_wsize = QSize(450, 100)

	def _create_widgets(self):
		self.dataname_input = QLineEdit(self)
		self.annot_select = QComboBox(self)
		self.select_karyotype = QComboBox(self)
		self.feat_select = QComboBox(self)
		self.feat_select.setEditable(True)
		self.attr_select = QComboBox(self)
		self.attr_select.setEditable(True)
		self.filter_match = CirchartAttributeFilters(self)
		self.filter_check = QCheckBox("Filter records by attribute values", self)
		self.filter_check.toggled.connect(self._on_filter_checked)
		self.annot_select.currentIndexChanged.connect(self._on_annotation_changed)

	def _init_widgets(self):
		self.features = {}
		self.attributes = {}

		ks = SqlControl.get_datas_by_type('karyotype')
		for k in ks:
			self.select_karyotype.addItem(k.name, k.id)

		ans = SqlControl.get_datas_by_type('annotation')
		for a in ans:
			meta = str_to_dict(a.meta)
			self.features[a.id] = meta['features']
			self.attributes[a.id] = meta['attributes']

			self.annot_select.addItem(a.name, a.id)

	def _init_layouts(self):
		self.main_layout.addRow("Data name:", self.dataname_input)
		self.main_layout.addRow("Select karyotype:", self.select_karyotype)
		self.main_layout.addRow("Select annotation:", self.annot_select)
		self.main_layout.addRow("Select feature:", self.feat_select)
		self.main_layout.addRow("Select attribute:", self.attr_select)
		self.main_layout.addRow(self.filter_check)
		self.main_layout.addRow(self.filter_match)

		self.main_layout.setRowVisible(self.filter_match, False)

	def _on_filter_checked(self, flag):
		self.main_layout.setRowVisible(self.filter_match, flag)
		self.adjustSize()

	def _on_annotation_changed(self, index):
		aid = self.annot_select.currentData()
		
		self.feat_select.clear()
		self.feat_select.addItems(self.features[aid])

		self.attr_select.clear()
		self.attr_select.addItems(self.attributes[aid])
		self.filter_match.set_attrs(self.attributes[aid])

	def _valid_form(self):
		dn = self.dataname_input.text().strip()
		if not dn:
			return QMessageBox.critical(self, 'Error', "No data name input")

		ki = self.select_karyotype.currentData()
		if not ki:
			return QMessageBox.critical(self, 'Error', "No karyotype selected")

		ai = self.annot_select.currentData()
		if not ai:
			return QMessageBox.critical(self, 'Error', "No annotation selected")

		ft = self.feat_select.currentText()
		if not ft:
			return QMessageBox.critical(self, 'Error', "No feature selected")
		
		at = self.attr_select.currentText()
		if not at:
			return QMessageBox.critical(self, 'Error', "No attribute selected")

		if self.filter_check.isChecked():
			fs = self.filter_match.get_filters()

			if not fs:
				return QMessageBox.critical(self, 'Error', "No filter input")

		self.accept()

	@classmethod
	def prepare(cls, parent=None):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			annotation_id = dlg.annot_select.currentData()
			karyotype_id = dlg.select_karyotype.currentData()
			feature = dlg.feat_select.currentText().strip()
			dataname = dlg.dataname_input.text().strip()
			attribute = dlg.attr_select.currentText().strip()
			attrcheck = dlg.filter_check.isChecked()
			attrfilter = dlg.filter_match.get_filters()

			params = {
				'annotation': annotation_id,
				'karyotype': karyotype_id,
				'feature': feature,
				'attrcheck': attrcheck,
				'attribute': attribute,
				'attrfilter': attrfilter,
				'dataname': dataname
			}

			return params

class CirchartLociPrepareDialog(CirchartBaseDialog):
	_title = "Prepare Loci Data"
	_wsize = QSize(450, 100)

	def _create_widgets(self):
		self.dataname_input = QLineEdit(self)
		self.annot_select = QComboBox(self)
		self.select_karyotype = QComboBox(self)
		self.feat_select = QComboBox(self)
		self.feat_select.setEditable(True)
		self.filter_match = CirchartAttributeFilters(self)
		self.filter_check = QCheckBox("Filter records by attribute values", self)
		self.filter_check.toggled.connect(self._on_filter_checked)
		self.annot_select.currentIndexChanged.connect(self._on_annotation_changed)

	def _init_widgets(self):
		self.features = {}
		self.attributes = {}

		ks = SqlControl.get_datas_by_type('karyotype')
		for k in ks:
			self.select_karyotype.addItem(k.name, k.id)

		ans = SqlControl.get_datas_by_type('annotation')
		for a in ans:
			meta = str_to_dict(a.meta)
			self.features[a.id] = meta['features']
			self.attributes[a.id] = meta['attributes']

			self.annot_select.addItem(a.name, a.id)

	def _init_layouts(self):
		self.main_layout.addRow("Data name:", self.dataname_input)
		self.main_layout.addRow("Select karyotype:", self.select_karyotype)
		self.main_layout.addRow("Select annotation:", self.annot_select)
		self.main_layout.addRow("Select feature:", self.feat_select)
		self.main_layout.addRow(self.filter_check)
		self.main_layout.addRow(self.filter_match)

		self.main_layout.setRowVisible(self.filter_match, False)

	def _on_filter_checked(self, flag):
		self.main_layout.setRowVisible(self.filter_match, flag)
		self.adjustSize()

	def _on_annotation_changed(self, index):
		aid = self.annot_select.currentData()
		
		self.feat_select.clear()
		self.feat_select.addItems(self.features[aid])

		self.filter_match.set_attrs(self.attributes[aid])

	def _valid_form(self):
		dn = self.dataname_input.text().strip()
		if not dn:
			return QMessageBox.critical(self, 'Error', "No data name input")

		ki = self.select_karyotype.currentData()
		if not ki:
			return QMessageBox.critical(self, 'Error', "No karyotype selected")

		ai = self.annot_select.currentData()
		if not ai:
			return QMessageBox.critical(self, 'Error', "No annotation selected")

		ft = self.feat_select.currentText()
		if not ft:
			return QMessageBox.critical(self, 'Error', "No feature selected")

		if self.filter_check.isChecked():
			fs = self.filter_match.get_filters()

			if not fs:
				return QMessageBox.critical(self, 'Error', "No filter input")

		self.accept()

	@classmethod
	def prepare(cls, parent=None):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			annotation_id = dlg.annot_select.currentData()
			karyotype_id = dlg.select_karyotype.currentData()
			feature = dlg.feat_select.currentText().strip()
			dataname = dlg.dataname_input.text().strip()
			attrcheck = dlg.filter_check.isChecked()
			attrfilter = dlg.filter_match.get_filters()

			params = {
				'annotation': annotation_id,
				'karyotype': karyotype_id,
				'feature': feature,
				'attrcheck': attrcheck,
				'attrfilter': attrfilter,
				'dataname': dataname
			}

			return params

class CirchartStackPrepareDialog(CirchartBaseDialog):
	_title = "Prepare Stack Data"
	_wsize = QSize(500, 100)

	def _create_widgets(self):
		self.data_name = QLineEdit(self)
		self.select_karyotype = QComboBox(self)
		self.input_file = CirchartBrowseWidget(self)
		self.ignore_input = QLineEdit(self)
		self.ignore_input.setText('#')
		self.chrom_column = QSpinBox(self)
		self.start_column = QSpinBox(self)
		self.end_column = QSpinBox(self)
		self.category_column = QSpinBox(self)
		self.category_order = QLineEdit(self)
		self.value_type = QComboBox(self)
		self.window_size = CirchartGenomeWindowSize(self)

	def _init_widgets(self):
		self.chrom_column.setRange(1, 1000)
		self.start_column.setRange(1, 1000)
		self.end_column.setRange(1, 1000)
		self.category_column.setRange(1, 1000)
		self.value_type.addItems(['counts', 'percent'])

		ks = SqlControl.get_datas_by_type('karyotype')
		for k in ks:
			self.select_karyotype.addItem(k.name, k.id)

	def _init_layouts(self):
		self.main_layout.addRow("Data name:", self.data_name)
		self.main_layout.addRow("Select karyotype:", self.select_karyotype)
		self.main_layout.addRow("Table file:", self.input_file)
		self.main_layout.addRow("Ignore lines start with:", self.ignore_input)
		self.main_layout.addRow("Chrom column:", self.chrom_column)
		self.main_layout.addRow("Start column:", self.start_column)
		self.main_layout.addRow("End column:", self.end_column)
		self.main_layout.addRow("Category column:", self.category_column)
		self.main_layout.addRow("Category order:", self.category_order)
		self.main_layout.addRow("Calculate value:", self.value_type)
		self.main_layout.addRow(self.window_size)

	def get_params(self):
		params = {
			'dataname': self.data_name.text().strip(),
			'tabfile': self.input_file.get_path(),
			'ignores': tuple(i.strip() for i in self.ignore_input.text().strip().strip(',').split(',') if i.strip()),
			'chromcol': self.chrom_column.value(),
			'startcol': self.start_column.value(),
			'endcol': self.end_column.value(),
			'catcol': self.category_column.value(),
			'catorder': [c.strip() for c in self.category_order.text().strip().strip(',').split(',')],
			'calctype': self.value_type.currentIndex(),
			'karyotype': self.select_karyotype.currentData(),
		}

		params.update(self.window_size.get_values())
		return params

	def _valid_form(self):
		vals = AttrDict(self.get_params())

		if not vals.dataname:
			return QMessageBox.critical(self, 'Error', "No data name input")

		if not vals.tabfile:
			return QMessageBox.critical(self, 'Error', "No table file input")

		if not vals.catorder:
			return QMessageBox.critical(self, 'Error', "No category order input")

		if not vals.karyotype:
			return QMessageBox.critical(self, 'Error', "No karyotype selected")

		#valid window size
		wsize = self.window_size.get_values()
		csize = SqlControl.get_karyotype_size(vals.karyotype)
		count = calc_window_count(csize, wsize['window'], wsize['step'])

		if count > 25000:
			return QMessageBox.critical(self, 'Error', "The number of generated windows must not exceed 25000")

		self.accept()

	@classmethod
	def prepare(cls, parent):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			params = dlg.get_params()
			return params

class CirchartLinkPrepareDialog(CirchartBaseDialog):
	_title = "Prepare Link Data"
	_wsize = QSize(500, 100)

	def _create_widgets(self):
		self.mapping_widgets = []

		self.dataname_input = QLineEdit(self)
		self.source_type = QComboBox(self)
		self.source_data = QComboBox(self)
		self.species_spin = QSpinBox(self)
		self.species_spin.setRange(1, 10)
		self.query_karyotype = QComboBox(self)
		self.subject_karyotype = QComboBox(self)

	def _init_layouts(self):
		self.subs_layout = QVBoxLayout()
		self.subs_layout.setContentsMargins(0, 10, 0, 0)
		self.main_layout.addRow("Data name:", self.dataname_input)
		self.main_layout.addRow("Synteny type:", self.source_type)
		self.main_layout.addRow("Synteny data:", self.source_data)
		self.main_layout.addRow("Query karyotype:", self.query_karyotype)
		self.main_layout.addRow("Subject karyotype:", self.subject_karyotype)
		self.main_layout.addRow("Species number:", self.species_spin)
		self.main_layout.addRow(self.subs_layout)

	def _init_widgets(self):
		self.source_type.currentIndexChanged.connect(self._on_type_changed)
		self.species_spin.valueChanged.connect(self._on_species_changed)

		synteny_types = {
			'blast': "Blast tabular file",
			'mummer': "Mummer coords file",
			'mcscanx': "McscanX collinearity file",
			'jcvi': "JCVI simple file",
		}

		for k, t in synteny_types.items():
			self.source_type.addItem(t, k)

		ks = SqlControl.get_datas_by_type('karyotype')

		for k in ks:
			self.query_karyotype.addItem(k.name, k.id)
			self.subject_karyotype.addItem(k.name, k.id)

	def _on_type_changed(self, index):
		if index > 1:
			self.main_layout.setRowVisible(3, False)
			self.main_layout.setRowVisible(4, False)
			self.main_layout.setRowVisible(5, True)
			self.main_layout.setRowVisible(6, True)
			self.clear_mapping()
			self.add_mapping('Species1', label=True)

		else:
			self.main_layout.setRowVisible(3, True)
			self.main_layout.setRowVisible(4, True)
			self.main_layout.setRowVisible(5, False)
			self.main_layout.setRowVisible(6, False)
			self.clear_mapping()

		self.source_data.clear()
		stype = self.source_type.currentData()
		ds = SqlControl.get_datas_by_type(stype)

		for d in ds:
			self.source_data.addItem(d.name, d.id)

		self.adjustSize()

	def add_mapping(self, title, label=False):
		mapwdg = CirchartSpeciesMappingWidget(title, self, label)
		self.subs_layout.addWidget(mapwdg)
		self.mapping_widgets.append(mapwdg)

	def remove_mapping(self):
		mapwdg = self.mapping_widgets.pop()
		self.subs_layout.removeWidget(mapwdg)
		mapwdg.deleteLater()

		self.adjustSize()

	def clear_mapping(self):
		while self.mapping_widgets:
			self.remove_mapping()

	def _on_species_changed(self, num):
		widget_num = len(self.mapping_widgets)

		if num > widget_num:
			j = widget_num
			for i in range(num - widget_num):
				j += 1
				self.add_mapping("Species{}".format(j))
		else:
			for i in range(widget_num - num):
				self.remove_mapping()

	def get_params(self):
		data = {'sp{}'.format(idx): wdg.get_values() for idx, wdg in enumerate(self.mapping_widgets)}
		data['datatype'] = self.source_type.currentData()
		data['dsynteny'] = self.source_data.currentData()
		data['queryk'] = self.query_karyotype.currentData()
		data['subjectk'] = self.subject_karyotype.currentData()
		data['dataname'] = self.dataname_input.text().strip()
		return data

	def _valid_form(self):
		vals = AttrDict(self.get_params())

		if not vals.dataname:
			return QMessageBox.critical(self, 'Error', "No data name input")

		if not vals.dsynteny:
			return QMessageBox.critical(self, 'Error', "No synteny data selected")

		if vals.datatype in ['blast', 'mummer']:
			if not vals.queryk:
				return QMessageBox(self, 'Error', "No query karyotype selected")

			if not vals.subjectk:
				return QMessageBox(self, 'Error', "No subject karyotype selected")

		else:
			for k, v in vals.items():
				if not k.startswith('sp'):
					continue

				if not all(v.values()):
					return QMessageBox.critical(self, 'Error', "Species information is not completely filled out")

		self.accept()

	@classmethod
	def prepare(cls, parent):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			params = dlg.get_params()
			return params

class CirchartReplaceChridDialog(CirchartBaseDialog):
	_title = "Replace Data Chrids"

	def _create_widgets(self):
		self.table = self.kwargs.get('table')
		self.is_link = self.table.startswith('linkdata')

		self.chr1_label = QLabel("Replace chrid with karyotype:", self)
		self.chr1_select = QComboBox(self)

		if self.is_link:
			self.chr1_label.setText("Replace chr1 with karyotype:")
			self.chr2_label = QLabel("Replace chr2 with karyotype:", self)
			self.chr2_select = QComboBox(self)

	def _init_layouts(self):
		self.main_layout.addRow(self.chr1_label)
		self.main_layout.addRow(self.chr1_select)

		if self.is_link:
			self.main_layout.addRow(self.chr2_label)
			self.main_layout.addRow(self.chr2_select)

	def _init_widgets(self):
		ks = SqlControl.get_datas_by_type('karyotype')

		for k in ks:
			self.chr1_select.addItem(k.name, k.id)

			if self.is_link:
				self.chr2_select.addItem(k.name, k.id)

	def perform_replace(self):
		if self.is_link:
			kid = self.chr1_select.currentData()
			ks = SqlControl.get_data_objects('karyotype', kid)

			for k in ks:
				SqlControl.update_data_chrid(self.table, k.label, k.name, 'chr1')

			kid = self.chr2_select.currentData()
			ks = SqlControl.get_data_objects('karyotype', kid)

			for k in ks:
				SqlControl.update_data_chrid(self.table, k.label, k.name, 'chr2')

		else:
			kid = self.chr1_select.currentData()

			ks = SqlControl.get_data_objects('karyotype', kid)

			for k in ks:
				SqlControl.update_data_chrid(self.table, k.label, k.name)

	@classmethod
	def replace(cls, parent, table):
		dlg = cls(parent, table=table)

		if dlg.exec() == QDialog.Accepted:
			dlg.perform_replace()

class CirchartExtractDataDialog(CirchartBaseDialog):
	_title = "Extract Data"
	_wsize = QSize(530, 100)

	def _create_widgets(self):
		self.file_browse = CirchartBrowseWidget(self)
		self.column_input = QLineEdit(self)
		self.ignore_input = QLineEdit(self)
		self.ignore_input.setText('#')
		self.output_select = QComboBox(self)
		self.output_browse = CirchartBrowseWidget(self, saver=True)
		self.output_name = QLineEdit(self)
		self.filter_check = QCheckBox("Filter rows by column values:", self)
		self.filter_tree = CirchartColumnFilterTree(self)
		self.filter_tree.setVisible(False)
		self.filter_check.toggled.connect(self._on_filter_checked)

	def _init_widgets(self):
		self.output_select.addItems(['plot data', 'link data', 'loci data', 'text data', 'stack data', 'csv file', 'tsv file'])
		self.output_select.currentTextChanged.connect(self._on_output_changed)

	def _init_layouts(self):
		self.main_layout.addRow("Table file:", self.file_browse)
		self.main_layout.addRow("Ignore lines start with:", self.ignore_input)
		self.main_layout.addRow("Select columns:", self.column_input)
		self.main_layout.addRow("Extract as:", self.output_select)
		self.main_layout.addRow("Data name:", self.output_name)
		self.main_layout.addRow("Output file:", self.output_browse)
		self.main_layout.setRowVisible(self.output_browse, False)
		self.main_layout.addRow(self.filter_check)
		self.main_layout.addRow(self.filter_tree)
		self.main_layout.setRowVisible(self.filter_tree, False)

	def _on_filter_checked(self, flag):
		self.main_layout.setRowVisible(self.filter_tree, flag)
		self.adjustSize()

	def _on_output_changed(self, otype):
		if otype.endswith('file'):
			self.main_layout.setRowVisible(self.output_name, False)
			self.main_layout.setRowVisible(self.output_browse, True)

		else:
			self.main_layout.setRowVisible(self.output_name, True)
			self.main_layout.setRowVisible(self.output_browse, False)

	def get_values(self):
		if self.filter_check.isChecked():
			fs, fv = self.filter_tree.get_filters()
		else:
			fs, fv = None, None

		return {
			'tabfile': self.file_browse.get_path(),
			'ignores': tuple(i.strip() for i in self.ignore_input.text().strip().strip(',').split(',') if i.strip()),
			'columns': [c.strip() for c in self.column_input.text().strip().strip(',').split(',')],
			'outtype': self.output_select.currentText().replace(' ', ''),
			'outfile': self.output_browse.get_path(),
			'outname': self.output_name.text().strip(),
			'filters': fs,
			'fvalues': fv
		}

	def _valid_form(self):
		vals = AttrDict(self.get_values())

		if not vals.tabfile:
			return QMessageBox.critical(self, 'Error', "No input table file")

		if not vals.columns:
			return QMessageBox.critical(self, 'Error', "No input selected columns")
		
		if not all([v.isdigit() for v in vals.columns]):
			return QMessageBox.critical(self, 'Error', "Column number input error")

		if vals.outtype.endswith('file'):
			if not vals.outfile:
				return QMessageBox.critical(self, 'Error', "No output file")

		else:
			if not vals.outname:
				return QMessageBox.critical(self, 'Error', "No input data name")

		self.accept()

	@classmethod
	def extract(cls, parent):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			vals = dlg.get_values()
			vals['columns'] = [int(c)-1 for c in vals['columns']]
			return vals

class CirchartCreateCircosPlotDialog(CirchartBaseDialog):
	_title = "Create New Circos Plot"
	_wsize = QSize(400, 300)

	def _create_widgets(self):
		self.tree = CirchartEmptyTreeWidget(self)
		self.tree.setHeaderLabels(['ID', 'Karyotype Name'])
		self.tree.setRootIsDecorated(False)
		self.tree.hideColumn(0)
		#self.tree.resizeColumnToContents(0)
		self.input = QLineEdit(self)
		
	def _init_layouts(self):
		self.main_layout.addRow("Plot name:", self.input)
		self.main_layout.addRow(QLabel("Select karyotype data:", self))
		self.main_layout.addRow(self.tree)

	def _init_widgets(self):
		for k in SqlControl.get_datas_by_type('karyotype'):
			item = QTreeWidgetItem([str(k.id), k.name])
			self.tree.addTopLevelItem(item)
			item.setCheckState(1, Qt.Unchecked)

	def _valid_form(self):
		ks = self.get_selected_karyotype()

		if not ks:
			return QMessageBox.critical(self, 'Error', "No karyotype data selected")

		pn = self.input.text().strip()

		if not pn:
			return QMessageBox.critical(self, 'Error', "No circos plot name input")

		self.accept()

	def get_selected_karyotype(self):
		it = QTreeWidgetItemIterator(self.tree)

		karyotypes = []
		while it.value():
			item = it.value()

			if item.checkState(1) == Qt.Checked:
				karyotypes.append(int(item.text(0)))

			it += 1

		return karyotypes

	@classmethod
	def create_plot(cls, parent):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			return {
				'plot_type': 'circos',
				'plot_name': dlg.input.text(),
				'karyotype': dlg.get_selected_karyotype()
			}

class CirchartCreateSnailPlotDialog(CirchartBaseDialog):
	_title = "Create New Snail Plot"

	def _create_widgets(self):
		self.select_genome = QComboBox(self)
		self.plot_name = QLineEdit(self)

	def _init_widgets(self):
		gs = SqlControl.get_datas_by_type('genome')

		for g in gs:
			self.select_genome.addItem(g.name, g.id)

	def _init_layouts(self):
		self.main_layout.addRow("Plot name:", self.plot_name)
		self.main_layout.addRow("Select genome:", self.select_genome)

	def _valid_form(self):
		gi = self.select_genome.currentData()
		pn = self.plot_name.text().strip()

		if not gi:
			return QMessageBox.critical(self, 'Error', "No genome data selected")

		if not pn:
			return QMessageBox.critical(self, 'Error', "No snail plot name input")

		self.accept()

	@classmethod
	def create_plot(cls, parent):
		dlg = cls(parent)

		if dlg.exec() == QDialog.Accepted:
			genome = dlg.select_genome.currentData()
			name = dlg.plot_name.text().strip()

			if genome and name:
				return {
					'plot_type': 'snail',
					'plot_name': name,
					'genome': genome
				}

class CirchartCircosColorSelectDialog(QDialog):
	def __init__(self, initials=[], parent=None, multiple=False):
		super().__init__(parent)

		if multiple:
			self.setWindowTitle("Select colors")
		else:
			self.color_opacity = 1
			self.setWindowTitle("Select color")

		self.multiple = multiple

		self.color_table = CirchartCircosColorTable(self, self.multiple)
		self.color_table.color_changed.connect(self.on_select_color)
		self.more_color = QPushButton("More colors", self)
		self.more_color.clicked.connect(self.on_more_color)

		self.btn_box = QDialogButtonBox(self)
		self.btn_box.addButton(self.more_color, QDialogButtonBox.ResetRole)
		self.btn_box.setStandardButtons(
			QDialogButtonBox.StandardButton.Cancel |
			QDialogButtonBox.StandardButton.Ok
		)
		self.btn_box.accepted.connect(self.accept)
		self.btn_box.rejected.connect(self.reject)

		main_layout = QVBoxLayout()
		self.color_layout = QHBoxLayout()
		main_layout.addWidget(self.color_table)
		main_layout.addSpacing(10)
		main_layout.addLayout(self.color_layout)
		main_layout.addSpacing(10)
		main_layout.addWidget(self.btn_box)
		self.setLayout(main_layout)

		if multiple:
			self.color_layout.addWidget(QLabel("Selected colors:", self))
		else:
			self.color_layout.addWidget(QLabel("Selected color:", self))

		self.selected_colors = initials
		self.show_colors()

	def sizeHint(self):
		return QSize(550, 400)

	def show_colors(self):
		if not self.selected_colors:
			return

		for i in range(1, self.color_layout.count()):
			item = self.color_layout.itemAt(i)

			if item.widget():
				item.widget().deleteLater()

		for c in self.selected_colors:
			cw = QLabel(self)
			cw.setFixedSize(16, 16)

			if c.count(',') == 3:
				c = ','.join(c.split(',')[0:3])
			cw.setStyleSheet("background-color:rgb({});border:1px solid black;".format(c))
			self.color_layout.addWidget(cw)

		if not self.multiple:
			c = self.selected_colors[0]
			chex = ''

			if c.count(',') == 3:
				vs = c.split(',')
				c = ','.join(vs[0:3])
				self.color_opacity = float(vs[3].strip())
				chex = color_rgb_to_hex(c)

			elif c.count(',') == 2:
				chex = color_rgb_to_hex(c)

			opacity_widget = QDoubleSpinBox(self)
			opacity_widget.setRange(0, 1)
			opacity_widget.setDecimals(2)
			opacity_widget.setSingleStep(0.01)
			opacity_widget.setValue(self.color_opacity)
			opacity_widget.valueChanged.connect(self.on_opacity_changed)

			self.rgb_widget = QLineEdit(self)
			self.rgb_widget.setText(c)
			self.rgb_widget.textChanged.connect(self.on_rgb_changed)
			
			self.hex_widget = QLineEdit(self)
			self.hex_widget.setText(chex)
			self.hex_widget.textChanged.connect(self.on_hex_changed)

			self.color_layout.addSpacing(20)
			self.color_layout.addWidget(QLabel("RGB:", self))
			self.color_layout.addWidget(self.rgb_widget, 3)
			self.color_layout.addWidget(QLabel("HEX:", self))
			self.color_layout.addWidget(self.hex_widget, 2)
			self.color_layout.addWidget(QLabel("Transparency:", self))
			self.color_layout.addWidget(opacity_widget, 1)

		self.color_layout.addWidget(CirchartSpacerWidget(self))

	def on_rgb_changed(self, rgb):
		if color_rgb_valid(rgb):
			rgb = rgb.replace(' ', '')
			self.selected_colors = [rgb]
			self.change_color(rgb)
			self.change_hex(rgb)

	def on_hex_changed(self, hex):
		if color_hex_valid(hex):
			rgb = color_hex_to_rgb(hex)
			self.selected_colors = [rgb]
			self.change_color(rgb)
			self.change_rgb(rgb)

	def on_opacity_changed(self, opacity):
		self.color_opacity = opacity

	def on_select_color(self, colors):
		self.selected_colors = []

		for color in colors:
			r = color.red()
			g = color.green()
			b = color.blue()
			c = "{},{},{}".format(r, g, b)
			self.selected_colors.append(c)

		if self.multiple:
			self.show_colors()

		else:
			if self.selected_colors:
				c = self.selected_colors[0]
				self.change_rgb(c)
				self.change_hex(c)
				self.change_color(c)

	def change_rgb(self, rgb):
		self.rgb_widget.blockSignals(True)
		self.rgb_widget.setText(rgb)
		self.rgb_widget.blockSignals(False)

	def change_hex(self, rgb):
		hex = color_rgb_to_hex(rgb)
		self.hex_widget.blockSignals(True)
		self.hex_widget.setText(hex)
		self.hex_widget.blockSignals(False)

	def change_color(self, c):
		item = self.color_layout.itemAt(1)
		item.widget().setStyleSheet("background-color:rgb({});border:1px solid black;".format(c))

	def on_more_color(self):
		color = QColorDialog.getColor(parent=self)

		if color.isValid():
			r = color.red()
			g = color.green()
			b = color.blue()
			c = "{},{},{}".format(r, g, b)

			if self.multiple:
				self.selected_colors.append(c)
				self.show_colors()
			else:
				self.selected_colors = [c]
				self.change_rgb(c)
				self.change_hex(c)
				self.change_color(c)

	@classmethod
	def get_color(cls, initials=[], parent=None, multiple=False):
		dlg = cls(initials, parent, multiple)

		if dlg.exec() == QDialog.Accepted:
			if multiple:
				return dlg.selected_colors

			else:
				if dlg.selected_colors:
					c = dlg.selected_colors[0]

					if c.count(',') == 3:
						c = ','.join(c.split(',')[0:3])

					if dlg.color_opacity > 0:
						return "{},{}".format(c, dlg.color_opacity)

					else:
						return c

