"""绘制小穗的原创像素角色、肖像和可在 Spine 4.2 运行的动作。需要 Pillow。"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw
from courier_gear import make_equipment, save_mappings

folder = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description='重新绘制小穗和阿烬的 Spine 图集、骨架和肖像。')
parser.add_argument('--output',type=Path,help='输出目录；默认使用同目录的 forest-guide 或体验包的村民模组。')
parser.add_argument('--cover',action='store_true',help='另存一张模组封面 preview.png。')
parser.add_argument('--write-mappings',type=Path,help='同时生成可编译的 FittedGearMap.cs 装备映射。')
options = parser.parse_args()
example = folder / 'forest-guide'
out = options.output or (example if example.is_dir() else folder.parent / '本地模组' / 'foglight-02-keeper')
out.mkdir(parents=True,exist_ok=True)
ink, deep, leaf, mint, light = '#24333b', '#20524e', '#348678', '#61b6a0', '#b6e2be'
hair, sun, skin, paper, gold = '#734337', '#d89257', '#f3bc86', '#ffe6ab', '#eabd68'
pieces = {}


def new(name):
    global im, d
    im = Image.new('RGBA', (80, 80))
    pieces[name] = im
    d = ImageDraw.Draw(im)


def poly(color, *xy):
    d.polygon(xy, fill=color)


def line(color, *xy, width=1):
    d.line(xy, fill=color, width=width)


# 各部件用统一坐标绘制，按实际边界装入图集。
for name, x in [('far-boot', 31), ('near-boot', 44)]:
    new(name)
    poly(ink, (x-4,53),(x+6,53),(x+5,66),(x+9,69),(x+9,72),(x-5,72),(x-6,68))
    poly('#685549', (x-2,55),(x+4,55),(x+2,65),(x+7,69),(x+6,70),(x-3,70))
    line(gold,(x-2,64),(x+3,64),width=2)
    line('#bc9369',(x,68),(x+3,68))
    # 脚跟随左右腿分别摆动，背面画跟缝与鞋底。
    new(name+'-back')
    poly(ink,(x-4,53),(x+6,53),(x+5,64),(x+6,69),(x+4,72),(x-4,72),(x-5,69))
    poly('#685549',(x-2,54),(x+4,54),(x+3,64),(x+4,68),(x+2,70),(x-3,70))
    line('#a17f60',(x,57),(x,68))
    line(gold,(x-2,64),(x+2,64))
    # 装备旅行靴时，鞋筒包住原来的小腿，鞋头只在正面露出。
    far = name == 'far-boot'
    leather = '#693e39' if far else '#8d513d'
    for back in (False, True):
        suffix = '-back' if back else ''
        new('gear-'+name+suffix)
        toe = x+5 if back else x+8
        poly(ink,(x-4,53),(x+6,53),(x+5,63),(toe,68),(toe,70),(toe-2,72),(x-5,72),(x-5,67))
        poly(leather,(x-2,55),(x+4,55),(x+3,64),(toe-1,68),(toe-2,70),(x-3,70))
        line('#ba7955',(x-2,56),(x+4,56),width=2)
        if back:
            line('#c99976',(x+1,59),(x+1,67))
            line('#ab7b59',(x-3,68),(x+3,68))
        else:
            line('#b97c57',(x-2,60),(x+3,62))
            line(gold,(x+2,61),(x+3,61),width=2)
            line('#d49769',(x+1,67),(toe-2,68))
        line('#4a3937',(x-3,70),(toe-2,70))

for name in ['coat','coat-back']:
    new(name)
    poly(ink, (27,34),(44,34),(52,41),(55,54),(58,61),(50,64),(43,63),(37,66),(30,63),(21,64),(18,59),(22,43))
    poly(deep, (27,36),(44,36),(50,42),(53,54),(55,60),(48,62),(41,60),(36,63),(30,61),(21,61),(24,45))
    poly(leaf, (26,36),(43,36),(50,43),(46,48),(51,58),(40,56),(36,61),(25,58),(21,59),(25,46))
    poly(mint, (27,38),(42,37),(42,41),(32,48),(24,51))
    if name=='coat':
        poly('#a16b46',(39,42),(43,41),(33,58),(28,59))
        d.rectangle((25,53,35,60),fill=ink)
        d.rectangle((26,54,34,59),fill='#bd844c')
        line(gold,(29,56),(32,56))
    else:
        poly(ink,(29,43),(41,42),(44,46),(43,55),(30,57),(27,53))
        poly('#aa7146',(30,44),(40,44),(42,47),(41,53),(31,55),(29,52))
        line(gold,(30,47),(41,46))

# 短呢外套和探索者皮甲各自重画整件衣身，沿角色肩、腰和腿的位置收边。
for back in (False, True):
    suffix = '-back' if back else ''
    new('gear-coat'+suffix)
    poly(ink,(26,36),(44,36),(51,41),(53,47),(49,50),(48,54),(52,60),(49,63),
         (41,62),(38,64),(31,63),(24,63),(21,60),(24,51),(20,49),(19,45),(22,39))
    poly('#56657a',(26,38),(44,38),(50,42),(51,46),(46,49),(47,55),(49,59),
         (47,61),(40,60),(37,62),(30,60),(23,61),(26,51),(23,46))
    poly('#8596a7',(25,39),(38,39),(43,41),(43,48),(39,53),(32,54),(25,50),(24,43))
    poly('#abb9b9',(23,41),(27,38),(30,40),(26,46),(23,47),(21,45))
    line('#c9b893',(24,57),(34,59),(47,56),width=2)
    if back:
        poly('#718096',(28,41),(43,40),(46,43),(43,46),(35,48),(26,45))
        line('#c9b893',(28,44),(35,46),(43,44))
        line('#536070',(35,48),(36,55))
    else:
        poly('#e6debf',(28,39),(39,38),(45,40),(39,45),(35,42),(32,45))
        line('#454854',(36,45),(37,59))
        for y in (47,51,55):
            d.rectangle((38,y,39,y+1),fill=gold)
        line('#bdc7c1',(25,51),(29,52))
    new('gear-workcoat'+suffix)
    poly(ink,(26,36),(45,36),(52,41),(53,47),(49,50),(49,55),(53,60),(50,63),
         (43,63),(39,65),(30,63),(23,64),(20,61),(23,54),(23,50),(20,49),(19,45),(22,40))
    poly('#735045',(27,38),(44,38),(50,42),(51,46),(47,49),(47,54),(51,60),(48,61),
         (41,61),(38,63),(30,61),(23,62),(25,54),(25,48),(22,46),(22,42))
    poly('#a56742',(31,40),(42,40),(46,45),(43,50),(46,59),(38,61),(29,60),(31,51),(27,45))
    line('#d89960',(31,59),(38,60),(45,58))
    if back:
        line('#513d39',(29,40),(43,53),width=3)
        line('#ce9961',(44,40),(29,54),width=2)
        d.rectangle((34,46,37,49),fill=gold)
        line('#513d39',(26,55),(47,53),width=2)
    else:
        poly('#e6c69a',(29,39),(42,38),(39,42),(35,47),(31,43))
        line('#503837',(43,40),(31,53),width=3)
        d.rectangle((35,46,37,48),fill=gold)
        line('#493936',(25,53),(47,51),width=3)
        d.rectangle((36,51,39,54),outline=gold)
        poly(ink,(24,53),(31,53),(31,57),(29,59),(24,58))
        line('#c38856',(25,55),(30,55),width=2)
        line('#d5a275',(43,54),(44,57))

for name in ['hood','hood-back']:
    new(name)
    poly(ink,(13,25),(17,18),(19,14),(25,11),(30,5),(37,2),(44,4),(50,11),(54,18),(55,23),(61,26),(60,30),(52,32),(52,38),(47,43),(39,45),(31,42),(24,43),(19,38),(17,32),(12,30))
    poly(deep,(15,26),(21,16),(27,13),(32,7),(38,4),(44,6),(49,13),(53,22),(59,27),(51,30),(47,39),(36,42),(23,40),(18,31),(14,29))
    poly(leaf,(17,25),(23,16),(29,13),(33,8),(39,5),(44,8),(51,20),(46,23),(33,22),(18,29))
    poly(mint,(25,15),(32,9),(38,6),(42,7),(34,11),(32,15))
    poly('#e5b965',(41,11),(45,9),(47,10),(47,13),(44,16),(42,18),(41,15))
    line(paper,(43,13),(46,10))
    if name=='hood':
        poly(hair,(23,28),(34,23),(45,22),(52,26),(51,37),(46,41),(38,43),(31,40),(27,41),(23,37))
        poly(skin,(28,29),(34,24),(44,23),(50,27),(49,35),(45,39),(39,41),(32,39),(29,36))
        poly(paper,(33,29),(38,25),(45,25),(48,27),(47,33),(44,37),(39,39),(34,37))
        poly(hair,(27,28),(34,23),(43,23),(39,27),(35,26),(34,30),(31,29),(28,36),(26,34))
        d.rectangle((35,30,37,33),fill=ink)
        d.rectangle((45,29,47,32),fill=ink)
        d.point((36,30), fill='white')
        d.point((46,29), fill='white')
        line(sun,(31,35),(34,35))
        d.point((41,35),fill=hair)
    else:
        poly(leaf,(20,30),(34,24),(49,24),(54,26),(49,35),(38,40),(27,37))
        line(mint,(25,31),(33,28),(37,27))
    line(light,(16,27),(27,22),(42,19),(50,20))
    line('#548c80',(19,30),(27,27))
    poly('#d57b47',(21,36),(26,39),(30,39),(25,43),(19,44),(22,40))
    d.rectangle((22,38,24,39),fill=gold)

new('lamp')
line(ink,(46,44),(51,49),(55,48),width=6)
line(leaf,(46,44),(51,48),width=3)
line(ink,(54,52),(56,48),(58,48),(60,52))
d.rectangle((52,52,62,54),fill=ink)
poly(ink,(53,54),(62,54),(63,62),(60,65),(54,65),(51,61))
poly('#c97938',(54,55),(60,55),(61,61),(58,63),(54,62),(53,60))
d.rectangle((55,56,59,61),fill='#ffce5a')
d.rectangle((56,57,58,60),fill='#fff5ad')
line(ink,(52,63),(62,63),width=2)
line(gold,(54,53),(59,53))

# 两个手掌只占袖口宽度。握武器的掌心正对握点，提灯手压在提手横梁上。
for side, x, y in [('grip',24,47), ('lamp',53,48)]:
    for back in (False,True):
        suffix = '-back' if back else ''
        new('hand-'+side+suffix)
        poly(ink,(x-3,y-2),(x,y-3),(x+3,y-1),(x+3,y+1),(x+1,y+3),(x-2,y+2),(x-3,y+1))
        poly(sun if back else skin,(x-2,y-1),(x,y-2),(x+2,y-1),(x+2,y+1),(x,y+2),(x-2,y+1))
        line(skin if back else paper,(x-1,y-1),(x+1,y-1))
        new('gear-hand-'+side+suffix)
        poly(ink,(x-3,y-2),(x,y-3),(x+3,y-2),(x+3,y+1),(x+1,y+3),(x-2,y+3),(x-3,y+1))
        poly('#8e5941',(x-2,y-1),(x,y-2),(x+2,y-1),(x+2,y+1),(x,y+2),(x-2,y+1))
        line('#d6a773',(x-2,y),(x-2,y+1))
        line('#b67e55',(x,y-1),(x+1,y))
        if back:
            d.point((x,y),fill=gold)

# 从相同分层图输出头像和立绘，保证游戏面板与模型一致。
front = Image.new('RGBA', im.size)
for name in ('far-boot','near-boot','coat','hood','lamp','hand-grip','hand-lamp'):
    front.alpha_composite(pieces[name])
for filename, rect, size in [('courier-portrait.png',(0,0,80,80),256),
                             ('courier-avatar.png',(10,1,63,54),128)]:
    front.crop(rect).resize((size,size),Image.Resampling.NEAREST).save(out/filename)
# 封面展示该模组中的原创村民。
cover = Image.new('RGB',(256,256),'#143b3a')
cd = ImageDraw.Draw(cover)
cd.ellipse((28,24,232,228),fill='#28605a',outline='#8db49c',width=3)
fg=front.resize((256,256),Image.Resampling.NEAREST)
cover.paste(fg, mask=fg.getchannel('A'))
if options.cover or (options.output is None and not example.is_dir()):
    cover.save(out/'preview.png')

# 同一物品的正面和背面共享一把骨架；两枚戒指用各自手指的挂点。
equipment_index = json.loads((folder/'equipment-index.json').read_text(encoding='utf-8-sig'))
gear_regions, gear_mappings = make_equipment(equipment_index, pieces)
if options.write_mappings:
    save_mappings(options.write_mappings,gear_mappings)
page = Image.new('RGBA',(512,512))
atlas = ['courier.png','size: 512, 512','filter: Nearest, Nearest','pma: false']
pivots = {'far-boot':(31,55),'near-boot':(44,55),'coat':(37,59),'hood':(38,39),'lamp':(47,43)}
art_pivots = dict(pivots, **{'hand-grip':(24,47),'hand-lamp':(53,48),
                             'charm':pivots['coat'],'headwear':pivots['hood'],
                             'ring-left':(53,48),'ring-right':(24,47)})
skin_attachments = {name:{} for name in ['default','gear/clothes','gear/workcoat','gear/gloves','gear/boots']}
cursor,row,y = 2,0,2
# 按高度排布减少图集空隙。附件引用的是区域名，图块可独立重新排布。
for name,piece in sorted(pieces.items(),key=lambda item:item[1].getbbox()[1]-item[1].getbbox()[3]):
    left,top,right,bottom=piece.getbbox()
    crop=piece.crop((left,top,right,bottom))
    w,h=crop.size
    if cursor+w+2>page.width:
        cursor,y,row=2,y+row+2,0
    assert y+h < page.height
    page.paste(crop,(cursor,y))
    atlas.extend([name,f'bounds: {cursor}, {y}, {w}, {h}'])
    cursor+=w+2
    row=max(row,h)
    key=name.removeprefix('gear-')
    skin_name='default'
    if name in gear_regions:
        skin_name,slot,key=gear_regions[name]
    elif name.startswith('gear-workcoat'):
        key=key.replace('workcoat','coat')
        skin_name='gear/workcoat'
    elif name.startswith('gear-coat'):
        skin_name='gear/clothes'
    elif name.startswith('gear-hand'):
        skin_name='gear/gloves'
    elif name.startswith('gear-'):
        skin_name='gear/boots'
    slot=key.removesuffix('-back')
    px,py=art_pivots[slot]
    region={'x':(left+right)/2-px,'y':py-(top+bottom)/2,'width':w,'height':h}
    # 使用相同的附件键，换装以后正背方向仍跟随同一段动画。
    if skin_name != 'default':
        region['path']=name
    skin_attachments.setdefault(skin_name,{}).setdefault(slot,{})[key]=region
page.save(out/'courier.png')
(out/'courier.atlas').write_text('\n'.join(atlas)+'\n',encoding='utf8')

# 铜灯匠沿用骨架与装备版型，另绘斗篷、衣料、护手和靴子的配色。
smith_palette = {
    ink:'#362b34',deep:'#74352f',leaf:'#ae5339',mint:'#e48650',light:'#ffcb84',
    '#548c80':'#a96d58',hair:'#483943',
    '#56657a':'#45595b','#8596a7':'#74958d','#abb9b9':'#a4bab0','#718096':'#66877d',
    '#735045':'#624543','#a56742':'#925e4e','#d89960':'#d19467',
    '#b67e55':'#c89265','#8d513d':'#725052','#693e39':'#563f45',
}
recolor={ImageColor.getrgb(a)+(255,): ImageColor.getrgb(b)+(255,) for a,b in smith_palette.items()}
for component in ['','-portrait','-avatar']:
    with Image.open(out/('courier'+component+'.png')) as original:
        original=original.convert('RGBA')
        tinted=Image.new('RGBA',original.size)
        # 在所有 Pillow 版本上逐个读取 RGBA 像素，不依赖调色板量化。
        pixels=original.load()
        tinted.putdata([recolor.get(pixels[x,y],pixels[x,y]) for y in range(original.height) for x in range(original.width)])
        tinted.save(out/('smith'+component+'.png'))
(out/'smith.atlas').write_text('\n'.join(['smith.png']+atlas[1:])+'\n',encoding='utf8')

bones=[{'name':'root'}]
for name,(x,yp) in pivots.items():
    bones.append({'name':name,'parent':'root','x':x-38,'y':73-yp})
# 武器挂点沿用游戏武器的局部轴，握持手骨反转这层轴，把画像素的正面坐标对回掌心。
bones.extend([
    {'name':'grip','parent':'coat','x':-13,'y':12,'rotation':140,'scaleY':-1},
    {'name':'hand-grip','parent':'grip','rotation':140,'scaleY':-1},
    {'name':'hand-lamp','parent':'lamp','x':6,'y':-5},
])
# 使用本人肩、腕、腿的装备图层；武器位于握持手套后方。
slots = []
for name in pivots:
    slots.append({'name':name,'bone':name,'attachment':name})
    if name=='coat': slots.append({'name':'charm','bone':'coat','attachment':'charm'})
    if name=='hood': slots.append({'name':'headwear','bone':'hood','attachment':'headwear'})
slots += [{'name':'WuQi','bone':'grip','attachment':'WuQi'},
          {'name':'hand-grip','bone':'hand-grip','attachment':'hand-grip'},
          {'name':'hand-lamp','bone':'hand-lamp','attachment':'hand-lamp'},
          {'name':'ring-left','bone':'hand-lamp','attachment':'ring-left'},
          {'name':'ring-right','bone':'hand-grip','attachment':'ring-right'}]
skeleton={'skeleton':{'hash':'foglight-courier-v1','spine':'4.2.00','width':54,'height':72},'bones':bones,
          'slots':slots,
          'skins':[{'name':name,'attachments':items} for name,items in skin_attachments.items()],
          'events':{'pre_attack_split':{}},'animations':{}}


def rot(*keys):
    return [{'time':t,'value':v} for t,v in keys]


def lift(*keys):
    return [{'time':t,'y':v} for t,v in keys]


# 不同姿态分别驱动脚、头、手提灯和整体重心。
idle={'root':{'translate':lift((0,0),(.65,1),(1.3,0))},
      'lamp':{'rotate':rot((0,-4),(.65,4),(1.3,-4))}}
move={'root':{'translate':lift((0,0),(.15,2),(.3,0),(.45,2),(.6,0))},
      'far-boot':{'rotate':rot((0,-21),(.3,21),(.6,-21))},
      'near-boot':{'rotate':rot((0,21),(.3,-21),(.6,21))},
      'lamp':{'rotate':rot((0,-12),(.3,12),(.6,-12))}}
for action,data in [('idle',idle),('move',move)]:
    skeleton['animations'][action]={'bones':data}
for action,angle in [('work',-27),('attack',-60),('hurt',18)]:
    skeleton['animations'][action]={'bones':{
        'root':{'rotate':rot((0,0),(.22,angle*.16),(.45,0))},
        'lamp':{'rotate':rot((0,5),(.12,24),(.23,angle),(.45,5))},
        'hood':{'rotate':rot((0,0),(.22,angle*.16),(.45,0))}}}
skeleton['animations']['attack']['events']=[{'time':.22,'name':'pre_attack_split'}]
# 转身时衣服、鞋、手和帽子各自使用同一装备的背面附件。
for action in ('idle','move','work','attack'):
    front_pose=skeleton['animations'][action]
    back_pose=dict(front_pose,bones=dict(front_pose['bones']))
    back_pose['slots']={slot:{'attachment':[{'name':slot+'-back'}]}
                        for slot in ('hood','coat','far-boot','near-boot','hand-grip','hand-lamp',
                                     'headwear','charm','ring-left','ring-right')}
    # 背朝镜头时手和提灯位于斗篷前侧，露在轮廓外的部分仍可见。
    back_pose['drawOrder']=[{'offsets':[{'slot':slot,'offset':6} for slot in ('coat','charm','hood','headwear')]}]
    skeleton['animations'][action+'-back']=back_pose
# 静止时的第一关键帧省略 time，命中时武器已经挥到前方。
for action, keys in {
    'idle-back':[(0,-12)],
    'move':[(0,-7),(.3,8),(.6,-7)],
    'move-back':[(0,-14),(.3,3),(.6,-14)],
    'work':[(0,-5),(.20,33),(.38,-48),(.62,-5)],
    'work-back':[(0,-5),(.20,33),(.38,-48),(.62,-5)],
    'attack':[(0,0),(.12,45),(.22,-64),(.45,0)],
    'attack-back':[(0,-12),(.12,37),(.22,-72),(.45,-12)],
}.items():
    frames = rot(*keys)
    del frames[0]['time']
    skeleton['animations'][action]['bones']['grip']={'rotate':frames}
for action,angle in [('sleep',82),('die',-86)]:
    skeleton['animations'][action]={'bones':{'root':{
        'rotate':rot((0,0),(.45,angle),(.9,angle)),
        'translate':lift((0,0),(.45,14),(.9,14))}}}
(out/'courier.json').write_text(json.dumps(skeleton,indent=2)+'\n',encoding='utf8')
