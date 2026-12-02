"""按两位向导的像素身形制作装备，生成 Spine 附件和游戏道具到皮肤的映射。"""
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw


# 这里填写的是作者自己画的版型和材料色。共用版型的物品保留各自的颜色与纹样。
# 物品号可在同目录的 equipment-index.json 查到。针脚、金属高光、兜帽比例均为本角色专绘。
STYLE_ROWS = """
10000053 cape 59806a
10000115 cape d8ccb1
10010420 robe a88c65
10010421 skirt 42455d
10010422 skirt 798456
10010423 skirt 896760
10010424 leather 53626c
10010425 shirt a77e50
10010430 cape 37765b
10010440 robe e3d4a5
10010450 mail 849298
10010460 cape 514959
10010470 robe 6973a7
10010480 plate 748b9a
10010490 leather a86840
10010500 skirt c06c80
10010510 shirt d3b99d
10010520 robe 846099
10010530 berserker b68435
10010540 plate 9ea9b5
10010550 robe 529484
10010560 robe 9d93b6
10010570 cape 745986
10010580 mail 54659b
10010590 plate d4b55e
10010600 mail 608157
10010610 shirt d5b079
10010620 robe 996d89
10010630 mail 718585
10010640 robe b56765
10010957 cape 42435b
10010958 mail 69637d
10010969 plate a6adb6
10010983 cape 947c73
10010986 plate 555667
10011022 plate c9bfa4
10011032 shirt e6daaf
10000065 wrap d5ba89
10000129 mitt d9cdba
10010650 guard ba834e
10010660 mitt 91a779
10010670 gem 7b66a9
10010680 guard cab992
10010690 wrap 9e6759
10010700 gem 449aa1
10010951 guard 82544a
10010977 sticky e98b23
10010993 gem 57516d
10011023 guard a65668
10000066 sandal b7a566
10000067 boot 846454
10010710 boot b18456
10010730 boot 725986
10010740 greave 65936c
10010750 greave 8b98a1
10010985 wing c7a755
10010992 wing 6f83b9
10010996 greave 596f82
10000062 fang ecd396
10000063 loop 98a2ad
10000117 coin e3b84e
10000120 gem 50b885
10000121 gem c66e5f
10010890 fang 9d7d94
10010900 gem 59a2b9
10010910 medal b17b59
10010952 loop 667d9a
10010959 coin c79550
10010972 medal 98629f
10010981 fang e4ac40
10010987 clover 63a859
10010989 flower da8599
10011007 gem b88ecb
10011017 gem ae4a6b
10010760 ranger 567d58
10010770 plume 70aa73
10010780 mask 9ca8ab
10010790 wizard 896a97
10010800 circlet d1a858
10010810 helm 93a3b1
10010820 crest bc6c4c
10010830 circlet 798ec2
10010953 ears e4c49e
10010966 horn 9b8174
10010979 ears 96888c
10011003 patch 5a4445
10011014 mushroom b95b54
10011018 mask 6c708e
10000061 band 9aa3a5
10000118 cut 64b7d8
10010920 band 82ab62
10010930 cut e4b354
10010940 cut 9772b6
10010950 band e5ce92
10010955 band c5775c
10010961 seal c96a78
10010984 seal 96a486
10011000 seal d3b695
10011016 cut 6b648d
"""
STYLES = {int(item): (cut, '#' + color) for item, cut, color in
          (row.split() for row in STYLE_ROWS.strip().splitlines())}

# 已发表的四个版型继续使用原有附件名称；日后的新装备也可以先使用同槽通用版型。
EXISTING = {10000054: 'gear/clothes', 10000055: 'gear/workcoat',
            10000064: 'gear/gloves', 10010720: 'gear/boots'}
SPECIAL = {10010530: 'gear/berserker', 10010977: 'gear/sticky', 10010750: 'gear/iron-boots'}
SLOT_NAMES = {'Clothes': 'clothes', 'Hand': 'gloves', 'Leg': 'boots',
              'Accessory': 'accessory', 'Headwear': 'headwear', 'LeftRing': 'left-ring', 'RightRing': 'right-ring'}
BODY_SLOTS = {'Clothes': ('coat',), 'Hand': ('hand-grip', 'hand-lamp'), 'Leg': ('far-boot', 'near-boot'),
              'Accessory': ('charm',), 'Headwear': ('headwear',), 'LeftRing': ('ring-left',), 'RightRing': ('ring-right',)}
INK = '#293238'
GOLD = '#e8c074'


def shades(color):
    """同一块布料/金属保留深部和反光，轮廓线独立。"""
    rgb = ImageColor.getrgb(color)
    shadow = tuple(round(v * .62) for v in rgb)
    light = tuple(round(v + (255-v)*.53) for v in rgb)
    return shadow, light


def draw_coat(d, cut, color, back):
    """肩甲、披风、长袍、裙摆分别按小个子角色的颈肩和腰线裁剪。"""
    shadow, light = shades(color)
    tux = [(26,36),(44,36),(51,40),(53,47),(49,51),(52,60),(48,63),
           (40,62),(37,65),(30,63),(23,64),(20,60),(24,51),(19,47),(21,41)]
    d.polygon(tux, fill=color, outline=INK,width=2)
    if cut in ('plate','mail','berserker'):
        for x,face in ((24,-1),(48,1)):
            d.polygon([(x-5,47),(x-4,42),(x,38),(x+5,39),(x+7,44),(x+5,49),(x,51)],
                      fill=shadow,outline=INK)
            d.line([(x-3,44),(x,41),(x+3,41)],fill=light,width=2)
            if cut=='berserker':
                # 角尖在肩的外侧；兜帽和两只手仍能露出。
                d.polygon([(x,43),(x+face*4,40),(x+face*6,33),(x+face*8,38),(x+face*7,43),(x+face*2,46)],
                          fill='#eed6a0',outline='#574839')
        d.polygon([(28,43),(38,45),(47,42),(46,52),(39,56),(29,53)],fill=color,outline=shadow)
        if cut=='mail':
            for y in (46,49,52):
                for x in (30,35,40):
                    d.line((x+y%2,y,x+1+y%2,y+1,x+3+y%2,y),fill=light)
        else:
            d.line((29,45,37,48,46,45),fill=light,width=2)
            d.line((30,50,38,53,45,50),fill=shadow,width=2)
        for x in (27,34,41):
            d.polygon([(x,55),(x+6,54),(x+7,61),(x+2,63),(x,60)],fill=shadow,outline=INK)
            d.line((x+1,56,x+4,56),fill=light)
    elif cut in ('cape','robe','skirt'):
        width = 3 if cut=='skirt' else 1
        hem = 65 if cut=='robe' else 62
        d.polygon([(27,40),(44,38),(49,48),(51+width,hem-3),(45,hem),(39,hem-2),
                   (34,hem+1),(27,hem-2),(21-width,hem)],fill=color,outline=INK,width=2)
        d.line((28,47,25,hem-4),fill=light,width=2)
        d.line((44,47,48,hem-4),fill=shadow,width=2)
        if cut=='cape':
            d.polygon([(26,41),(43,40),(49,45),(44,50),(34,47),(27,50),(23,46)],fill=light,outline=shadow)
        elif cut=='robe':
            d.line((32,41,39,48,37,hem-3),fill=light,width=3)
        else:
            for x in (29,35,41):
                d.line((x,52,x-1,59),fill=shadow,width=2)
    else:
        d.line((26,42,32,45,38,42,42,44,46,40),fill=light,width=2)
        if cut=='leather':
            d.line((43,40,29,56),fill=shadow,width=4)
        else:
            d.line((36,45,37,56),fill=shadow,width=2)
    if back:
        d.line((27,43,36,47,45,42),fill=shadow,width=2)
        d.line((28,55,46,53),fill=shadow,width=2)
    else:
        d.line((26,55,47,53),fill=INK,width=3)
        d.rectangle((35,53,39,56),outline=GOLD)


def draw_glove(d,slot,cut,color,back):
    """两手分别随握柄、灯把运动，正反面在同一掌心范围内绘制。"""
    x,y=(24,47) if slot=='hand-grip' else (53,48)
    shadow,light=shades(color)
    d.polygon([(x-4,y-2),(x-2,y-4),(x+2,y-4),(x+4,y-2),(x+4,y+1),(x+2,y+4),(x-2,y+3),(x-4,y+1)],
              fill=color,outline=INK)
    if cut=='sticky':
        d.ellipse((x-5,y-4,x-1,y),fill=color,outline=shadow)
        d.ellipse((x+1,y-5,x+4,y-1),fill=color,outline=shadow)
        d.line((x+2,y+2,x+2,y+5),fill=shadow,width=2)
        d.point((x-2,y-2),fill='#fff0a0')
    elif cut=='wrap':
        d.line((x-3,y-2,x+2,y,x-1,y+2),fill=light)
    elif cut=='gem':
        d.polygon((x,y-3,x+2,y-1,x,y+1,x-2,y-1),fill=light)
    elif cut=='guard':
        d.line((x-3,y-2,x+2,y-2,x+3,y),fill=light,width=2)
    else:
        d.line((x-2,y-1,x,y-2,x+2,y-2),fill=light)
    d.line((x-2,y+2,x+1,y+3),fill=shadow)
    if back:d.point((x,y),fill=light)


def draw_boot(d,slot,cut,color,back):
    x=31 if slot=='far-boot' else 44
    shadow,light=shades(color)
    toe=x+5 if back else x+8
    d.polygon([(x-4,53),(x+6,53),(x+5,62),(toe,67),(toe+1,70),(toe-2,72),(x-5,72),(x-5,66)],
              fill=color,outline=INK,width=2)
    if cut=='sandal':
        d.rectangle((x-2,57,x+3,65),fill='#d4a16e')
        d.line((x-3,60,x+4,63,x-2,65),fill=shadow,width=2)
    elif cut=='greave':
        d.polygon([(x-3,56),(x+4,55),(x+3,63),(x,66),(x-2,63)],fill=light,outline=shadow)
        d.line((x-3,67,toe-1,67),fill=light,width=2)
    elif cut=='wing':
        d.polygon([(x+3,62),(x+9,56),(x+8,62),(x+4,65)],fill='#eee0bb',outline=shadow)
    else:
        d.line((x-3,58,x+4,58),fill=light,width=2)
        d.line((x-2,62,x+4,63),fill=light)
    if back:d.line((x,62,x,69),fill=shadow)
    d.line((x-3,70,toe-2,70),fill=shadow)


def draw_charm(d,cut,color,back):
    # 前胸的坠子与后颈搭扣分开画，角色转身后不会把项链坠子挂在背上。
    shadow,light=shades(color)
    if back:
        d.line((28,44,35,46,46,43),fill=shadow,width=2)
        d.rectangle((35,45,37,47),fill=light)
        return
    d.line((26,41,30,47,37,52,43,49,48,42),fill=INK,width=3)
    d.line((26,41,30,46,37,51,43,48,48,42),fill=GOLD)
    if cut=='fang':
        d.polygon((34,50,42,50,40,55,35,58,36,54),fill=color,outline=INK)
    elif cut in ('loop','coin'):
        d.ellipse((33,49,42,58),fill=color,outline=INK,width=2)
        if cut=='loop':d.ellipse((36,52,39,55),fill=shadow)
        else:d.line((36,51,38,52,37,55),fill=light)
    elif cut in ('flower','clover'):
        for x,y in ((34,50),(38,50),(34,54),(38,54)):
            d.ellipse((x,y,x+4,y+4),fill=color,outline=shadow)
        d.point((38,54),fill=GOLD)
    else:
        d.polygon((37,49,43,53,38,59,32,54),fill=color,outline=INK)
        d.line((35,53,37,51,39,52),fill=light)


def draw_headwear(d,cut,color,back):
    shadow,light=shades(color)
    if cut in ('ears','horn','plume','ranger'):
        if cut=='ranger':
            # 低帽冠压住兜帽的顶，翘起的帽檐留出脸和侧发的位置。
            d.polygon((13,24,20,21,25,13,41,5,50,9,49,14,54,19,61,17,56,24,44,25,31,24,18,29),
                      fill=color,outline=INK,width=2)
            d.line((17,25,28,21,44,21,54,23,59,19),fill=light,width=2)
        d.line((17,23,24,17,36,14,49,17,53,23),fill=shadow,width=4)
        if cut in ('plume','ranger'):
            feather='#d9a557' if cut=='ranger' else color
            d.polygon((20,22,16,13,15,6,21,8,26,16,23,22),fill=feather,outline=INK)
            d.line((17,8,22,20),fill='#f1d297' if cut=='ranger' else light)
        else:
            for x,sign in ((21,-1),(49,1)):
                if cut=='ears':
                    d.ellipse((x-5,7,x+5,19),fill=color,outline=INK,width=2)
                    d.ellipse((x-2,10,x+2,16),fill=light)
                else:
                    d.polygon((x-4,19,x+sign*9,10,x+sign*7,5,x+sign*3,12,x+4,17),fill=light,outline=INK)
    elif cut in ('helm','crest','wizard','mushroom'):
        d.polygon((14,27,18,17,24,10,33,5,44,5,52,13,55,22,60,25,57,29,48,26,32,24,18,30),
                  fill=color,outline=INK,width=2)
        d.line((18,24,31,20,45,19,55,22),fill=light,width=2)
        if cut=='crest':
            d.polygon((26,15,24,5,29,1,36,1,48,7,49,12,38,9),fill='#b9574a',outline=INK)
        elif cut=='wizard':
            d.polygon((19,19,25,5,32,0,44,2,35,6,42,14),fill=shadow,outline=INK)
        elif cut=='mushroom':
            for x,y in ((23,16),(35,8),(44,13),(50,20)):d.ellipse((x,y,x+4,y+3),fill=light)
        else:
            d.line((27,16,34,9,43,9),fill=light,width=2)
    else:
        d.line((17,26,26,23,39,20,49,20,54,22),fill=INK,width=4)
        d.line((17,25,27,22,39,19,49,19,54,21),fill=color,width=2)
        if cut=='circlet':
            d.polygon((36,18,40,14,44,18,41,23),fill=light,outline=shadow)
        elif not back:
            if cut=='patch':
                d.polygon((27,26,37,26,37,32,33,35,28,32),fill=shadow,outline=INK)
                d.line((24,26,50,33),fill=shadow)
            else:
                d.polygon((32,29,39,27,48,27,51,30,47,35,42,33,37,35),fill=color,outline=INK)
                d.line((35,30,38,30),fill=INK)
                d.line((44,29,48,29),fill=INK)


def draw_ring(d,slot,cut,color,back):
    x,y=(53,48) if slot=='ring-left' else (24,47)
    shadow,light=shades(color)
    d.line((x-2,y+1,x,y+2,x+3,y),fill=INK,width=3)
    d.line((x-2,y,x,y+1,x+3,y-1),fill=light,width=2)
    points=(x-2,y-2,x,y-4,x+3,y-2,x+1,y+1)
    if cut=='band':
        d.rectangle((x-2,y-2,x+2,y),fill=color,outline=shadow)
    elif cut=='seal':
        d.rectangle((x-2,y-3,x+2,y+1),fill=color,outline=shadow)
    else:
        d.polygon(points,fill=color,outline=shadow)
    if not back:d.point((x,y-2),fill='#fff2d1')


def make_equipment(index, pieces):
    """返回每个新图块的挂点、每件道具的精确皮肤，供 Spine 与 C# 共用。"""
    regions, mappings = {}, {}
    expected_ids = {row['id'] for row in index if row['slot']!='Weapon'}
    if expected_ids != EXISTING.keys() | STYLES.keys():
        raise ValueError('装备索引和穿搭款式不一致：' + str(expected_ids ^ (EXISTING.keys() | STYLES.keys())))
    for row in index:
        item,group = row['id'],row['slot']
        if group=='Weapon':continue
        groups = ('LeftRing','RightRing') if group=='Ring' else (group,)
        for group in groups:
            skin = EXISTING.get(item) or SPECIAL.get(item) or f'gear/{SLOT_NAMES[group]}-{item}'
            mappings[(group,item)] = skin
            if item in EXISTING:continue
            cut,color=STYLES[item]
            for slot in BODY_SLOTS[group]:
                for back in (False,True):
                    key=slot+('-back' if back else '')
                    name=skin.replace('/','-')+'-'+key
                    tile=Image.new('RGBA',(80,80))
                    draw=ImageDraw.Draw(tile)
                    if group=='Clothes':draw_coat(draw,cut,color,back)
                    elif group=='Hand':draw_glove(draw,slot,cut,color,back)
                    elif group=='Leg':draw_boot(draw,slot,cut,color,back)
                    elif group=='Accessory':draw_charm(draw,cut,color,back)
                    elif group=='Headwear':draw_headwear(draw,cut,color,back)
                    else:draw_ring(draw,slot,cut,color,back)
                    pieces[name]=tile
                    regions[name]=(skin,slot,key)
    return regions,mappings


def save_mappings(file, mappings):
    """输出作者工程的编译源文件。游戏只需要建好的 DLL 和角色图集。"""
    # 原路径键使之前只认识装备资源路径的宿主仍能找到这些版型。
    defaults={'Clothes/*':'gear/clothes','Hand/*':'gear/gloves','Leg/*':'gear/boots',
              'Accessory/*':mappings['Accessory',10000062], 'Headwear/*':mappings['Headwear',10010800],
              'LeftRing/*':mappings['LeftRing',10000061], 'RightRing/*':mappings['RightRing',10000061],
              'Clothes/Cloth_TanSuoZhePiJia':'gear/workcoat','Clothes/Cloth_KuangZhanShiKaiJia':'gear/berserker',
              'Hand/Hand_NianNianShouTao':'gear/sticky', 'Leg/Leg_ZhongTieZhanXue':'gear/iron-boots'}
    lines=['using System.Collections.Generic;','','namespace FittedGearExample','{',
           '    // 由 courier_art.py 和 equipment-index.json 一起生成，两个原创配色使用同一套穿戴约定。',
           '    internal static class FittedGearMap','    {',
           '        // 可直接把结果赋给 ModVillagerDefinition.EquipmentSkins。每件衣物的动画挂点由 Spine 皮肤提供。',
           '        internal static Dictionary<string, string> Create() => new Dictionary<string, string>',
           '        {']
    for key,skin in defaults.items():lines.append(f'            ["{key}"] = "{skin}",')
    for (slot,item),skin in mappings.items():lines.append(f'            ["{slot}/{item}"] = "{skin}",')
    lines+=['        };','    }','}','']
    Path(file).write_text('\n'.join(lines),encoding='utf-8')
