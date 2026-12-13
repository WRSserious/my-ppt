#!/usr/bin/env python3
"""Suggest PPT palette tokens and plot colors; explicit data semantics required.

Usage:
  python scripts/choose_palette.py --domain biology --semantics categorical --groups 4
  python scripts/choose_palette.py --theme power --semantics diverging --center 0
  python scripts/choose_palette.py --theme nature --semantics sequential

Does NOT infer scientific meaning, reshape datasets, or render a chart.
"""
import argparse
import json
from pathlib import Path

COLORS = Path(__file__).resolve().parents[1] / 'assets' / 'palettes.json'


def srgb_component(v):
    v = v / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def luminance(h):
    rgb = [int(h[i:i+2], 16) for i in (1, 3, 5)]
    return sum(w * srgb_component(v) for w, v in zip((0.2126, 0.7152, 0.0722), rgb))


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return round((la + .05) / (lb + .05), 2)


def pick_theme(domain, palette_names):
    d = (domain or '').strip().lower().replace(' ', '_')
    candidates = []
    for name, obj in palette_names.items():
        if d and d in obj.get('domains', []):
            candidates.append(name)
    if 'power' in candidates:
        return 'power'
    if 'cell' in candidates:
        return 'cell'
    if 'energy' in candidates:
        return 'energy'
    if 'climate' in candidates:
        return 'climate'
    return candidates[0] if candidates else 'nature'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--theme', choices=['nature','cell','climate','power','energy'])
    p.add_argument('--domain', default='general')
    p.add_argument('--semantics', required=True, choices=['categorical','sequential','diverging'])
    p.add_argument('--groups', type=int, default=3, help='Only for categorical data; an integer 1..N')
    p.add_argument('--center', type=float, help='Meaningful center value for diverging, such as zero')
    args = p.parse_args()
    book = json.loads(COLORS.read_text(encoding='utf-8'))['palettes']
    name = args.theme or pick_theme(args.domain, book)
    theme = book[name]
    warnings = []
    colors = list(theme[args.semantics])
    if args.semantics == 'categorical':
        if args.groups < 1:
            p.error('--groups must be >=1')
        if args.groups > len(colors):
            warnings.append(f'{args.groups} 类超出本主题 {len(colors)} 个定性色数量，不允许循环复用颜色。建议分面、分组或标注。')
        colors = colors[:min(args.groups, len(colors))]
        if args.groups > 4:
            warnings.append('分类较多，建议直接标注并搭配形状、线型，检查低饱和相近色。')
    elif args.semantics == 'diverging' and args.center is None:
        warnings.append('发散色仅适合有语义的中心值（如0或基准）；请提供 --center 或改用 sequential。')
    else:
        warnings.append('色阶仅是演示用推荐；需要按实际数据范围和图表类型设置色标、刻度与缺失值。')

    roles = theme['roles']
    text_contrast = {k:contrast(roles[k], roles['canvas']) for k in ('title', 'body')}
    if min(text_contrast.values()) < 4.5:
        warnings.append('标题/正文与背景对比度不足 4.5:1；输出前调整为更深文本色。')
    if args.semantics == 'categorical':
        low = [c for c in colors if contrast(c, roles['canvas']) < 3]
        if low:
            warnings.append(f'以下类别色与背景对比度低于 3:1（小点/细线尤其要注意）：{", ".join(low)}；建议描边、增大点径或改深。')
    out = {'theme':name, 'theme_label':theme['display_name'], 'domain':args.domain,
           'semantics':args.semantics, 'theme_roles':roles, 'chart_colors':colors,
           'text_contrast_to_canvas':text_contrast, 'warnings':warnings,
           'provenance':'用户图片中的启发式主色；图表连续/发散色阶为原创建议，不是期刊官方标准。'}
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
