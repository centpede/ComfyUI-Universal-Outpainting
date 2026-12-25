"""Render masks and timing data. Persist descriptions only on explicit request."""
import datetime
from pathlib import Path
import textwrap
import uuid

from PIL import Image, ImageDraw, ImageFont

from .images import array, to_tensor
from .timing import context


def save_report(text: str) -> None:
    import folder_paths

    directory = Path(folder_paths.get_output_directory()) / "UniversalOutpainting" / "Diagnostics"
    try:
        directory.mkdir(parents=True, exist_ok=True)
        name = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_") + uuid.uuid4().hex + ".txt"
        with (directory / name).open("x", encoding="utf-8") as report:
            report.write(text + "\n")
    except OSError as error:
        raise RuntimeError("Cannot save diagnostics. Check output permissions or disable text reports.") from error


def font(size):
    for path in ('DejaVuSans.ttf', 'segoeui.ttf'):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


class UniversalOutpaintDiagnostics:
    CATEGORY = 'Universal Outpainting'
    FUNCTION = 'run'
    RETURN_TYPES = ('IMAGE',)

    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {'info': ('UNIVERSAL_OUTPAINT_INFO',), 'save_diagnostic_report': ('BOOLEAN',
            {'default': False, 'tooltip': 'Save prompts and scene descriptions as a local text file. Preview remains visible.'})}}

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float('nan')

    def run(self, info, save_diagnostic_report=False):
        now = context()
        lines = list(info['info'])
        for label, t in info['timings'].items():
            if t is None:
                value = 'skipped'
            elif now is None or t[0] is None:
                value = '%.2f s (last measurement)' % t[1]
            elif now != t[0]:
                value = 'Cached (last %.2f s)' % t[1]
            else:
                value = '%.2f s' % t[1]
            lines.append(label + '   ' + value)
        blocks = []
        for label, prompt in zip(('Pass 1', 'Environment and repair'), info['prompts']):
            if prompt:
                blocks.extend([label] + textwrap.wrap(prompt, 108))
        text = '\n'.join(lines + [''] + blocks)
        if save_diagnostic_report:
            save_report(text)
        start = 106 + len(lines) * 31
        canvas = Image.new('RGB', (1560, start + 410 + len(blocks) * 32), '#10232c')
        d = ImageDraw.Draw(canvas)
        a, b, c = (font(32), font(23), font(21))
        d.text((42, 25), 'UNIVERSAL OUTPAINTING    /    16:9    /    DIAGNOSTICS', font=a, fill='#78e5c7')
        for i, line in enumerate(lines):
            d.text((42, 89 + i * 31), line, font=b, fill='#ecf2f4')
        for i, label in enumerate(['01    Subject completion', '02    Environment',
            '03    Seam correction']):
            x = 42 + i * 500
            d.text((x, start), label, font=b, fill='#78e5c7')
            mask = info['masks'][i] if i < len(info['masks']) else None
            if mask is not None:
                img = Image.fromarray((mask * 255).astype('uint8'))
                img.thumbnail((462, 235), Image.Resampling.NEAREST)
                canvas.paste(img, (x + (462 - img.width) // 2, start + 45 + (235 - img.height) // 2))
            else:
                d.text((x, start + 120), 'skipped', font=b, fill='#9bb7c1')
        d.text((42, start + 291), 'White = generate    /    Black = protect    /    Times exclude VAE, CLIP and file output',
            fill='#a9c4cd', font=c)
        for i, line in enumerate(blocks):
            d.text((42, start + 348 + i * 32), line, font=c, fill='#78e5c7' if line in ('Pass 1',
                'Environment and repair') else 'white')
        return (to_tensor(array(canvas)),)
