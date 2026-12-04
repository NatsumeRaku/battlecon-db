# -*- coding: utf-8 -*-
import io, json, os, re, collections

TAG = re.compile(r'(<[^>]+>)')
DICT = json.load(io.open(os.path.join(os.path.dirname(__file__), 'dev_segdict.json'), encoding='utf-8'))

W = {
 'the':'', 'you':'你', 'Your':'你的', 'your':'你的', 'a':'1 个', 'an':'1 个', 'and':'与', 'or':'或',
 'to':'', 'of':'的', 'in':'在', 'on':'在', 'at':'在', 'from':'从', 'with':'与', 'into':'进入',
 'is':'', 'are':'', 'be':'被', 'been':'', 'was':'', 'were':'', 'it':'它', 'its':'它的',
 'this':'本', 'that':'该', 'these':'这些', 'those':'那些', 'they':'他们', 'them':'他们',
 'he':'他', 'she':'她', 'his':'他的', 'her':'她的', 'we':'我们', 'us':'我们', 'i':'我',
 'not':'不', 'no':'无', 'cannot':'不能', 'can':'可以', 'may':'可以', 'must':'必须',
 'will':'将', 'would':'将要', 'should':'应当', 'does':'', 'do':'执行', 'did':'如此',
 'have':'拥有', 'has':'拥有', 'had':'曾拥有', 'if':'若', 'when':'当', 'whenever':'每当',
 'while':'当', 'during':'在……期间', 'before':'之前', 'after':'之后', 'until':'直到',
 'unless':'除非', 'then':'然后', 'so':'因此', 'but':'但', 'as':'作为', 'than':'比',
 'more':'更多', 'less':'更少', 'most':'最多', 'least':'最少', 'any':'任意', 'all':'所有',
 'each':'每', 'each time':'每次', 'per':'每', 'for':'为', 'by':'通过', 'up':'向上',
 'down':'向下', 'out':'出', 'off':'关闭', 'over':'超过', 'under':'低于', 'between':'之间',
 'through':'越过', 'past':'越过', 'across':'穿过', 'behind':'身后', 'toward':'朝',
 'towards':'朝', 'away':'远离', 'near':'附近', 'nearest':'最近', 'furthest':'最远',
 'adjacent':'相邻', 'unoccupied':'未被占据', 'adjacent to':'与……相邻',
 'one':'1', 'two':'2', 'three':'3', 'four':'4', 'five':'5', 'six':'6',
 'amount':'数量', 'number':'数字', 'time':'次', 'times':'次', 'space':'格', 'spaces':'格',
 'beat':'回合', 'beats':'回合', 'duel':'对决', 'game':'游戏', 'player':'玩家',
 'active player':'先手玩家', 'reactive player':'后手玩家', 'opponent':'对手',
 "opponent's":'对手的', 'hand':'手牌', 'deck':'牌堆', 'discard pile':'弃牌堆',
 'supply':'供应区', 'depletion':'消耗区', 'stockpile':'储备区', 'arena':'竞技场',
 'center':'中央', 'edge':'边缘', 'card':'卡', 'cards':'卡', 'side':'面', 'front':'正面',
 'back':'背面', 'face-up':'正面朝上', 'face-down':'背面朝上',
 'power':'威力', 'priority':'速度', 'guard':'韧性', 'armor':'护甲', 'range':'距离',
 'life':'生命', 'chip':'削命', 'stun':'眩晕', 'stunned':'被眩晕', 'immunity':'免疫',
 'damage':'伤害', 'attack':'攻击', 'attacks':'攻击', 'style':'风格', 'styles':'风格',
 'base':'招式', 'bases':'招式', 'finisher':'终结技', 'unique':'独有', 'mode':'模式',
 'form':'形态', 'forms':'形态', 'artifact':'神器', 'artifacts':'神器', 'trap':'陷阱',
 'traps':'陷阱', 'familiar':'使魔', 'familiars':'使魔', 'mercenary':'佣兵',
 'mercenaries':'佣兵', 'module':'模块', 'modules':'模块', 'stim':'刺激剂',
 'stims':'刺激剂', 'plane':'位面', 'planes':'位面', 'environment':'环境',
 'environments':'环境', 'droid':'无人机', 'droids':'无人机', 'wormhole':'虫洞',
 'wormholes':'虫洞', 'insect':'飞虫', 'insects':'飞虫', 'zombie':'僵尸',
 'zombies':'僵尸', 'puppet':'木偶', 'puppets':'木偶', 'clone':'克隆',
 'duplicated':'二重', 'jager':'雅格', 'growth':'生长', 'magic':'魔力', 'force':'原力',
 'energy':'能量', 'held':'持有', 'anted':'投注', 'active':'生效', 'inactive':'失效',
 'depleted':'消耗', 'remaining':'其余', 'additional':'额外', 'printed':'印刷',
 'instead':'作为代替', 'otherwise':'否则', 'because':'因为', 'due to':'由于',
 'even if':'即使', 'if you did':'若如此', 'if you cannot':'若你无法做到',
 'as far as possible':'尽可能', 'for the rest of the duel':'本场对决剩余时间内',
 'next beat':'下回合', 'this beat':'本回合', 'last beat':'上回合',
 'per damage taken':'每受到 1 伤害就', 'per damage dealt':'每造成 1 伤害就',
 'any number of':'任意数量的', 'any amount of':'任意数量的', 'limited ante':'限定投注',
 'choose one':'选择一项', 'pick up':'拿起', 'find':'找到', 'place':'放置',
 'withdraw':'撤回', 'discard':'弃置', 'trash':'移除', 'deplete':'消耗', 'spend':'支付',
 'regain':'回收', 'gain':'获得', 'gains':'获得', 'lose':'失去', 'suffer':'承受',
 'inflict':'造成', 'prevent':'防止', 'ignore':'无视', 'avoid':'回避', 'dodge':'闪避',
 'teleport':'瞬移', 'advance':'前进', 'retreat':'后退', 'close':'逼近', 'push':'推动',
 'pull':'拉动', 'shift':'移动', 'clash':'激斗', 'activate':'激活', 'deactivate':'停用',
 'eliminate':'消灭', 'defeat':'击败', 'destroy':'摧毁', 'flip':'翻转', 'turn':'翻转',
 'set':'设置', 'use':'使用', 'used':'使用过的', 'replace':'替换', 'copy':'复制',
 'compare':'比较', 'control':'控制', 'choose':'选择', 'name':'说出', 'perform':'执行',
 'become':'成为', 'becomes':'变为', 'remain':'保持', 'remains':'保持',
 'start':'开始', 'end':'结束', 'hit':'命中', 'damage step':'伤害', 'recycle':'循环',
 'reveal':'展示', 'ante':'投注', 'setup':'初始设置', 'optional':'可选',
 'from outside the game':'从游戏外', 'in the arena':'在竞技场中',
 'behind the opponent':'对手身后', 'in your space':'在你的所在格',
 'in an unoccupied space':'在未被占据的一格', 'to your space':'到你的所在格',
 'the opponent':'对手', 'the Opponent':'对手', 'opponents':'对手',
}

PUNCT = {
 '.':'。', ',':'，', ':':'：', ';':'；', '(':'（', ')':'）', '"':'「', '·':'·',
 ', ':'，', '. ':'。', ' .':'。', ' ,':'，', ' - ':' - ', '–':'-', '—':'-',
}


W.update({
 'you are hit by the Opponent':'你被对手命中',
 'you are hit':'你被命中时', 'you were hit':'你被命中',
 'you take damage':'你受到伤害', 'you would take':'你将要受到',
 'you are stunned':'你被眩晕', 'you were stunned':'你被眩晕',
 'the Opponent moves':'对手移动时', 'the opponent moves':'对手移动时',
 'the Opponent has':'对手拥有', 'the opponent has':'对手拥有',
 'the Opponent cannot':'对手不能', 'the opponent cannot':'对手不能',
 'you have':'你拥有', 'you cannot':'你不能', 'you may':'你可以',
 'it is':'它处于', 'this is':'这是', 'there is':'有',
 'in your space':'在你的所在格', 'in an unoccupied space':'在未被占据的一格',
 'at Range 1':'距离 1', 'at range 3+':'距离 3+',
 'per held':'每持有', 'per damage':'每伤害',
 'all other':'其余所有', 'any other':'其它任何',
 'must choose':'必须选择', 'must set':'必须设置',
 'from your supply':'从你的供应区', 'from your hand':'从你的手牌中',
 'unless otherwise':'除非另有', 'as if':'如同',
})


def tr_segment(s):
    raw = s
    t = s.strip()
    if not t:
        return s
    if t in PUNCT:
        return PUNCT[t]
    if t in DICT and not re.match(r'^[\s\W]+$', t):
        return DICT[t]
    out = t
    for a, b in sorted(W.items(), key=lambda kv: -len(kv[0])):
        if len(a) < 2 and a not in ('a', 'i'):
            continue
        out = re.sub(r'(?<![A-Za-z])' + re.escape(a) + r'(?![A-Za-z])', b, out, flags=re.I)
    out = out.replace(',', '，').replace(':', '：').replace(';', '；')
    if re.search(r'[A-Za-z]{2,}', out):
        out = re.sub(r'[A-Za-z][A-Za-z\'\-]*', '', out)
    out = re.sub(r'\s{2,}', ' ', out).strip()
    # keep leading/trailing whitespace shape roughly
    if raw and raw[0].isspace():
        out = ' ' + out
    if raw and raw[-1].isspace():
        out = out + ' '
    return out


def translate(text):
    parts = []
    for s in TAG.split(text):
        if not s:
            continue
        parts.append(s if s.startswith('<') else tr_segment(s))
    return ''.join(parts)


def tseq(t):
    return [x for x in TAG.split(t) if x.startswith('<')]
