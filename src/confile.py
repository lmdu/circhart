__all__ = ['CirchartCircosConfile']

class Confile:
	_blocks = []

	def option(self, key, value, unit=''):
		self._blocks.append("{} = {}{}".format(key, value, unit))

	def include(self, attr):
		self._blocks.append("<<include {}>>".format(attr))
		self._blocks.append('')

	def save_to_file(self, cfile):
		with open(cfile, 'w') as fw:
			for tag in self._blocks:
				print(tag, file=fw)

class Tag:
	def __init__(self, name, attrs=None):
		self.name = name
		self.attrs = attrs

	def __enter__(self):
		if self.attrs:
			Confile._blocks.append("<{} {}>".format(self.name, self.attrs))
		else:
			Confile._blocks.append("<{}>".format(self.name))
		Confile._blocks.append('')

	def __exit__(self, *args):
		Confile._blocks.append("</{}>".format(self.name))
		Confile._blocks.append('')

class CirchartCircosConfile(Confile):
	def __init__(self, params):
		self.params = params
		self.parse()
		self.custom_colors = []

	def get_color(self, rgb):
		if rgb not in self.custom_colors:
			self.custom_colors.append(rgb)

		cid = self.custom_colors.index(rgb)
		return "cc{}".format(cid)

	def parse_ideogram(self, params):
		main_params = params['main']
		label_params = params['label']
		space_params = params['spaces']
		radius_params = params['radiuses']
		rule_params = params['rules']
		karyotype_params = params['karyotypes']

		with Tag('ideogram'):
			for k, v in main_params.items():
				match k:
					case 'spacing':
						with Tag('spacing'):
							self.option('default', v, 'r')

							for ss in space_params.values():
								s = ss['space']

								with Tag('pairwise', s['pairwise']):
									self.option('spacing', s['spacing'], 'r')

					case 'radius':
						self.option(k, v, 'r')

					case 'thickness':
						self.option(k, v, 'p')

					#case 'stroke_color':
					#	self.option(k, self.get_color(v))

					#case 'band_stroke_color':
					#	self.option(k, self.get_color(v))

					case 'band_data':
						continue

					case _:
						self.option(k, v)

			for k, v in label_params.items():
				match k:
					case 'label_size':
						self.option(k, v, 'p')

					case 'label_format':
						if v == 'chrid':
							v = 'chr'
						self.option(k, "eval(var({}))".format(v))
					
					case _:
						self.option(k, v)

			if rule_params:
				with Tag('rules'):
					for k, v in rule_params.items():
						with Tag('rule'):
							for c in v['main'].get('condition', []):
								if c.startswith('flow'):
									self.option('flow', c.split('=')[1])

								else:
									self.option('condition', c)

							ss = v['main'].get('style', [])

							for a, s in ss:		
								self.option(a, s)


		order_list = []
		display_list = []
		for k, v in karyotype_params.items():
			os, ds = v['main'][k]

			order_list.extend(os)
			display_list.extend(ds)

		self.option('chromosomes_order', ','.join(order_list))

		if len(order_list) != len(display_list):
			self.option('chromosomes_display_default', 'no')

			if display_list:
				self.option('chromosomes', ';'.join(display_list))

		radius_list = []
		for rs in radius_params.values():
			r = rs['radius']
			radius_list.append('{}:{}r'.format(r['chrom'], r['radius']))

		if radius_list:
			self.option('chromosomes_radius', ';'.join(radius_list))

	def parse_ticks(self, params):
		main_params = params['main']
		tick_params = params['ticks']

		#get global ticks parameter
		for k in ['show_ticks', 'show_tick_labels', 'chromosomes_units']:
			self.option(k, main_params[k])

		with Tag('ticks'):
			for k in ['radius', 'label_multiplier', 'orientation']:
				self.option(k, main_params[k])

			for k, v in tick_params.items():
				with Tag('tick'):
					for x, y in v['styles'].items():
						match x:
							case 'thickness' | 'size' | 'label_size' | 'label_offset':
								self.option(x, y, 'p')

							case 'spacing':
								self.option(x, y, 'u')

							#case 'color':
							#	self.option(x, self.get_color(y))

							case 'format':
								if y > 0:
									f = "%.{}f".format(y)
								else:
									f = "%d"

								self.option(x, f)

							case _:
								self.option(x, y)


	def parse_track(self, tracks, name='plot'):
		with Tag('{}s'.format(name)):
			for track in tracks:
				main_params = track['main']
				rule_params = track['rules']
				axes_params = track['axes']
				bg_params = track['backgrounds']

				with Tag(name):
					for k, v in main_params.items():
						match k:
							case 'data':
								if isinstance(v, int):
									self.option('file', 'data{}.txt'.format(v))
								else:
									self.option('file', 'data{}.txt'.format('-'.join(map(str, v))))

							case 'type':
								if v == 'highlight':
									if main_params['topmost'] == 'yes':
										self.option(k, v)

								elif v == 'link':
									pass

								elif v == 'stacked':
									self.option(k, 'histogram')

								elif v == 'bubble':
									self.option(k, 'scatter')

									#fix illegal division by zero error
									self.option('min', 0)
									self.option('max', 1)
									#self.option('glyph', 'circle')
									#self.option('label_font', 'glyph')
									#self.option('label_snuggle', 'yes')

									rule_params = {
										'rule0': {
											'main': {
												'condition': ['1', 'flow=continue'],
												'style': [
													['bubble_size', main_params['bubble_size']],
													['bubble_scale', main_params['bubble_scale']],
												]
											}
										}
									} | rule_params

								else:
									self.option(k, v)

							case 'r0r1':
								if main_params['type'] == 'highlight' and main_params['ideogram'] == 'yes':
									pass

								else:
									self.option('r0', v[0], 'r')
									self.option('r1', v[1], 'r')

							case 'r0' | 'r1':
								if main_params['type'] == 'highlight' and main_params['ideogram'] == 'yes':
									pass

								else:
									self.option(k, v)

							case 'radius' | 'bezier_radius':
								if main_params['type'] == 'link':
									self.option(k, v, 'r')

								else:
									self.option(k, v)

							case 'padding' | 'rpadding':
								self.option(k, v, 'p')

							case 'margin':
								self.option(k, v, 'u')

							case 'color' | 'fill_color' | 'stroke_color':
								if isinstance(v, list):
									cs = []

									for c in v:
										cs.append(self.get_color(c))

									self.option(k, ','.join(cs))

								else:
									#tile track like heatmap, color must use color names.
									if main_params['type'] == 'tile':
										self.option(k, self.get_color(v))

									#scatter track circle must use color name
									elif main_params['type'] == 'scatter' and main_params['glyph'] == 'circle':
										self.option(k, self.get_color(v))

									elif main_params['type'] == 'bubble' and main_params['bubble_shape'] == 'circle':
										self.option(k, self.get_color(v))

									else:
										self.option(k, v)

							#case 'fill':
							#	if v.count(',') == 2:
							#		self.option(k, self.get_color(v))

							#	else:
							#		self.option(k, v)

							case 'max_snuggle_distance' | 'snuggle_tolerance':
								self.option(k, v, 'r')

							case 'topmost':
								pass

							case 'value_limit':
								pass

							case 'min' | 'max':
								if main_params['value_limit'] == 'yes':
									if v.strip():
										self.option(k, v.strip())

							case 'ideogram':
								if main_params['topmost'] == 'yes':
									pass

								else:
									self.option(k, v)

							case 'bubble_shape':
								self.option('glyph', v)

							case 'bubble_size' | 'bubble_scale':
								pass

							case _:
								self.option(k, v)

					if rule_params:
						with Tag('rules'):
							for k, v in rule_params.items():
								with Tag('rule'):
									for c in v['main'].get('condition', []):
										if c.startswith('flow'):
											self.option('flow', c.split('=')[1])

										else:
											self.option('condition', c)

									ss = v['main'].get('style', [])

									dmin = None
									dmax = None
									logf = None

									for a, s in ss:
										#if a == 'color':
										#	self.option(a, self.get_color(s))

										if a in ['radius1', 'radius2']:
											self.option(a, s, 'r')

										elif a == 'rpadding':
											self.option(a, s, 'p')

										elif a in ['glyph_symbol']:
											self.option('value', s)

										elif a == 'label_size':
											self.option(a, s)

										elif a == 'bubble_shape':
											self.option('glyph', s)

										elif a == 'bubble_size':
											dmin, dmax = s

										elif a == 'bubble_scale':
											logf = s

										else:
											self.option(a, s)

									if dmin or logf:
										if dmin is None:
											dmin, dmax = main_params['bubble_size']

										if logf is None:
											logf = main_params['bubble_scale']

										if 'ln' in logf:
											if logf.startswith('-'):
												vmap = "eval(remap_int(-log(var(bsize)), -log(conf(.,dmax)), -log(conf(.,dmin)), {}, {}))"

											else:
												vmap = "eval(remap_int(log(var(bsize)), log(conf(.,dmin)), log(conf(.,dmax)), {}, {}))"

											vmap = vmap.format(dmin, dmax)

										elif 'log' in logf:
											if logf.startswith('-'):
												vmap = "eval(remap_int(-log(var(bsize))/log({v}), -log(conf(.,dmax))/log({v}), -log(conf(.,dmin))/log({v}), {i}, {a}))"

											else:
												vmap = "eval(remap_int(log(var(bsize))/log({v}), log(conf(.,dmin))/log({v}), log(conf(.,dmax))/log({v}), {i}, {a}))"

											logv = logf.strip('-log')
											vmap = vmap.format(v=logv, i=dmin, a=dmax)

										else:
											vmap = "eval(remap_int(var(bsize), conf(.,dmin), conf(.,dmax), {}, {}))"
											vmap = vmap.format(dmin, dmax)

										self.option('glyph_size', vmap)

					if axes_params:
						with Tag('axes'):
							for k, v in axes_params.items():
								with Tag('axis'):
									for x, y in v['main'].items():
										if x in ['spacing', 'position']:
											self.option(x, y, 'r')
										else:
											self.option(x, y)

					if bg_params:
						with Tag('backgrounds'):
							for k, v in bg_params.items():
								with Tag('background'):
									for x, y in v['main'].items():
										if x in ['y0', 'y1']:
											self.option(x, y, 'r')
										else:
											self.option(x, y)


	def parse(self):
		Confile._blocks = []
		self.custom_colors = []

		self.option('file_delim*', '\\t')

		#karyotype
		kfiles = ['karyotype{}.txt'.format(i) \
			for i in self.params['general']['global']['karyotype']]
		self.option('karyotype', ','.join(kfiles))

		imgps = {}
		imgkeys = ['radius', 'angle_offset', 'background']

		for k, v in self.params['general']['global'].items():
			if k in imgkeys:
				imgps[k] = v

		#ideogram
		ps = self.params['ideogram']
		self.parse_ideogram(ps)

		#ticks
		ps = self.params['ticks']
		self.parse_ticks(ps)

		#tracks
		plot_tracks = []
		link_tracks = []
		highlight_tracks = []

		for p in self.params:
			if p.startswith('track'):
				ps = self.params[p]

				if ps['main']['type'] == 'link':
					link_tracks.append(ps)

				elif ps['main']['type'] == 'highlight':
					if ps['main']['topmost'] == 'yes':
						plot_tracks.append(ps)
					else:
						highlight_tracks.append(ps)

				else:
					plot_tracks.append(ps)

		if plot_tracks:
			self.parse_track(plot_tracks)

		if link_tracks:
			self.parse_track(link_tracks, 'link')

		if highlight_tracks:
			self.parse_track(highlight_tracks, 'highlight')

		with Tag('image'):
			self.include('etc/image.conf')

			for k, v in imgps.items():
				if k == 'radius':
					self.option("{}*".format(k), v, 'p')

				else:
					self.option("{}*".format(k), v)

		self.include('etc/colors_fonts_patterns.conf')
		self.include('etc/housekeeping.conf')

		if self.custom_colors or self.params['colors']:
			with Tag('colors'):
				for i, c in enumerate(self.custom_colors):
					self.option('cc{}'.format(i), c)
				
				for n, c in self.params['colors'].items():
					self.option(n, c)
