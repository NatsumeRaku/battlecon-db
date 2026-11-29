# -*- coding: utf-8 -*-
"""
P2 字段级校验：八字段完整性 / 来源值域 / 时点值域 / 数值格式 / 效果结构
只读，输出可疑项统计。
"""
import os, re, json

ROOT = os.path.dirname(os.path.abspath(__file__))

# 封闭值域（对照表）
SRC_BASE = ["官方实卡", "官方规则书", "DIY-工坊vN", "待核验"]
SRC_ALLOWED = ["官方实卡", "官方规则书", "DIY-工坊vN", "待核验",
               "官方实卡(TTS图包)", "官方实卡(扫描图)"]
TIMING = ["展示", "开始", "前置", "命中", "伤害", "后置", "结束", "循环",
          "初始设置", "投注", "当", "每当", "持续", "击破", "",
          "限定投注", "对手投注", "维持", "束缚"]
# 角标值域（全库已用，含花色）
CREST = ["<red-diamond>", "<yellow-hexagon>", "<orange-pentagon>", "<green-tri-down>",
         "<blue-circle>", "<gray-moon>", "<star8-alpha>", "<star8-beta>",
         "<black-spade>", "<green-club>", "<purple-heart>", "<purple-diamond>",
         "<purple-star>", "<crescent-moon>", "<green-triangle>", "<purple-square>",
         "<special-spade>", "N/A", ""]

FIELDS = ["卡类", "名称", "角色", "系列", "角标", "数值", "效果", "来源"]

def src_base(v):
    return re.sub(r"\(.*?\)", "", v).strip()

def norm_num(v):
    """数值归一，判断格式合法"""
    if v is None: return True
    if isinstance(v, bool): return False
    if isinstance(v, int): return True
    if isinstance(v, str):
        s = v.strip()
        if s in ("N/A", "", "X", "N", "Δ"): return True  # 变量符号
        if re.fullmatch(r"[+-]?\d+", s): return True  # 带符号修正值 +0/-1 或纯数字
        if re.fullmatch(r"[+-]?\d+\s*~\s*-?\d+", s): return True  # 范围
        if re.fullmatch(r"-?\d+[\d~*~-]*\d*<initiative>", s): return True  # 速度带initiative
        if s == "<stun-shield>": return True
        if re.fullmatch(r"[+-]?\d+\*", s): return True  # 带星号
        return False
    return False

def check_file(p, tree):
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return [("JSON解析失败", str(e))]
    if not isinstance(d, dict):
        return [("非对象", str(type(d)))]
    issues = []
    cls = d.get("卡类", "")
    is_char = cls == "角色" or p.endswith("character.json")
    fname = os.path.basename(p)

    # 1. 八字段（角色卡/character 字段不同，跳过）
    if not is_char:
        for f in FIELDS:
            if f not in d:
                issues.append(("缺字段", f))
    # 2. 来源值域
    src = d.get("来源")
    if src is not None:
        b = src_base(src)
        if src not in SRC_ALLOWED and b not in SRC_BASE and not re.fullmatch(r"DIY-工坊v\d+", b):
            issues.append(("来源非法", src))
    # 3. 时点值域（效果数组）
    eff = d.get("效果")
    def check_eff_list(lst):
        for i, item in enumerate(lst):
            if isinstance(item, dict):
                t = item.get("时点")
                if t is not None and t not in TIMING:
                    issues.append(("时点非法", repr(t)))
                # 当/每当 必须带条件
                if t in ("当", "每当") and not item.get("条件"):
                    issues.append(("当/每当缺条件", f"第{i}项"))
    if isinstance(eff, list):
        check_eff_list(eff)
    elif isinstance(eff, dict):
        # 双面卡：效果.{α面,β面} 或 {正面,背面}
        for side, lst in eff.items():
            if isinstance(lst, list):
                check_eff_list(lst)
    # 4. 数值格式
    num = d.get("数值")
    def check_num(n):
        if isinstance(n, dict):
            # 可能是 {距离,威力,速度,韧性} 或 {α面:{...},β面:{...}}
            if any(k in n for k in ("距离", "威力", "速度", "韧性")):
                for k, v in n.items():
                    if k in ("距离", "威力", "速度", "韧性") and not norm_num(v):
                        issues.append(("数值格式", f"{k}={repr(v)}"))
            else:
                for side, sub in n.items():
                    check_num(sub)
        elif isinstance(n, (int, str)):
            if not norm_num(n):
                issues.append(("数值格式", repr(n)))
    if num is not None:
        check_num(num)
    # 5. 效果为空数组或缺失但卡类需要
    if not is_char and "效果" in d:
        e = d["效果"]
        if e in ([], {}, ""):
            issues.append(("效果为空", cls))
    return issues

def main():
    report = {}
    total_files = 0
    for tree in ["en", "zh"]:
        root = os.path.join(ROOT, "json-db", tree)
        cnt = 0
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if not f.endswith(".json"): continue
                p = os.path.join(dp, f)
                issues = check_file(p, tree)
                if issues:
                    cnt += 1
                    for kind, detail in issues:
                        key = kind
                        report.setdefault(tree, {}).setdefault(key, []).append((os.path.relpath(p, root), detail))
        total_files += cnt
    # 输出
    for tree in ["en", "zh"]:
        print(f"=== {tree} 库 ===")
        t = report.get(tree, {})
        for kind in sorted(t):
            items = t[kind]
            print(f"  [{kind}] {len(items)} 条")
            # 前5个示例
            for p, detail in items[:5]:
                print(f"      {p}  ->  {detail}")
        if not t:
            print("  无异常")
    print(f"\n总异常文件数: en={len(report.get('en',{})) and sum(len(v) for v in report.get('en',{}).values())}, zh={len(report.get('zh',{})) and sum(len(v) for v in report.get('zh',{}).values())}")

if __name__ == "__main__":
    main()
