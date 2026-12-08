import os

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
svg_script = os.path.join(root_dir, 'src', 'circos', 'lib', 'Circos', 'SVG.pm')

target = '''my $svg = sprintf(qq{<text x="%.1f" y="%.1f" font-size="%.1fpx" font-family="%s" style="%s" transform="rotate(%.1f,%.1f,%.1f)" %s>%s</text>},'''

script="""
	my $font_weight="normal";
	my $font_style="normal";

	if ($params{font} eq "light") {
		$font_weight = "200";
	} elsif ($font_name eq "CMUBright-Semibold") {
		$font_weight="500";
	} elsif ($font_name eq "CMUBright-Bold") {
		$font_weight="bold";
	} elsif ($font_name eq "CMUBright-Oblique") {
		$font_style="italic";
	} elsif ($font_name eq "CMUBright-BoldOblique") {
		$font_weight="bold";
		$font_style="italic";
	}

	my $svg = sprintf(qq{<text x="%.1f" y="%.1f" font-size="%.1fpx" font-family="Arial" font-style="%s" font-weight="%s" style="%s" transform="rotate(%.1f,%.1f,%.1f)" %s>%s</text>},
"""

with open(svg_script, 'w+') as fp:
	lines = fp.readlines()
	fp.seek(0)

	for line in lines:
		if line.strip() == target:
			fp.write(script)

		elif line.strip() == '$font_name,':
			fp.write("\t\t\t\t\t\t\t\t\t\t$font_style,\n")
			fp.write("\t\t\t\t\t\t\t\t\t\t$font_weight,\n")

		else:
			fp.write(line)


#Fix circos colors opacity
color_script = os.path.join('src', 'circos', 'lib', 'Circos', 'Colors.pm')

script = """
	if (exists $CONF{colors}{$color}) {
		$color = $CONF{colors}{$color};
	}
"""
target = "return $alpha if ! defined $color;"

with open(color_script, 'w+') as fp:
	lines = fp.readlines()
	fp.seek(0)

	for line in lines:
		fp.write(line)

		if line.strip() == target:
			fp.write(script)
