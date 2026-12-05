# -*- coding: utf-8 -*-
"""22ST2 文本层重写（对齐 21STS 标准）+ 风味校正（2026-12-05）。

依据：官方 STS2 中文站（slaythespire2.gg/zh）与 sts2 wiki 的术语
（厄运 Doom／星力 Stars／君主之刃 Sovereign Blade／故障机器人／愚者／连环箭矢机制）。
"""
import io, json, os, shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "json-db", "zh-diy", "22ST2"))

TAGS = {
    "Setup": ("<b>", "</b>", "初始设置"),
    "Reveal": ("<gy-b>", "</gy-b>", "展示"),
    "Start": ("<g-b>", "</g-b>", "开始"),
    "Before": ("<bl-b>", "</bl-b>", "前置"),
    "Hit": ("<r-b>", "</r-b>", "命中"),
    "Damage": ("<r-b>", "</r-b>", "伤害"),
    "After": ("<bl-b>", "</bl-b>", "后置"),
    "End": ("<g-b>", "</g-b>", "结束"),
    "Recycle": ("<gy-b>", "</gy-b>", "循环"),
    "Ante": ("<o-b>", "</o-b>", "投注"),
    "Ante (Limited)": ("<o-b>", "</o-b>", "限定投注"),
}

# (timing, cond_en, cond_zh, optional, background, effect_en, body_zh)
D = {}

# ---------------- 2201 Ironclad ----------------
P = "2201 Ironclad/"
D[P + "220101b_ironclad_unique_ability.json"] = [
    ("Ongoing", "", "", False, "", "You have up to 2 Vulnerable and up to 3 Ember.",
     "你至多拥有 <i-sb>2 易伤</i-sb> 与 <i-sb>3 余烬</i-sb>。"),
    ("Setup", "", "", False, "", "Start with 0 Vulnerable and 0 Ember.",
     "你拥有 0 <i-sb>易伤</i-sb> 与 0 <i-sb>余烬</i-sb>。"),
    ("Ante (Limited)", "", "", False, "Orange Bar", "Spend 2 Energy: Regain 1 Vulnerable.",
     "支付 2 能量，回收 <i-sb>1 易伤</i-sb>。"),
    ("Hit", "", "", True, "", "Consume any number of Vulnerable: +X Power for each, X = half your attack's printed Power, rounded down.",
     "消耗任意数量<i-sb>易伤</i-sb>：每消耗 1 易伤就 <i-sb>+X 威力</i-sb>，X 是你本次攻击印刷威力的一半（向下取整）。"),
    ("Recycle", "you discarded a Style due to an effect this beat", "本回合你因效果弃置了风格牌", False, "",
     "Regain 1 Ember (max 3).", "回收 <i-sb>1 余烬</i-sb>（至多 3）。"),
]
D[P + "220104_ironclad_finisher_a_molten_fist.json"] = [
    ("Reveal", "", "", False, "", "+2 Power for each Vulnerable; then consume all Vulnerable.",
     "每 1 <i-sb>易伤</i-sb> 就 <i-sb>+2 威力</i-sb>；然后消耗你的所有<i-sb>易伤</i-sb>。"),
]
D[P + "220104b_ironclad_finisher_b_midnight.json"] = [
    ("Start", "", "", False, "", "Consume all your Ember: +4 Power for each (max +12).",
     "消耗你的所有<i-sb>余烬</i-sb>：每 1 余烬就 <i-sb>+4 威力</i-sb>（至多 +12）。"),
]
D[P + "220105_ironclad_style1_brutal_strike.json"] = [
    ("Hit", "", "", False, "", "Regain 1 Vulnerable.", "回收 <i-sb>1 易伤</i-sb>。"),
]
D[P + "220106_ironclad_style2_taunt.json"] = [
    ("Reveal", "", "", False, "", "The Opponent has +2 Power; you have +4 Power.",
     "对手 <i-sb>+2 威力</i-sb>，你 <i-sb>+4 威力</i-sb>。"),
    ("Ongoing", "", "", False, "", "Armor 2", "<b>护甲 2</b>"),
    ("End", "", "", False, "", "Regain 1 Vulnerable.", "回收 <i-sb>1 易伤</i-sb>。"),
]
D[P + "220107_ironclad_style3_dominion.json"] = [
    ("Ongoing", "", "", False, "", "+1 Power for each Vulnerable.",
     "每 1 <i-sb>易伤</i-sb> 就 <i-sb>+1 威力</i-sb>。"),
]
D[P + "220108_ironclad_style4_bully.json"] = [
    ("Ongoing", "", "", False, "", "+2 Power while you have 1+ Vulnerable.",
     "你有 <i-sb>1+ 易伤</i-sb> 时，<i-sb>+2 威力</i-sb>。"),
]
D[P + "220109_ironclad_style5_rupture.json"] = [
    ("Before", "", "", False, "", "Advance 1-2.", "前进 1-2。"),
    ("Ongoing", "", "", False, "", "This beat, +1 Power for each damage you take.",
     "本回合，你每受到 1 点伤害就 <i-sb>+1 威力</i-sb>。"),
    ("Hit", "", "", False, "", "Push 0-1.", "推动 0-1。"),
]
D[P + "220110_ironclad_unique_base_annihilation.json"] = [
    ("Hit", "", "", True, "", "Discard 1 Style from your hand: +2 Power and Regain 1 Vulnerable.",
     "弃置 1 张手牌中的风格牌：<i-sb>+2 威力</i-sb>，并回收 <i-sb>1 易伤</i-sb>。"),
]

# ---------------- 2202 Silent ----------------
P = "2202 Silent/"
D[P + "220201b_silent_unique_ability.json"] = [
    ("Ongoing", "", "", False, "", "You have up to 6 Poison.", "你至多拥有 <i-sb>6 毒素</i-sb>。"),
    ("End", "", "", False, "", "The Opponent takes Chip X, X = your Poison; then consume 1 Poison.",
     "对手承受 <b>削命 X</b>，X 是你的<i-sb>毒素</i-sb>数；然后消耗 <i-sb>1 毒素</i-sb>。"),
    ("Ante", "", "", False, "Orange Bar", "Consume 2 Poison: next beat, attacks against you deal 2 less damage.",
     "消耗 <i-sb>2 毒素</i-sb>：下回合，对手攻击对你造成的伤害 -2。"),
]
D[P + "220204_silent_finisher_a_toxic_outbreak.json"] = [
    ("Start", "", "", False, "", "+X Power; X = your Poison + 2.",
     "<i-sb>+X 威力</i-sb>，X 是你的<i-sb>毒素</i-sb>数 +2。"),
    ("Hit", "", "", False, "", "Consume all your Poison.", "消耗你的所有<i-sb>毒素</i-sb>。"),
]
D[P + "220204b_silent_finisher_b_incorporeal.json"] = [
    ("Ongoing", "", "", False, "", "This beat, prevent the Opponent's attacks from Hitting you, and prevent all damage you would take.",
     "本回合，防止对手的攻击命中你，并防止所有即将对你造成的伤害。"),
    ("End", "", "", False, "", "Next beat, you have -2 Power.", "下回合，你拥有 <i-sb>-2 威力</i-sb>。"),
]
D[P + "220205_silent_style1_snake_bite.json"] = [
    ("Hit", "", "", False, "", "Gain 1 Poison.", "你获得 <i-sb>1 毒素</i-sb>。"),
    ("End", "you did not Hit this beat", "本回合未命中", False, "", "Return this Style to your hand.",
     "将本风格收回你的手牌。"),
]
D[P + "220206_silent_style2_mirage.json"] = [
    ("Ongoing", "", "", False, "", "Armor X; X = your Poison (max 3).",
     "<b>护甲 X</b>，X 是你当前的<i-sb>毒素</i-sb>数（至多 3）。"),
]
D[P + "220207_silent_style3_poison_coat.json"] = [
    ("Damage", "", "", False, "", "Damage not prevented by Armor or Toughness becomes Poison on you.",
     "本次攻击未被护甲与韧性减免的伤害，转化为等量的<i-sb>毒素</i-sb>。"),
]
D[P + "220208_silent_style4_catalyst.json"] = [
    ("Reveal", "", "", False, "", "At this beat's End, resolve your Poison twice.",
     "本回合的结束阶段，你的<i-sb>毒素</i-sb>结算两次。"),
]
D[P + "220209_silent_style5_leg_sweep.json"] = [
    ("Hit", "", "", False, "", "Next beat, the Opponent has -2 Power; Push or Pull 1.",
     "下回合，对手拥有 <i-sb>-2 威力</i-sb>；推动或拉动 1。"),
]
D[P + "220210_silent_unique_base_murder.json"] = [
    ("Reveal", "", "", False, "", "+1 Power for each card returned to your hand this beat.",
     "本回合你每有 1 张牌回到手牌，就 <i-sb>+1 威力</i-sb>。"),
]

# ---------------- 2203 Defect ----------------
P = "2203 Defect/"
D[P + "220301b_defect_unique_ability.json"] = [
    ("Ongoing", "", "", False, "",
     "You have 3 Orb Slots and an Orb supply: 2 Lightning, 2 Frost, 2 Dark, 2 Plasma, 2 Glass. Orbs in the discard zone cannot be regained.",
     "你拥有 3 个充能球槽，以及充能球供应区：<i-sb>2 闪电球</i-sb>、<i-sb>2 冰霜球</i-sb>、<i-sb>2 黑暗球</i-sb>、<i-sb>2 等离子球</i-sb>、<i-sb>2 玻璃球</i-sb>。消耗区中的充能球不能回收。"),
    ("Setup", "", "", False, "", "Place all Orbs in your supply; generate 1 Lightning Orb and 1 Frost Orb.",
     "将所有充能球置于你的供应区。生成 <i-sb>1 闪电球</i-sb> 与 <i-sb>1 冰霜球</i-sb>。"),
    ("Start", "", "", False, "", "Resolve the effect of each Orb in each Orb Slot.",
     "结算每个充能球槽中充能球的效果。"),
    ("Ongoing", "", "", False, "",
     "Generate: place 1 Orb from your supply into an Orb Slot. If you cannot, Evoke 1 Orb first.",
     "生成：将供应区的 <i-sb>1 充能球</i-sb> 放入充能球槽。若无法做到，先激发 <i-sb>1 充能球</i-sb>。"),
    ("Ongoing", "", "", False, "",
     "Evoke: resolve that Orb's effect twice, then consume it. Trigger: resolve that Orb's effect once, without consuming it.",
     "激发：结算该充能球的效果两次，然后消耗它。触发：结算该充能球的效果一次，不消耗它。"),
    ("Ante (Limited)", "", "", False, "Orange Bar", "Evoke 1 Orb.",
     "激发 <i-sb>1 充能球</i-sb>。"),
    ("Ante", "", "", False, "Orange Bar",
     "Discard 1 Style from your hand: gain 1 Energy, or return the earliest Style in your discard pile to your hand 1 beat early.",
     "弃置 1 张手牌中的风格牌：获得 1 能量，或使弃牌堆中最早的风格牌提前 1 回合回手。"),
    ("Ongoing", "", "", False, "", "Focus (max 3, starting 0): your Orb effects are increased by X, X = your Focus.",
     "<i-sb>集中</i-sb>（至多 3，初始为 0）：你的充能球效果数值 + 你的集中数。"),
    ("Ongoing", "", "", False, "",
     "Lightning Orb: Chip 1. Frost Orb: Armor 2. Plasma Orb: gain 1 Energy. Dark Orb: +1 Dark counter. Glass Orb: double its effect.",
     "闪电球：<b>削命 1</b>。冰霜球：<b>护甲 2</b>。等离子球：获得 1 能量。黑暗球：<i-sb>黑暗</i-sb> +1。玻璃球：将其效果翻倍。"),
    ("Ongoing", "", "", False, "",
     "Dark (max 5, starting 0): when you Evoke a Dark Orb, the Opponent takes Chip X, X = your Dark, then your Dark becomes 0.",
     "<i-sb>黑暗</i-sb>（至多 5，初始为 0）：当你激发黑暗球时，对手承受 <b>削命 X</b>，X 是你的黑暗数，然后将黑暗归零。"),
    ("Ongoing", "", "", False, "",
     "Glass Orbs shatter at each End and when Evoked: remove them from the game; they cannot be regained.",
     "玻璃球在每次结束阶段或它被激发时碎裂：将其移出游戏，不能回收。"),
]
D[P + "220304_defect_finisher_a_quad_release.json"] = [
    ("Start", "", "", False, "", "Evoke each Orb in each Orb Slot once, one at a time, in any order.",
     "按你选择的顺序，依次激发每个充能球槽中的充能球各 1 次。"),
]
D[P + "220304b_defect_finisher_b_shatter.json"] = [
    ("Reveal", "", "", False, "", "Shatter all Glass Orbs in your Orb Slots: +2 Power for each (max +4).",
     "碎裂你充能球槽中的所有玻璃球：每枚 <i-sb>+2 威力</i-sb>（至多 +4）。"),
]
D[P + "220305_defect_style1_scatter.json"] = [
    ("Reveal", "", "", False, "", "You may discard up to 2 Styles from your hand: +3 Power for each.",
     "你可以弃置至多 2 张手牌中的风格牌：每弃置 1 张就 <i-sb>+3 威力</i-sb>。"),
    ("Hit", "", "", False, "", "Push or Pull 1.", "推动或拉动 1。"),
]
D[P + "220306_defect_style2_coil.json"] = [
    ("Hit", "", "", False, "", "Trigger each Lightning Orb in your Orb Slots once.",
     "触发你每个充能球槽中的闪电球各 1 次。"),
]
D[P + "220307_defect_style3_recycle.json"] = [
    ("End", "", "", False, "", "You may discard 1 Style from your hand: gain 1 Energy.",
     "你可以弃置 1 张手牌中的风格牌，获得 1 能量。"),
]
D[P + "220308_defect_style4_overclock.json"] = [
    ("Reveal", "", "", False, "", "Your Focus +1 (max 3).", "你的<i-sb>集中</i-sb> +1（至多 3）。"),
    ("End", "you did not discard a Style this beat", "本回合未弃置风格牌", False, "",
     "Suffer Chip 2.", "承受 <b>削命 2</b>。"),
]
D[P + "220309_defect_style5_lens.json"] = [
    ("Reveal", "", "", False, "", "Generate 1 Glass Orb.", "生成 <i-sb>1 玻璃球</i-sb>。"),
]
D[P + "220310_defect_unique_base_claw.json"] = [
    ("Start", "", "", False, "", "+X Power; X = the number of times you have used Claw this duel.",
     "<i-sb>+X 威力</i-sb>，X 是本场对决中你使用爪击的次数。"),
]

# ---------------- 2204 Regent ----------------
P = "2204 Regent/"
D[P + "220401b_regent_unique_ability.json"] = [
    ("Ongoing", "", "", False, "", "You have up to 3 Sword Rank and up to 5 Stars.",
     "你至多拥有 <i-sb>3 剑级</i-sb> 与 <i-sb>5 星力</i-sb>。"),
    ("Setup", "", "", False, "", "Start with 1 Sword Rank and 0 Stars.",
     "你拥有 <i-sb>1 剑级</i-sb> 与 0 <i-sb>星力</i-sb>。"),
    ("Ongoing", "", "", False, "",
     "Sword Rank 1: your attacks have +1 Power. Rank 2: +1 Power, +0~1 Range, and Armor 1 the first time you take damage each beat. Rank 3: +2 Power, +0~1 Range, +0 Priority, and Armor 1 the first time you take damage each beat.",
     "剑级 1：你的所有攻击 <i-sb>+1 威力</i-sb>。剑级 2：<i-sb>+1 威力</i-sb>、<i-sb>+0~1 距离</i-sb>，且每回合你首次受到伤害时获得 <b>护甲 1</b>。剑级 3：<i-sb>+2 威力</i-sb>、<i-sb>+0~1 距离</i-sb>、<i-sb>+0 速度</i-sb>，且每回合你首次受到伤害时获得 <b>护甲 1</b>。"),
    ("End", "", "", False, "", "Regain 1 Star.", "回收 <i-sb>1 星力</i-sb>。"),
    ("Ante (Limited)", "", "", False, "Orange Bar", "Spend 2 Stars: Regain 1 Sword Rank. At rank 3, instead restore 2 Life.",
     "支付 <i-sb>2 星力</i-sb>：回收 <i-sb>1 剑级</i-sb>。若你已为剑级 3，改为回复 2 生命。"),
]
D[P + "220404_regent_finisher_a_judgment.json"] = [
    ("Reveal", "you have 3+ Sword Rank", "剑级 3+", False, "", "+3 Power and +0 Priority.",
     "<i-sb>+3 威力</i-sb>，<i-sb>+0 速度</i-sb>。"),
]
D[P + "220404b_regent_finisher_b_meteor.json"] = [
    ("Start", "", "", False, "", "+X Power; X = twice your Stars (max 10); then your Stars become 0.",
     "<i-sb>+X 威力</i-sb>，X 是你的<i-sb>星力</i-sb>数的两倍（至多 10）；然后将你的星力归零。"),
]
D[P + "220405_regent_style1_starfall.json"] = [
    ("Before", "", "", False, "", "This beat, +1 Power for each Star you spend (max +3).",
     "本回合你每消耗 1 <i-sb>星力</i-sb> 就 <i-sb>+1 威力</i-sb>（至多 +3）。"),
    ("Hit", "", "", False, "", "Push 0-1.", "推动 0-1。"),
]
D[P + "220406_regent_style2_command.json"] = [
    ("Ongoing", "", "", False, "", "The Opponent cannot move you; Armor 1.",
     "对手不能移动你；<b>护甲 1</b>。"),
]
D[P + "220407_regent_style3_quench.json"] = [
    ("Hit", "", "", False, "", "Regain 1 Star.", "回收 <i-sb>1 星力</i-sb>。"),
]
D[P + "220408_regent_style4_treasure.json"] = [
    ("Reveal", "", "", False, "", "Regain 1 Star; if you have 2+ Stars, instead Regain 1 Sword Rank.",
     "回收 <i-sb>1 星力</i-sb>；若你拥有 <i-sb>2+ 星力</i-sb>，改为回收 <i-sb>1 剑级</i-sb>。"),
]
D[P + "220409_regent_style5_sword_dance.json"] = [
    ("Before", "", "", False, "", "Advance 0-1.", "前进 0-1。"),
    ("Ongoing", "", "", False, "", "+1 Power while you have 3+ Sword Rank.",
     "你有 <i-sb>3+ 剑级</i-sb> 时，<i-sb>+1 威力</i-sb>。"),
]
D[P + "220410_regent_unique_base_replay.json"] = [
    ("Hit", "", "", True, "", "Spend 1 Star: repeat the Hit effect of this attack.",
     "消耗 <i-sb>1 星力</i-sb>：重复执行本次攻击的命中效果。"),
]

# ---------------- 2205 Necrobinder ----------------
P = "2205 Necrobinder/"
D[P + "220501b_necrobinder_unique_ability.json"] = [
    ("Ongoing", "", "", False, "", "You have up to 6 Doom.", "你至多拥有 <i-sb>6 厄运</i-sb>。"),
    ("End", "", "", False, "", "If your Doom is at least the Opponent's current Life, the Opponent is eliminated.",
     "若你的<i-sb>厄运</i-sb>数不小于对手当前生命，对手被消灭。"),
    ("Ongoing", "", "", False, "", "Ostin is a follower marker with up to 4 Life, starting at 4, in your space.",
     "<i-sb>奥斯提</i-sb>是随从标记：生命至多 4，初始为 4，与你处于同一格。"),
    ("Ongoing", "", "", False, "", "Once each beat, the first time you take attack damage, change it to Ostin's Life -1.",
     "替伤：每回合你首次受到攻击伤害时，改为奥斯提的生命 -1。"),
    ("Ongoing", "", "", False, "",
     "At 0 Life, Ostin goes dormant: attach it to the earliest Style in your discard pile. When that card returns to your hand, reset Ostin (restore 4 Life, place it in your space).",
     "奥斯提生命为 0 时休眠：将其贴在你弃牌堆中最早的风格牌上；该牌回到你的手牌时，重置奥斯提（回复 4 生命，置于你所在的格）。"),
    ("End", "", "", False, "", "Ostin moves 1 space toward the Opponent (it cannot pass through).",
     "奥斯提朝对手转移 1 格（不可越过）。"),
    ("Ongoing", "", "", False, "",
     "In multiplayer, the redirection is once each beat in total across all opponents; a dormant Ostin is not on the board.",
     "多人对局中，替伤为每回合首次（全体对手合计）；休眠期间奥斯提不在场上。"),
]
D[P + "220504_necrobinder_finisher_a_cataclysm_curse.json"] = [
    ("Start", "", "", False, "", "+X Power; X = your Doom.", "<i-sb>+X 威力</i-sb>，X 是你的<i-sb>厄运</i-sb>数。"),
    ("Hit", "", "", False, "", "Consume all your Doom.", "消耗你的所有<i-sb>厄运</i-sb>。"),
]
D[P + "220504b_necrobinder_finisher_b_netherworld.json"] = [
    ("Reveal", "you have 3+ Doom", "3+ 厄运", False, "",
     "This beat, the Opponent cannot regain Life, and its Toughness is 0.",
     "本回合，对手不能回复生命，且其韧性视为 0。"),
]
D[P + "220505_necrobinder_style1_death_curse.json"] = [
    ("Hit", "", "", False, "", "Gain 1 Doom.", "你获得 <i-sb>1 厄运</i-sb>。"),
]
D[P + "220506_necrobinder_style2_bone_wall.json"] = [
    ("Ongoing", "", "", False, "", "Armor 2", "<b>护甲 2</b>"),
    ("Before", "", "", False, "", "Move Ostin to your space.", "奥斯提转移到你所在的格。"),
]
D[P + "220507_necrobinder_style3_grasp.json"] = [
    ("Hit", "", "", False, "", "Pull 0-1; gain 1 Doom.",
     "拉动 0-1；你获得 <i-sb>1 厄运</i-sb>。"),
]
D[P + "220508_necrobinder_style4_curse_bind.json"] = [
    ("Ongoing", "", "", False, "", "For each 2 Doom you have, +1 Power.",
     "你每有 <i-sb>2 厄运</i-sb> 就 <i-sb>+1 威力</i-sb>。"),
]
D[P + "220509_necrobinder_style5_decay.json"] = [
    ("Reveal", "", "", False, "", "The Opponent has -X Priority, X = your Doom (max -2).",
     "对手拥有 <i-sb>-X 速度</i-sb>，X 是你的<i-sb>厄运</i-sb>数（至多 -2）。"),
]
D[P + "220510_necrobinder_unique_base_death_hex.json"] = [
    ("Hit", "", "", False, "", "Gain 2 Doom.", "你获得 <i-sb>2 厄运</i-sb>。"),
    ("Damage", "", "", False, "", "Regain Life equal to half the damage dealt, rounded up.",
     "你回复等同本次伤害一半的生命（向上取整）。"),
]

# ---------------- 2206 Fool ----------------
P = "2206 Fool/"
D[P + "220601b_fool_unique_ability.json"] = [
    ("Setup", "", "", False, "", "You have 3 Arrows.", "你拥有 <i-sb>3 箭矢</i-sb>。"),
    ("Ongoing", "", "", False, "", "You have up to 3 Arrows.", "你至多拥有 <i-sb>3 箭矢</i-sb>。"),
    ("Hit", "", "", False, "", "Spend 1 Arrow; you cannot Hit with no Arrows.",
     "支付 <i-sb>1 箭矢</i-sb>；若你没有箭矢，则不能命中。"),
    ("Recycle", "", "", False, "", "Regain 1 Arrow; if you Hit last beat, Regain 1 more.",
     "回收 <i-sb>1 箭矢</i-sb>；若你上回合命中过，额外回收 <i-sb>1 箭矢</i-sb>。"),
    ("Ongoing", "", "", False, "",
     "Your Emotion card is two-sided (Joy/Sadness): off the board = no Emotion; face up = 1; sideways = 2 (max 2). Joy and Sadness are mutually exclusive.",
     "情绪卡双面（<i-sb>喜悦</i-sb>/<i-sb>悲伤</i-sb>）：不在场＝无情绪；正面朝上＝1；横置＝2（至多 2）。喜悦与悲伤互斥。"),
    ("Start", "", "", False, "",
     "If Joy is face up: gain 1 Energy per Joy, then remove the Emotion card. If Sadness is face up: your attacks have -X Power, X = your Sadness.",
     "若喜悦面朝上：你每有 <i-sb>1 喜悦</i-sb> 就获得 1 能量，然后将情绪卡移出。若悲伤面朝上：你的攻击 <i-sb>-X 威力</i-sb>，X 是你的<i-sb>悲伤</i-sb>数。"),
    ("End", "", "", False, "", "Retreat 0-1.", "后退 0-1。"),
]
D[P + "220604_fool_finisher_a_treble.json"] = [
    ("Start", "", "", False, "", "+X Power; X = twice your Arrows + 2; then your Arrows become 0.",
     "<i-sb>+X 威力</i-sb>，X 是你的<i-sb>箭矢</i-sb>数的两倍 +2；然后将你的箭矢归零。"),
]
D[P + "220604b_fool_finisher_b_finale.json"] = [
    ("Hit", "", "", False, "",
     "For each Arrow, +1 Power; remove your Emotion card: gain 2 Energy if Joy is face up, or +2 Power for each Sadness if Sadness is face up.",
     "每 1 <i-sb>箭矢</i-sb> 就 <i-sb>+1 威力</i-sb>；将情绪卡移出：若喜悦面朝上则获得 2 能量，若悲伤面朝上则每 1 悲伤就 <i-sb>+2 威力</i-sb>。"),
]
D[P + "220605_fool_style1_rapid_fire.json"] = [
    ("Hit", "you have only 1 Arrow", "你只有 1 箭矢", False, "", "+3 Power.", "<i-sb>+3 威力</i-sb>。"),
]
D[P + "220606_fool_style2_leap_shot.json"] = [
    ("After", "", "", False, "", "Advance or Retreat 1-2.", "前进或后退 1-2。"),
    ("Hit", "", "", False, "", "Push 0-1.", "推动 0-1。"),
]
D[P + "220607_fool_style3_echo.json"] = [
    ("End", "you did not Hit this beat", "本回合未命中", False, "", "Regain 1 Arrow.",
     "回收 <i-sb>1 箭矢</i-sb>。"),
]
D[P + "220608_fool_style4_feint.json"] = [
    ("Ante (Limited)", "", "", False, "Orange Bar",
     "Declare who strikes first this beat; after Reveal, set your Emotion card to Joy if you were right, or to Sadness if you were wrong.",
     "宣言本回合由谁先手；展示后，若你猜中则将情绪卡设为<i-sb>喜悦</i-sb>（1），猜错则设为<i-sb>悲伤</i-sb>（1）。"),
]
D[P + "220609_fool_style5_arc_shot.json"] = [
    ("Ongoing", "", "", False, "", "This attack counts Range by crossing over the Opponent.",
     "本攻击可跨越对手计算距离。"),
]
D[P + "220610_fool_unique_base_ballad.json"] = [
    ("Hit", "the Opponent did not move last beat", "对手上回合未移动", False, "",
     "+4 Power and Stun the Opponent.", "<i-sb>+4 威力</i-sb>，且对手被眩晕。"),
]

# ---------------- mechanic_summary ----------------
MS = {
    "2201 Ironclad/2201_ironclad_fighter.json":
    "Ironclad has up to 2 Vulnerable and up to 3 Ember, starting with none. His Limited Ante spends 2 Energy to Regain 1 Vulnerable. At Hit he may consume any number of Vulnerable: for each one, +X Power, where X is half his attack's printed Power, rounded down. At Recycle, if he discarded a Style due to an effect this beat, he Regains 1 Ember (max 3). Ember is cashed in by his Finisher's beta side.",
    "2201 Ironclad/220101b_ironclad_unique_ability.json":
    "Ironclad's Vakuu's Pact: up to 2 Vulnerable and up to 3 Ember, starting empty. Limited Ante: spend 2 Energy to Regain 1 Vulnerable. At Hit, he may consume any number of Vulnerable, each giving +X Power, X = half his attack's printed Power (rounded down). Recycle: if he discarded a Style due to an effect this beat, Regain 1 Ember (max 3).",
    "2202 Silent/2202_silent_fighter.json":
    "Silent has up to 6 Poison counters. At End, the Opponent takes Chip X, where X is her Poison, then she consumes 1 Poison. She can Ante to consume 2 Poison, making the Opponent's attacks deal her 2 less damage next beat. Her Styles and Unique Base gain Poison, and some effects scale with it.",
    "2202 Silent/220201b_silent_unique_ability.json":
    "Silent's Mirage Poison: up to 6 Poison counters. At End, the Opponent takes Chip X, X = her Poison, then she consumes 1 Poison. Ante: consume 2 Poison to reduce the damage of the Opponent's attacks against her by 2 next beat.",
    "2203 Defect/2203_defect_fighter.json":
    "Defect has 3 Orb Slots and a supply of 2 Lightning, 2 Frost, 2 Dark, 2 Plasma and 2 Glass Orbs; consumed Orbs cannot be regained. He starts with 1 Lightning and 1 Frost Orb. At Start he resolves each Orb: Lightning deals Chip 1, Frost gives Armor 2, Plasma gives 1 Energy, Dark adds 1 Dark counter, and Glass doubles its effect. Generate places an Orb into a slot, Evoking first when none is free; Evoke resolves twice and consumes the Orb; Trigger resolves once without consuming. He can Limited Ante to Evoke 1 Orb, or Ante to discard a Style for 1 Energy or an earlier Style return. Focus (max 3) raises every Orb effect; Dark (max 5) is cashed in when a Dark Orb is Evoked. Glass Orbs shatter at each End and when Evoked, and are removed from the game.",
    "2203 Defect/220301b_defect_unique_ability.json":
    "Defect's Fuel Core: 3 Orb Slots and a supply of 2 Lightning, 2 Frost, 2 Dark, 2 Plasma, 2 Glass; spent Orbs cannot be regained. Orb effects: Lightning Chip 1, Frost Armor 2, Plasma 1 Energy, Dark +1 Dark counter, Glass doubles. Generate places an Orb in a slot (Evoke first if none free). Evoke resolves twice then consumes; Trigger resolves once without consuming. Limited Ante: Evoke 1 Orb. Ante: discard a Style for 1 Energy or an earlier Style return. Focus (max 3) boosts all Orb numbers; Dark (max 5) is dealt as Chip when a Dark Orb is Evoked. Glass Orbs shatter at End and on Evoke, removed from the game.",
    "2204 Regent/2204_regent_fighter.json":
    "Regent has up to 3 Sword Rank and up to 5 Stars. He starts at rank 1 with 0 Stars. Rank 1 gives his attacks +1 Power; rank 2 adds +0~1 Range and Armor 1 the first time he takes damage each beat; rank 3 adds +2 Power, +0 Priority and the same Armor. He Regains 1 Star at End. Limited Ante: spend 2 Stars to Regain 1 Sword Rank, or to restore 2 Life once at rank 3.",
    "2204 Regent/220401b_regent_unique_ability.json":
    "Regent's Sovereign Blade: up to 3 Sword Rank and up to 5 Stars, starting at rank 1 with 0 Stars. Rank 1: attacks +1 Power. Rank 2: +1 Power, +0~1 Range, Armor 1 on the first damage taken each beat. Rank 3: +2 Power, +0~1 Range, +0 Priority, same Armor. Regain 1 Star at End. Limited Ante: spend 2 Stars for 1 Sword Rank; at rank 3, restore 2 Life instead.",
    "2205 Necrobinder/2205_necrobinder_fighter.json":
    "Necrobinder has up to 6 Doom; at End, if her Doom is at least the Opponent's current Life, the Opponent is eliminated. Ostin is a follower marker with up to 4 Life, starting at 4 in her space. Once each beat, the first attack damage she takes is changed to Ostin's Life -1. At 0 Life Ostin goes dormant on the earliest Style in her discard pile and resets when that card returns to hand. At End, Ostin moves 1 space toward the Opponent.",
    "2205 Necrobinder/220501b_necrobinder_unique_ability.json":
    "Necrobinder's Nether Pact: up to 6 Doom; at End, if her Doom is at least the Opponent's current Life, the Opponent is eliminated. Ostin, a follower marker with up to 4 Life starting at 4 in her space, absorbs the first attack damage she takes each beat (Ostin's Life -1). At 0 Life Ostin goes dormant on the earliest Style in her discard pile, resetting when that card returns to hand. At End, Ostin moves 1 space toward the Opponent.",
    "2206 Fool/2206_fool_fighter.json":
    "Fool has up to 3 Arrows, starting with 3. At Hit he must spend 1 Arrow, and cannot Hit without one. At Recycle he Regains 1 Arrow, plus 1 more if he Hit last beat. His Emotion card is two-sided: off the board = none, face up = 1, sideways = 2, max 2, Joy and Sadness mutually exclusive. At Start, Joy gives 1 Energy per Joy and is then removed; Sadness reduces his attacks' Power by 1 per Sadness. At End he retreats 0-1.",
    "2206 Fool/220601b_fool_unique_ability.json":
    "Fool's Echo Quiver: up to 3 Arrows, starting with 3. At Hit he must spend 1 Arrow and cannot Hit without one; at Recycle he Regains 1 Arrow, plus 1 more if he Hit last beat. His Emotion card counts Joy or Sadness (face up 1, sideways 2, max 2); at Start Joy pays 1 Energy each and is removed, while Sadness gives his attacks -1 Power each. At End he retreats 0-1.",
}


def prefix(timing, cond_zh, optional):
    if timing not in TAGS:
        return ""
    o, c, w = TAGS[timing]
    s = o + w
    if cond_zh:
        s += "，" + cond_zh
    if optional:
        s += "，可选"
    return s + "：" + c


def main():
    changed = []
    for rel, rows in D.items():
        p = os.path.join(ROOT, rel)
        o = json.load(io.open(p, encoding="utf-8"))
        effs = []
        for timing, cond_en, cond_zh, optional, bg, en, body in rows:
            e = {"timing": timing, "condition": cond_en, "effect": en,
                 "text": prefix(timing, cond_zh, optional) + body}
            if optional:
                e["optional"] = True
            if bg:
                e["background"] = bg
            effs.append(e)
        o["effects"] = effs
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(o, ensure_ascii=False, indent=1) + "\n")
        changed.append((o["id"], len(effs)))

    for rel, ms in MS.items():
        p = os.path.join(ROOT, rel)
        o = json.load(io.open(p, encoding="utf-8"))
        o["mechanic_summary"] = ms
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(o, ensure_ascii=False, indent=1) + "\n")

    print("effects rewritten:", len(changed), "total entries:", sum(c for _, c in changed))
    print("ms updated:", len(MS))


if __name__ == "__main__":
    main()
