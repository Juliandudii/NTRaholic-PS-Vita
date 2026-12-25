from PIL import Image, ImageDraw, ImageFont, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
S = '/tmp/claude-0/s/686048721286/scratchpad/'; f = ImageFont.truetype('/home/user/ntraholic-vita-port/port/fonts/PortSans-Bold.ttf', 30) if __import__('os').path.exists('/home/user/ntraholic-vita-port/port/fonts/PortSans-Bold.ttf') else ImageFont.load_default(30)
o = Image.new('RGB', (960 * 2 + 8, 540 * 2 + 8), (255, 255, 255)); d = ImageDraw.Draw(o)
for i, (t, n) in enumerate(((0, 'morning'), (3, 'night'))):
    a = Image.open(f'{S}v2/69/ba/old{t}.png').convert('RGB'); a = a.crop((0, (a.height - 540) // 2, 960, (a.height - 540) // 2 + 540)); b = Image.open(f'{S}v2/69/ba/new{t}.png').convert('RGB').resize((960, 540)); o.paste(a, (0, i * 548)); o.paste(b, (968, i * 548))
    for x, s in ((0, f'Before, {n}'), (968, f'Now, {n}')): w = d.textlength(s, font=f); d.rectangle((x, i * 548, x + w + 28, i * 548 + 46), fill=(27, 10, 24)); d.text((x + 14, i * 548 + 5), s, font=f, fill=(255, 239, 247))
o.save('/home/user/progress/24_balcony_background_before_after.png')
