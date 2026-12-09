#!/usr/bin/env python3
"""Build the EP01 v10 project (34 shots, 480x864, no on-screen text).

Duration -> frame count mapping honours H3's n % 17 == 5 grid at 24 fps
and the hard <=5 s cap:
  2s -> 39 (1.63s)   3s -> 73 (3.04s)   4s -> 90 (3.75s)   5s -> 107 (4.46s)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "examples" / "project-ep01-v10.json"

BASE_POS = ("写实真人短剧，柔光自然侧逆光，低饱和克制色彩，轻微胶片颗粒，浅景深，"
            "真实皮肤质感，纪实感，画面干净稳定，无过度美颜")
BASE_NEG = ("字幕，水印，logo，乱码文字，纸张文字，屏幕文字，文字叠加，标题字，畸形手指，多指，断指，"
            "肢体变形，脸型变化，换脸，畸形人脸，卡通，动漫，手绘，三渲二，CG渲染，高饱和网红滤镜，"
            "剧烈闪烁，画面全黑，噪点爆炸，NaN异常色块，红头文件，公章，抓捕，手铐，审讯，下跪")

FRAMES = {2: 39, 3: 73, 4: 90, 5: 107}

# (id, seconds, narrator, dialogue, visual prompt)
SHOTS = [
    ("ep01_shot01", 4, "老周旁白：这本子啊……我听别人讲的。", "",
     "近景俯拍，镜头缓慢下压。深色办公桌上一部手机，屏幕只透出柔和的冷白光晕，看不见界面内容。手机旁放着一本合着的旧牛皮账本，边角起毛、四角包铜，账本始终合拢；一只中年男人的手从画面右侧伸入，指尖轻搭在封面上。办公室顶灯冷白，硬阴影，墙面惨白；全程只有手与物，不出现人脸。"),
    ("ep01_shot02", 3, "", "",
     "镜头缓推到账页特写，页面上密密麻麻的手写笔迹在浅景深里虚化成纹理，纸面留有压痕和笔尖划出的凹痕；字迹完全不可辨识，画面内无可读文字。"),
    ("ep01_shot03", 3, "", "",
     "中景固定，清茶小馆靠窗木桌，青瓷盖碗冒着细烟。老赵坐着，五十岁上下，深灰通勤夹克内搭浅色衬衫，短发花白，手机倒扣在桌上，屏幕右上角一道斜向裂痕。午后侧窗漫射光，木桌反光柔和。"),
    ("ep01_shot04", 5, "", "小杨：赵叔，刚推的通报。",
     "近景，小杨从画面右侧入画，二十七岁，浅蓝衬衫，头发整齐，胸前工牌随动作轻晃，把手机推到老赵面前。小杨开口说话，口型对齐台词；手机屏幕只有发光与消息条，无可读文字。"),
    ("ep01_shot05", 4, "", "老赵：还有人专门记人情账？",
     "近景，老赵抬眼看了一下，又低下去，开口反问，口型对齐台词；眉头有竖纹，神态平淡。"),
    ("ep01_shot06", 4, "", "",
     "切镜到柜台边，近景缓推。老周坐在柜台边，六十岁，清瘦，青灰对襟布衫，袖口挽起，手里一块洗得发白的旧棉布，正在擦一只缺口白瓷盖碗。"),
    ("ep01_shot07", 4, "", "老周：有个老陈，记了半辈子。",
     "近景固定，老周抬眼看向老赵的方向，开口说话，口型对齐台词，神态沉稳、语速偏慢。老周六十岁，清瘦，青灰对襟布衫。"),
    ("ep01_shot08", 3, "", "老赵：记啥？", "近景，老赵侧身追问，口型对齐台词。"),
    ("ep01_shot09", 3, "", "老周：记人。", "近景，老周收住话头，简短作答，口型对齐台词，神色平静。"),
    ("ep01_shot10", 4, "", "",
     "特写固定，一只中年男人的手，铅笔在牛皮本上写字，左手压着纸角。写完一行，笔尖顿住。办公室午后，窗光斜切桌面，低饱和暖木调；字迹虚化不可辨识。"),
    ("ep01_shot11", 4, "", "同事（画外）：陈哥，又记呢？",
     "中景横移，老陈坐在办公桌后，四十五岁，灰西装外套，衬衫第二颗扣子松着，抬头看向镜头外；画外同事搭话，老陈不说话，不作口型。"),
    ("ep01_shot12", 4, "", "老陈：急啥，都记着呢。",
     "近景缓推，老陈眯眼笑了一下，把本子合上一半，开口说话，口型对齐台词。"),
    ("ep01_shot13", 5, "", "",
     "中景缓推，同事们给老陈让座、递茶，老陈点头应承，身体没怎么动。墙上公示栏贴着评先、调岗的通知，纸角翘起；通知不出现可读文字，只留纸张与纸角。人物只给侧脸与背影。"),
    ("ep01_shot14", 5, "老周旁白：在科室里，评先、调岗，他都有建议权。", "",
     "近景固定，老陈伸手接过茶杯，杯底在桌面蹭了一下；画面保持克制，不出现红头文件与公章。老陈不作口型。"),
    ("ep01_shot15", 5, "", "",
     "全景横移，大包厢圆桌坐满三十多人，没人说话，只有转盘吱呀地转。杯盘齐备，人物多为侧脸与背影；菜品一律不入镜、不特写。低照度暖黄吊灯，桌面高光集中在转盘。"),
    ("ep01_shot16", 4, "老周旁白：后来升了。升了就得请。", "",
     "中景固定，老陈坐在主位，笑着举杯，手腕上的表盘反了一下光。老陈不作口型。"),
    ("ep01_shot17", 3, "老周旁白：三十多号人，一个不落。", "",
     "中景，圆桌围坐的人群安静坐着，转盘停住一角；人物多为侧脸背影。"),
    ("ep01_shot18", 5, "", "",
     "中景跟移，包厢角落光线更暗。服务员把账单夹递过来，账单越过老陈，被老陈的手轻轻一推，停在小李面前；小李二十七岁，浅蓝衬衫，手停在半空。账单上不出现可读数字与店名。"),
    ("ep01_shot19", 4, "", "老陈：年轻人，要懂人情。",
     "近景，老陈拍了拍小李的肩，开口说话，口型对齐台词，语气像长辈又带着引导。"),
    ("ep01_shot20", 4, "", "",
     "近景，小李低头看了一眼手机，把账单拿了过去，指节发白；手机屏幕只有界面轮廓与光，无可读文字。"),
    ("ep01_shot21", 5, "", "",
     "俯拍特写缓推，手指快速翻过记满人情的账页，一页页压过去，速度逐渐放慢；办公室暖木调，窗光斜切；字迹虚化不可辨识。"),
    ("ep01_shot22", 4, "", "",
     "特写固定，页面停住，只有一行极短的手写字，后面大片空白；光从纸面移开半寸。字迹虚化，不生成可读文字。"),
    ("ep01_shot23", 4, "", "",
     "切镜到茶馆，近景固定。老周把账本合上，压到茶壶底下。午后侧窗漫射光，暖灰调。"),
    ("ep01_shot24", 4, "", "老周：老李。牛肉面。十二块。",
     "近景双人构图，老周与老赵隔着小桌对坐，老周开口念出这一行，口型对齐台词，语气平淡。老周六十岁，清瘦，青灰对襟布衫；老赵五十岁上下，深灰通勤夹克。"),
    ("ep01_shot25", 3, "", "老赵：没了？", "近景，老赵追问一句，口型对齐台词，带着疑惑。"),
    ("ep01_shot26", 4, "", "老周：没了。没求人。", "近景缓推，老周作答，口型对齐台词，神色沉稳。"),
    ("ep01_shot27", 5, "", "",
     "中景固定，老周端起缺口白瓷盖碗，吹了一下，喝了一口凉茶。茶馆光线略微转斜，落在手背上。"),
    ("ep01_shot28", 5, "", "老周：记心里，那是情分。记本子上……不说了。",
     "近景缓推，老周放下碗，开口说话，口型对齐台词；句中停顿两秒，语气收住。"),
    ("ep01_shot29", 5, "", "老周：没求过事的那一页，贪心都咬不动。",
     "近景，老周停两秒后再说这句，口型对齐台词，落点克制，不做夸张表情。"),
    ("ep01_shot30", 5, "", "",
     "特写固定，老赵把倒扣的手机翻过来，屏幕右上角裂痕在手光下反出一道细线。他点开转账界面，拇指悬在发送键上；界面只有轮廓与光，无可读金额与姓名。"),
    ("ep01_shot31", 4, "老赵旁白：我拖着没转的那顿饭钱……会不会也是一笔账？", "",
     "近景缓推，拇指停在半空，喉结动了一下，最终退出页面，把手机扣回桌上。老赵不作口型。"),
    ("ep01_shot32", 5, "", "老周：还有一种好处，看不见的。一个电子码。",
     "中景固定，老周把盖碗往桌上一放，看向老赵，开口抛出钩子，口型对齐台词。"),
    ("ep01_shot33", 4, "", "",
     "空镜固定，桌面上一只绿头苍蝇落下，停在桌角，随即飞走。桌上没有任何食物。"),
    ("ep01_shot34", 2, "", "",
     "画面逐渐压暗到黑；黑场处不出现任何文字。"),
]


def main():
    assets = [
        {"id": "laozhou", "type": "image", "path": "refs/ref_laozhou.jpg"},
        {"id": "lixiaoli", "type": "image", "path": "refs/ref_lixiaoli.jpg"},
        {"id": "laochen", "type": "image", "path": "refs/ref_laochen.jpg"},
        {"id": "laozhao", "type": "image", "path": "refs/ref_laozhao.jpg"},
        {"id": "xiaoyang", "type": "image", "path": "refs/ref_xiaoyang.jpg"},
    ]
    ref_by_shot = {
        "ep01_shot03": "laozhao", "ep01_shot04": "xiaoyang", "ep01_shot05": "laozhao",
        "ep01_shot06": "laozhou", "ep01_shot07": "laozhou", "ep01_shot08": "laozhao",
        "ep01_shot09": "laozhou", "ep01_shot11": "laochen", "ep01_shot12": "laochen",
        "ep01_shot13": "laochen", "ep01_shot14": "laochen", "ep01_shot16": "laochen",
        "ep01_shot17": "laochen", "ep01_shot18": "lixiaoli", "ep01_shot19": "laochen",
        "ep01_shot20": "lixiaoli", "ep01_shot23": "laozhou", "ep01_shot24": "laozhou",
        "ep01_shot25": "laozhao", "ep01_shot26": "laozhou", "ep01_shot27": "laozhou",
        "ep01_shot28": "laozhou", "ep01_shot29": "laozhou", "ep01_shot30": "laozhao",
        "ep01_shot31": "laozhao", "ep01_shot32": "laozhou",
    }
    scene_by_shot = {}
    for i in (1, 2):
        scene_by_shot[f"ep01_shot{i:02d}"] = "scenes/office.jpg"
    for i in list(range(3, 10)) + list(range(23, 33)):
        scene_by_shot[f"ep01_shot{i:02d}"] = "scenes/chaguan.jpg"
    for i in range(15, 21):
        scene_by_shot[f"ep01_shot{i:02d}"] = "scenes/box.jpg"

    shots = []
    total = 0.0
    for sid, sec, narrator, dialogue, visual in SHOTS:
        frames = FRAMES[sec]
        total += frames / 24.0
        shot = {
            "id": sid,
            "type": "fl2va",
            # external first frame drives identity/lighting; I2V must not reshape the face
            "prompt": visual + "，" + BASE_POS + "，保持首帧人物五官、服装与光位不变，只做轻微动作与镜头微动",
            "negative_prompt": BASE_NEG,
            "refs": [],
            "size": "480x864",
            "frames": frames,
            "seed": 1489,
            "audio": "generate",
            "retries": 2,
            "output": f"output/shots_v10/{sid}.mp4",
            "first_frame": f"assets/ep01/{sid}.jpg",
            "narrator_text": narrator,
            "character_dialogue": dialogue,
        }
        shots.append(shot)
    project = {
        "name": "听别人讲的·留痕季 EP01·清白页 v10",
        "root": ".",
        "defaults": {"size": "480x864", "frames": 90, "seed": 1489,
                     "audio": "generate", "vram_budget": "8gb"},
        "assets": assets,
        "shots": shots,
    }
    OUT.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(shots)} shots, {total:.1f}s total, {len(ref_by_shot)} character shots, "
          f"{len(scene_by_shot)} scene-anchored -> {OUT}")


if __name__ == "__main__":
    main()
