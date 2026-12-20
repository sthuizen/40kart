"""Tileable motor pool deck plates, shared by the three road materials."""
def deck():
    layers = ['''<defs>
    <linearGradient id="plate" x2="0" y2="1">
      <stop stop-color="#71808a"/><stop offset=".055" stop-color="#52616a"/>
      <stop offset=".74" stop-color="#47555e"/><stop offset="1" stop-color="#394651"/>
    </linearGradient>
    <pattern id="hazard" width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
      <rect width="24" height="24" fill="#252e36"/><rect width="11" height="24" fill="#d7a243"/>
    </pattern></defs><rect width="512" height="512" fill="#1a252e"/>''']
    for row in range(4):
        layers.append(f'<g transform="translate(0,{128*row})">')
        layers.append('''<rect x="2" y="2" width="508" height="124" rx="8" fill="url(#plate)"/>
        <path d="M45 17H467L485 36V92L467 111H45L27 92V36Z" fill="none" stroke="#303d46" stroke-width="2"/>
        <path d="M46 19H466M46 113H466" stroke="#82919a"/>
        <path d="M106 21V109M406 21V109" stroke="#22394d" stroke-width="18"/>
        <path d="M106 21V109M406 21V109" stroke="#d4b478" stroke-width="2"/>''')
        for x in (13,499):
            for y in (15,113):
                layers.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#202c34"/><circle cx="{x}" cy="{y-1}" r="3.5" fill="#869596"/>')
        for x in (36,424):
            layers.append(f'<rect x="{x}" y="47" width="52" height="34" rx="3" fill="url(#hazard)"/>')
        for x in range(137,395,16):
            layers.append(f'<path d="M{x} 32l6 6v52l-6 6" fill="none" stroke="#35434b" stroke-width="3"/><path d="M{x+8} 39v50" stroke="#63717a" stroke-width="2"/>')
        layers.append('</g>')
    return ''.join(layers)
